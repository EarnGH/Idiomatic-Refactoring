import pandas as pd
import requests
import os

# Load the CSV
csv_file_path = 'csv_files/code_review_total_code_900.csv'
df = pd.read_csv(csv_file_path)
list_comprehension_df = df[df['idiom'] == 'List-compreh']

# Create a folder to store the downloaded files
downloaded_files_path = 'downloaded_files'
os.makedirs(downloaded_files_path, exist_ok=True)

def convert_to_raw_url(github_url):
    """
    Convert a GitHub file URL to a raw content URL.
    """
    if "github.com" in github_url:
        github_url = github_url.replace("/tree/", "/blob/")  # convert if needed
        if "/blob/" in github_url:
            return github_url.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")
    return None

# Helper: generate a unique filename
def get_unique_filename(folder, base_name):
    name, ext = os.path.splitext(base_name)
    counter = 1
    new_name = base_name
    while os.path.exists(os.path.join(folder, new_name)):
        new_name = f"{name}_{counter}{ext}"
        counter += 1
    return new_name

# Setup counting
downloaded_files_count = 0
all_files_count = len(list_comprehension_df)
# Loop through each row
for i, row in list_comprehension_df.iterrows():
    github_url = row['html']
    raw_url = convert_to_raw_url(github_url)  # Convert to raw URL if necessary

    if raw_url:
        base_filename  = raw_url.split('/')[-1]
        filename = get_unique_filename(downloaded_files_path, base_filename)
        file_path = os.path.join(downloaded_files_path, filename)
        try:
            response = requests.get(raw_url)
            response.raise_for_status()  # Raise error for bad status

            # Save the file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(response.text)

            print(f"Downloaded: {filename}")
            downloaded_files_count += 1
        except Exception as e:
            print(f"Failed to download {github_url}: {e}")
    else:
        print(f"Invalid GitHub URL: {github_url}")
# Summary of the download
print(f"Downloaded {downloaded_files_count} files out of {all_files_count} total files.")
print(f"Files are saved in: {downloaded_files_path}")
