from __future__ import absolute_import, division, print_function

import os
import random
import tarfile
import numpy as np
from PIL import Image, ImageOps
import paddle
import cPickle

IMAGE_SIZE = 32
IMAGE_DEPTH = 3
CIFAR_MEAN = [0.49139968, 0.48215827, 0.44653124]
CIFAR_STD = [0.24703233, 0.24348505, 0.26158768]

URL_PREFIX = 'https://www.cs.toronto.edu/~kriz/'
CIFAR10_URL = URL_PREFIX + 'cifar-10-python.tar.gz'
CIFAR10_MD5 = 'c58f30108f718f92721af3b95e74349a'

paddle.dataset.common.DATA_HOME = "dataset/"

THREAD = 16
BUF_SIZE = 10240

num_workers = 4
use_multiprocess = True
cutout = True
cutout_length = 16

def preprocess(sample, is_training):
    image_array = sample.reshape(IMAGE_DEPTH, IMAGE_SIZE, IMAGE_SIZE)
    rgb_array = np.transpose(image_array, (1, 2, 0))
    img = Image.fromarray(rgb_array, 'RGB')

    if is_training:
        img = ImageOps.expand(img, (4, 4, 4, 4), fill=0)
        left_top = np.random.randint(8, size=2)
        img = img.crop((left_top[1], left_top[0], left_top[1] + IMAGE_SIZE,
                        left_top[0] + IMAGE_SIZE))
        if np.random.randint(2):
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
    img = np.array(img, dtype=np.float32)

    img /= 255.0
    img = (img - CIFAR_MEAN) / CIFAR_STD

    if is_training and cutout:
        center = np.random.randint(IMAGE_SIZE, size=2)
        offset_width = max(0, center[0] - cutout_length // 2)
        offset_height = max(0, center[1] - cutout_length // 2)
        target_width = min(center[0] + cutout_length // 2, IMAGE_SIZE)
        target_height = min(center[1] + cutout_length // 2, IMAGE_SIZE)

        img[offset_height:target_height, offset_width:target_width, :] = 0.0

    img = np.transpose(img, (2, 0, 1))
    return img

def reader_generator(datasets, batch_size, is_training, is_shuffle):
    def read_batch(datasets):
        if is_shuffle:
            random.shuffle(datasets)
        for im, label in datasets:
            yield preprocess(im, is_training), [int(label)]

    def reader():
        batch_data, batch_label = [], []
        for data in read_batch(datasets):
            batch_data.append(data[0])
            batch_label.append(data[1])
            if len(batch_data) == batch_size:
                yield np.array(batch_data, dtype='float32'), np.array(batch_label, dtype='int64')
                batch_data, batch_label = [], []

    return reader

def cifar10_reader(file_name, data_name, is_shuffle):
    with tarfile.open(file_name, mode='r') as f:
        names = sorted(each_item.name for each_item in f if data_name in each_item.name)
        datasets = []
        for name in names:
            print(f"Reading file {name}")
            try:
                batch = cPickle.load(f.extractfile(name), encoding='iso-8859-1')
            except:
                batch = cPickle.load(f.extractfile(name))
            data = batch['data']
            labels = batch.get('labels', batch.get('fine_labels'))
            assert labels is not None
            datasets.extend(zip(data, labels))
        if is_shuffle:
            random.shuffle(datasets)
    return datasets

def train_valid(batch_size, is_train, is_shuffle):
    name = 'data_batch' if is_train else 'test_batch'
    datasets = cifar10_reader(
        paddle.dataset.common.download(CIFAR10_URL, 'cifar', CIFAR10_MD5),
        name, is_shuffle)
    n = len(datasets) // num_workers if use_multiprocess else len(datasets)
    datasets_lists = [datasets[i:i + n] for i in range(0, len(datasets), n)]
    multi_readers = [reader_generator(datasets_list, batch_size, is_train, is_shuffle) for datasets_list in datasets_lists]
    return paddle.reader.multiprocess_reader(multi_readers, False) if use_multiprocess else multi_readers[0]
