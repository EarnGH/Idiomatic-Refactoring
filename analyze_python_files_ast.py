import os
import ast
import warnings
import pandas as pd
from io import StringIO
from contextlib import redirect_stderr
import textstat
import tokenize
from io import StringIO

base_code_summary_file = 'base_code_summary.csv'
csv_folder = 'csv_files'

numeric_cols = [
    'chars', 'lines', 'avg_line_length', 'comments',
    'functions', 'classes', 'ifs', 'loops', 'imports',
    'assigns', 'aug_assigns', 'list_comps', 'dict_comps',
    'set_comps', 'lambdas', 'ternaries', 'gunning_fog'
]

def count_comments(source_code):
    tokens = tokenize.generate_tokens(StringIO(source_code).readline)
    return sum(1 for token in tokens if token.type == tokenize.COMMENT)

def analyze_python_files_ast(input_folder, output_file='base_code_summary.csv', selected=False):
    """
    Analyze Python files in a specified folder using AST and text statistics.
    Collects metrics like number of functions, classes, comments, and readability scores.
    """

    # Store results
    summary = []

    # Analyze each Python file
    for name in os.listdir(input_folder):
        if name.endswith('.py'):
            path_name = filename = name
        else:
            continue
        if selected and not filename.startswith('refactored'):
            continue
        file_path = os.path.join(input_folder, path_name)
        error_message = None
        source = ""

        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                source = f.read()
                # Gunning Fog readability score
                try:
                    gunning_fog = textstat.gunning_fog(source)
                except Exception:
                    gunning_fog = None
                # Capture SyntaxWarnings
                with warnings.catch_warnings(record=True) as w:
                    warnings.simplefilter("always", SyntaxWarning)
                    tree = ast.parse(source)
                    syntax_warnings = [str(warn.message) for warn in w if issubclass(warn.category, SyntaxWarning)]
                    if syntax_warnings:
                        error_message = " | ".join(syntax_warnings)
            except SyntaxError as e:
                error_message = f"SyntaxError: {e.msg} (line {e.lineno})"
                tree = None
            except Exception as e:
                error_message = f"{type(e).__name__}: {str(e)}"
                tree = None

        # Basic metrics
        num_chars = len(source)
        num_lines = source.count('\n') + 1
        avg_line_length = num_chars / num_lines if num_lines > 0 else 0
        num_comments = count_comments(source)

        # Default all AST metrics
        metrics = {
            'functions': None, 'classes': None, 'ifs': None, 'loops': None,
            'imports': None, 'assigns': None, 'aug_assigns': None,
            'list_comps': None, 'dict_comps': None, 'set_comps': None,
            'lambdas': None, 'ternaries': None
        }

        # If tree was parsed, extract AST metrics
        if tree is not None:
            def count(node_type):
                return sum(isinstance(node, node_type) for node in ast.walk(tree))

            metrics.update({
                'functions': count(ast.FunctionDef),
                'classes': count(ast.ClassDef),
                'ifs': count(ast.If),
                'loops': count((ast.For, ast.While)),
                'imports': count((ast.Import, ast.ImportFrom)),
                'assigns': count(ast.Assign),
                'aug_assigns': count(ast.AugAssign),
                'list_comps': count(ast.ListComp),
                'dict_comps': count(ast.DictComp),
                'set_comps': count(ast.SetComp),
                'lambdas': count(ast.Lambda),
                'ternaries': count(ast.IfExp),
            })

        # Add all data to summary
        summary.append({
            'file': filename,
            'error': 1 if error_message else 0,
            'error_message': error_message,
            'chars': num_chars,
            'lines': num_lines,
            'avg_line_length': round(avg_line_length, 2),
            'comments': num_comments,
            **metrics,
            'gunning_fog': gunning_fog
        })

    # Save and print
    df = pd.DataFrame(summary)
    # with pd.option_context('display.max_columns', None, 'display.expand_frame_repr', False):
    #     print(df)
    #     print(df.describe)
    #     print(f'----------------------------------------------------------')
    if selected:
        original_file_name = os.path.basename(input_folder)
        # save the DataFrames to a CSV file
        df.to_csv(os.path.join(input_folder, output_file), index=False)

        # Compute the mean for numeric columns only
        df_mean = df[numeric_cols].mean().to_frame().T

        # Set a custom row index
        df_mean.index = [original_file_name + '.py']
        
        return df_mean
    else:
        print(df)
        df.to_csv(os.path.join(csv_folder, output_file), index=False)
        return df

def main():
    base_folder = 'downloaded_files'  # Folder containing Python files
    refactored_folder = 'result'  # Folder containing Python files
    base_output_file = base_code_summary_file  # Output CSV file
    refactored_output_file = 'refactored_code_summary.csv'  # Output CSV file
    analyze_python_files_ast(base_folder, base_output_file)

    # Analyze each folder
    final_df_list = []
    for folder_name in os.listdir(refactored_folder):
        full_path = os.path.join(refactored_folder, folder_name)
        if os.path.isdir(full_path):  # Check if it's a directory
            df_mean = analyze_python_files_ast(full_path, output_file='refactored_code_summary.csv', selected=True)
            final_df_list.append(df_mean)
    # Combine all means into a single DataFrame
    final_df = pd.concat(final_df_list, ignore_index=False)
    final_df = final_df.reset_index()  # Moves the index into a column
    final_df.rename(columns={'index': 'file'}, inplace=True)
    print(final_df)
    # Save the final DataFrame to a CSV file
    final_df.to_csv(os.path.join(csv_folder, f'selected_{refactored_output_file}'), index=True)
    
    # save the selected base code summary file
    base_df = pd.read_csv(os.path.join(csv_folder, base_code_summary_file), keep_default_na=False)
    base_df = base_df[base_df['file'].isin(final_df['file'])]
    base_df.to_csv(os.path.join(csv_folder, f'selected_{base_code_summary_file}'), index=False)

if __name__ == "__main__":
    main()
