import os
import shutil

result_folder = "result"
downloaded_folder = 'downloaded_files'

# Traverse through each subfolder inside result/
for folder_name in os.listdir(result_folder):
    folder_path = os.path.join(result_folder, folder_name)
    if os.path.isdir(folder_path):
        new_original_path = os.path.join(folder_path, "original.py")
        original_path = os.path.join(downloaded_folder, f'{folder_name}.py')
        if os.path.exists(original_path):
            shutil.copyfile(original_path, new_original_path)
            print(f"Copied original to {folder_name}")
        else:
            print(f"original not found in: {folder_name}")