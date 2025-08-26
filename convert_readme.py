import os
import shutil

result_folder = "result"

# Traverse through each subfolder inside result/
for folder_name in os.listdir(result_folder):
    folder_path = os.path.join(result_folder, folder_name)
    if os.path.isdir(folder_path):
        reasoning_path = os.path.join(folder_path, "reasoning.txt")
        readme_path = os.path.join(folder_path, "README.md")
        
        if os.path.exists(reasoning_path):
            shutil.copyfile(reasoning_path, readme_path)
            print(f"Copied reasoning.txt to README.md in: {folder_name}")
        else:
            print(f"reasoning.txt not found in: {folder_name}")