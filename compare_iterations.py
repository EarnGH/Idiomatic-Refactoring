import os
import pandas as pd

csv_folder = 'csv_files'

base_code_summary_file = 'selected_base_code_summary.csv'
refactored_code_summary_file = 'refactored_code_summary.csv'

numeric_cols = [
    'chars', 'lines', 'avg_line_length', 'comments',
    'functions', 'classes', 'ifs', 'loops', 'imports',
    'assigns', 'aug_assigns', 'list_comps', 'dict_comps',
    'set_comps', 'lambdas', 'ternaries', 'gunning_fog'
]

base_df = pd.read_csv(os.path.join(csv_folder, base_code_summary_file), keep_default_na=False)

result_folder = 'result'

results = []  # Collect results for all files

for name in os.listdir(result_folder):
    count_more = 0
    total_increase = 0
    csv_file_path = os.path.join(result_folder, name, refactored_code_summary_file)
    refactored_df = pd.read_csv(csv_file_path, keep_default_na=False)
    # Find the matching base row
    base_row = base_df[base_df['file'] == name + '.py']
    base_list_comps = base_row.iloc[0]['list_comps']
    refactored_list_comps = refactored_df['list_comps']
    more_df = refactored_list_comps[refactored_list_comps > base_list_comps]
    less_df = refactored_list_comps[refactored_list_comps < base_list_comps]
    count_more = len(more_df)
    count_less = len(less_df)
    total_increase = more_df.sum() - base_list_comps * count_more
    avg_increase = total_increase / len(refactored_df) if len(refactored_df) > 0 else 0

    
    print(f"File: {name}.py")
    print(f"Number of files where refactored has more list comprehensions: {count_more}/{len(refactored_df)}")
    print(f"Number of files where refactored has less list comprehensions: {count_less}/{len(refactored_df)}")
    print(f"Total increase in list comprehensions: {total_increase}")
    print(f"Average increase in list comprehensions: {avg_increase:.2f}")
    print(f'{"-" * 50}')

    results.append({
        'file': name + '.py',
        'count_more': count_more,
        'count_less': count_less,
        'total_increase': total_increase,
        'avg_increase': avg_increase,
        'num_refactored_files': len(refactored_df)
    })

# Save results to a DataFrame and CSV
results_df = pd.DataFrame(results)
results_df.to_csv(os.path.join(csv_folder, 'compare_iterations_list_comps.csv'), index=False)

# Optionally, print the DataFrame
print(results_df)