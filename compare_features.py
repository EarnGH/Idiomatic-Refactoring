from scipy.stats import ttest_rel  # for paired comparison
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import scipy.stats as stats

csv_folder = 'csv_files'
plots_folder = 'plots'

# Load the dataframes
base_df = pd.read_csv(os.path.join(csv_folder, "selected_base_code_summary.csv"), keep_default_na=False)
refactored_df = pd.read_csv(os.path.join(csv_folder, "selected_refactored_code_summary.csv"), keep_default_na=False)

numeric_cols = [
    'chars','lines','avg_line_length','comments',
    'functions','classes','ifs','loops','imports',
    'assigns','aug_assigns','list_comps','dict_comps',
    'set_comps','lambdas','ternaries','gunning_fog'
]

results = []

for col in numeric_cols:
    # Drop rows with NaN to ensure paired comparison
    base = base_df[col]
    refactored = refactored_df[col]
    paired = pd.DataFrame({'base': base, 'refactored': refactored}).dropna()
    # print(paired)
    
    # Standard deviation of each column
    std_base = paired['base'].std()
    std_refactored = paired['refactored'].std()
    print(f"STD ({col}) (base): {std_base:.4f}")
    print(f"STD ({col}) (refactored): {std_refactored:.4f}")

    # stat, p = ttest_rel(paired['base'], paired['refactored'])
    # significant = p < 0.05
    # results.append({'metric': col, 'p_value': p, 'significant': significant})

    # Shapiro-Wilk test for normality
    # print(paired['base'])
    # statistic, p_value = stats.shapiro(paired['base'])
    # print(f"Shapiro-Wilk Test Statistic ({col}): {statistic}")
    # print(f"P-Value: {p_value}")
    
    # Wilcoxon
    try:
        stat, p = stats.wilcoxon(paired['base'], paired['refactored'])
        significant = p < 0.05
        results.append({'metric': col, 'p_value': p, 'significant': significant})
    except:
        results.append({'metric': col, 'p_value': np.nan, 'significant': False})



pval_df = pd.DataFrame(results)
# pval_df.to_csv(os.path.join(csv_folder, "selected_comparison_p_values.csv"), index=False)
print(pval_df.sort_values(by='p_value'))

# # Plotting: Barplot comparing means of each metric
# base_means = base_df[numeric_cols].mean()
# refactored_means = refactored_df[numeric_cols].mean()

# x = np.arange(len(numeric_cols))

# # safe log-scale change
# scaled_change = np.log1p(refactored_means) - np.log1p(base_means)

# fig, ax = plt.subplots(figsize=(14, 6))
# rects = ax.bar(numeric_cols, scaled_change)
# ax.set_ylabel('Log1p-Scaled Change')
# ax.set_title('Log Scaled Change in Code Metrics: Refactored vs Base')
# ax.set_xticklabels(numeric_cols, rotation=45, ha='right')

# plt.tight_layout()
# plt.savefig(os.path.join(plots_folder, 'log_scaled_change_barplot.png'))
# plt.show()

# combined_df = pd.concat((base_means, refactored_means), axis=1)
# combined_df.columns = ['original', 'AI-generated']
# print(combined_df)
# combined_df.to_csv(os.path.join(csv_folder, "selected_comparison.csv"))

