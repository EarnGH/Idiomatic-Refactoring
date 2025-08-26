import os
import re
from openai import OpenAI
from dotenv import load_dotenv
import pandas as pd

# Load API key from .env
load_dotenv(".env")
client = OpenAI()

# Folder paths
input_folder = "downloaded_files"
output_root = "result"
os.makedirs(output_root, exist_ok=True)
csv_folder = "csv_files"

# Path to the CSV file containing file names and character counts
csv_file_path = os.path.join(csv_folder, 'base_code_summary.csv')

# Number of times to repeat the refactoring
num_repeats = 50  # Set to 1 for single refactoring, or adjust as needed

def execGpt(file_path, output_dir, reasoning=False, n=1):
    with open(file_path, "r", encoding="utf-8") as f:
        source_code = f.read()

    # Prompt
    model = "gpt-4o"
    messages = [
        {
            "role": "system",
            "content": (
                "You are a Python code reviewer. Refactor code from non-Pythonic to Pythonic style, and clearly separate your output into two sections:\n"
                "### Refactored Code:\n"
                "<Python code here>\n"
                "\n"
                "### Reasoning:\n"
                "1. Explanation of refactoring\n"
                "2. Pythonic idioms used\n"
                "3. Effect on behavior, performance, readability, or semantics"
            ),
        },
        {
            "role": "user",
            "content": (
                "Refactor the following Python code to be more Pythonic. Output must include both refactored code and the reasoning.\n\n"
                f"```python\n{source_code}\n```"
            ),
        }
    ]

    try:
        response = client.chat.completions.create(
            model=model,  # Model name for GPT
            messages=messages,  # Prompt
            max_completion_tokens=2048,  # Maximum number of tokens to generate
            temperature=0,  # Diversity of generated text (0.0(strict)~2.0(random))
        )
        result_text = response.choices[0].message.content

        # Create a folder for the current file
        os.makedirs(output_dir, exist_ok=True)

        # Extract sections from response
        refactored_code = extract_section(result_text, "Refactored Code")
        reasoning_text = extract_section(result_text, "Reasoning")

        # Write the refactored Python code
        with open(os.path.join(output_dir, f"refactored_{n}.py"), "w", encoding="utf-8") as f:
            f.write(refactored_code.strip() + "\n")

        if reasoning:
            # Write the reasoning
            with open(os.path.join(output_dir, "reasoning.txt"), "w", encoding="utf-8") as f:
                f.write(reasoning_text.strip() + "\n")

    except Exception as e:
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "error.txt"), "w", encoding="utf-8") as f:
            f.write(f"Error for file {file_path}: {e}")

def extract_section(text, section_title):
    pattern = rf"### {section_title}:\s*(.*?)(?=\n### |\Z)"
    match = re.search(pattern, text, re.DOTALL)
    raw = match.group(1).strip() if match else f"{section_title} section not found."
    if section_title == "Refactored Code":
        # Strip Markdown code fences
        raw = re.sub(r"^```(?:python)?\s*", "", raw)
        raw = re.sub(r"```$", "", raw)
    return raw.strip()

def main():
    # Load the CSV
    df = pd.read_csv(csv_file_path, keep_default_na=False)
    # Remove files whose character count exceeds 5000
    # old_df = df[df['chars'] <= 5000]
    # new_df = df[df['chars'] <= 5400]
    # diff_df = new_df.merge(old_df, how='outer', indicator=True).query('_merge == "left_only"').drop('_merge', axis=1)
    # print(diff_df)
    # df = diff_df.copy()
    df = df[df['chars'] <= 5400]
    print(f"Processing {len(df)} files based on character count.")
    for filename in os.listdir(input_folder):
        if filename not in df['file'].values:
            continue
        if filename.endswith(".py"):
            file_path = os.path.join(input_folder, filename)
            base_name = os.path.splitext(filename)[0]
            output_dir = os.path.join(output_root, base_name)
            for n in range(1, num_repeats+1):
                # Call the GPT function
                execGpt(file_path, output_dir, reasoning= n==1, n=n) 
                print(f"Processed: {filename} (Iteration {n}/{num_repeats})")
            print(f"Processed: {filename} - {n} iterations")
            # break  # Remove this to process all files

if __name__ == "__main__":
    main()
