#!/usr/bin/env python3
import os
import sys
from pathlib import Path
import numpy as np
from viewer import fix, get_colormap
from tqdm import tqdm
from multiprocessing import Pool
from PIL import Image
import requests
import re

# Set up paths and environment variables
sys.path.append(str(Path.cwd()))
colormap = get_colormap()
base_dir = "masks/"
size_dict = {
    "masks/": (874, 1164, 3),
    "masks2/": (1208, 1928, 3),
    "masksd/": (1208, 1928, 3)
}

onlycheck = os.getenv("ONLYCHECK") is not None
pr_num = os.getenv("PRNUM")
api_url = f"https://api.github.com/repos/commaai/comma10k/pulls/{pr_num}/files?per_page=100" if pr_num else None

def get_base_dir(filename, pattern=r"^masks\w*/"):
    match = re.search(pattern, filename)
    return match.group(0) if match else None

def get_pr_files(pattern=r"^masks\w*/"):
    response = requests.get(api_url)
    response.raise_for_status()
    files = response.json()
    
    global base_dir, colormap
    base_dir = get_base_dir(files[0]['filename'], pattern=pattern)
    colormap = get_colormap(True, base_dir)

    return [item["filename"].replace(base_dir, "") for item in files if base_dir]

def canon_mask(filename):
    segi = fix(Image.open(Path(base_dir) / filename))

    if segi.shape != size_dict[base_dir]:
        print(f"{filename} HAS BAD SHAPE {segi.shape}")
        return True

    check = segi.reshape(-1, 3)
    ok = np.zeros(check.shape[0], dtype=bool)

    for color in colormap.values():
        ok |= np.all(check == np.array(color), axis=1)

    if not np.all(ok):
        print(f"{filename} HAS {np.sum(~ok)} pixels with BAD COLORS")
        print(check[~ok])
        return True

    if not onlycheck:
        Image.fromarray(segi).save(Path(base_dir) / filename)

    return False

def main():
    file_list = sorted(Path(base_dir).iterdir())
    if len(sys.argv) > 1:
        canon_mask(file_list[int(sys.argv[1])].name)
        sys.exit(0)

    if onlycheck and pr_num:
        file_list = get_pr_files()

    with Pool(16) as pool:
        bads = list(tqdm(pool.imap_unordered(canon_mask, file_list), total=len(file_list)))

    if any(bads):
        print(f"THERE ARE {sum(bads)} BAD IMAGES IN THE DATASET", list(np.where(bads)[0]))
        ALLOWED_BAD = 0
        sys.exit(-1 if sum(bads) > ALLOWED_BAD else 0)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
