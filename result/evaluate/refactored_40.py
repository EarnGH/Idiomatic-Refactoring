import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch import optim
from sklearn.mixture import GaussianMixture
from PIL import Image, ImageDraw

def CAPTCHA_to_data(filename):
    """
    Convert CAPTCHA image to 7 Chinese character image data.
    Kind of slow because of GMM iteration.
    Return a 7 * 40 * 40 array.
    """
    width, height, padding = 400, 88, 20
    padding_color = 249

    captcha = Image.open(filename)
    bg = np.full((height + padding * 2, width + padding * 2), padding_color, dtype='uint8')
    fr = np.asarray(captcha.convert('L'))
    bg[padding:padding + height, padding:padding + width] = fr

    black_pixel_indexes = np.transpose(np.nonzero(bg <= 150))
    gmm = GaussianMixture(n_components=7, covariance_type='tied', reg_covar=1e2, tol=1e3, n_init=9)
    gmm.fit(black_pixel_indexes)

    new_indexes = [(int(y - padding), int(x - padding)) for y, x in gmm.means_]

    data = np.empty((0, 40, 40), dtype='float32')
    full_image = data_to_image(bg)

    for y, x in new_indexes:
        cim = full_image.crop((x, y, x + padding * 2, y + padding * 2))
        X = np.asarray(cim.convert('L'), dtype='float32')
        X[X <= 150] = -1  # black
        X[X > 150] = 1    # white
        data = np.append(data, X.reshape(1, 40, 40), axis=0)

    return data, new_indexes

def mark_points(image, points):
    """
    Mark locations on image.
    """
    im = image.convert("RGB")
    bgdr = ImageDraw.Draw(im)
    for y, x in points:
        bgdr.ellipse((x - 3, y - 3, x + 3, y + 3), fill="red", outline='red')
    return im

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 128, 3, padding=1)
        self.conv2 = nn.Conv2d(128, 64, 3, padding=1)
        self.conv3 = nn.Conv2d(64, 32, 3, padding=1)
        self.fc1 = nn.Linear(32 * 25, 40)
        self.fc2 = nn.Linear(40, 2)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), 2)
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)
        x = F.max_pool2d(F.relu(self.conv3(x)), 2)
        x = x.view(-1, self.num_flat_features(x))
        x = F.relu(self.fc1(x))
        x = self.fc2(x)
        return x

    def num_flat_features(self, x):
        return x.size()[1:].numel()

def data_to_image(d):
    """
    Convert 2D array to image object.
    """
    return Image.fromarray(np.uint8(d))

# Load net from file.
net = torch.load("./zheye.pt")
net.eval()

def predict_result(filename):
    """
    Given a CAPTCHA image file,
    return the upside-down character indexes.
    """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    data, indexes = CAPTCHA_to_data(filename)
    inputs = torch.from_numpy(data.reshape(7, 1, 40, 40)).to(device)
    outputs = net(inputs)
    _, predicted = torch.max(outputs.data, 1)
    
    return [i for i, p in zip(indexes, predicted.tolist()) if not p]

def main(filename):
    ps = predict_result(filename)
    print(ps)

if __name__ == "__main__":
    main(sys.argv[1])
