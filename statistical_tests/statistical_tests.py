import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

def t_test(sample1, sample2):
    """
    Perform a two-sample t-test to compare the means of two independent samples.
    
    Parameters:
    sample1 (array-like): First sample data.
    sample2 (array-like): Second sample data.
    
    Returns:
    tuple: t-statistic and p-value of the test.
    """
    a = np.asarray(sample1, dtype=float)
    b = np.asarray(sample2, dtype=float)
    t_statistic, p_value = stats.ttest_ind(a, b, nan_policy='omit')
    return t_statistic, p_value

def mann_whitney_u_test(sample1, sample2):
    """
    Perform a Mann-Whitney U test to compare the distributions of two independent samples.
    
    Parameters:
    sample1 (array-like): First sample data.
    sample2 (array-like): Second sample data.
    
    Returns:
    tuple: U statistic and p-value of the test.
    """
    a = np.asarray(sample1, dtype=float)
    b = np.asarray(sample2, dtype=float)
    stat, p_value = stats.mannwhitneyu(a, b, alternative='two-sided')
    return stat, p_value

    """
    Perform a one-way ANOVA test to compare the means of multiple independent samples.
    
    Parameters:
    *samples (array-like): Variable number of sample data arrays.
    
    Returns:
    tuple: F-statistic and p-value of the test.
    """
    f_statistic, p_value = stats.f_oneway(*samples)
    return f_statistic, p_value

def paired_t_test(sample1, sample2):
    """
    Perform a paired t-test to compare the means of two related samples.
    
    Parameters:
    sample1 (array-like): First sample data.
    sample2 (array-like): Second sample data.
    
    Returns:
    tuple: t-statistic and p-value of the test.
    """

    a = np.asarray(sample1, dtype=float)
    b = np.asarray(sample2, dtype=float)
    if len(a) != len(b):
        raise ValueError("Samples must have the same length for a paired t-test.")
    t_statistic, p_value = stats.ttest_rel(a, b)
    return t_statistic, p_value

def summarize_significance(test_results, alpha=0.05, correction=None):
    """
    Given a mapping of test names → p-values, returns a dict of
    test names → (p-value, threshold-used, significant?).
    
    Parameters
    ----------
    test_results : dict
        Keys are descriptive names (str), values are p-values (float).
    alpha : float, default=0.05
        The family-wise error rate threshold.
    Returns
    -------
    dict
        Keys are the same as test_results; values are tuples
        (p_value, used_alpha, is_significant).
    """
    m = len(test_results)

    used_alpha = alpha

    summary = {}
    for name, p in test_results.items():
        summary[name] = (p, used_alpha, p < used_alpha)
    return summary

def cohen_d(sample1, sample2):
    # Calculate the means and standard deviations
    mean1 = sample1.mean()
    mean2 = sample2.mean()
    std1 = sample1.std()
    std2 = sample2.std()
    n1 = sample1.count()
    n2 = sample2.count()

    # Calculate Cohen's d
    pooled_std = ((n1 - 1) * std1**2 + (n2 - 1) * std2**2) / (n1 + n2 - 2)
    pooled_std = pooled_std**0.5
    return (mean1 - mean2) / pooled_std if pooled_std else 0

# read from WhyFlow Quiz - Config X=[1, 2] (Responses) - Form Responses 1.csv
# read from CodeQL Quiz - Config X=[1, 2] (Responses) - Form Responses 1.csv
whyflow1 = pd.read_csv('WhyFlow Quiz - Config 1 (Responses) - Form Responses 1.csv')
whyflow2 = pd.read_csv('WhyFlow Quiz - Config 2 (Responses) - Form Responses 1.csv')
codeql1 = pd.read_csv('CodeQL Quiz - Config 1 (Responses) - Form Responses 1.csv')
codeql2 = pd.read_csv('CodeQL Quiz - Config 2 (Responses) - Form Responses 1.csv')

# Row 6 represents the total number of correct answers for each question. Row 7 represents the number of empty answers for each question.
# For question 3 (since it is multiple choice), Row 7 and 8 represent the number of partially correct answers. Row 9 represents the number of empty answers for question 3.

# Correct answers for each question (Treat question 3 as multiple choice)

# Helper to extract the 4 arrays from any DataFrame
def extract_counts(df, wfcq=False):
    # Row 7 = total correct answers for Q1–Qn  → iloc[6]
    correct_vals = df.iloc[6, 1:].astype(int).to_numpy()
    questions = df.columns[1:]
    correct_s = pd.Series(correct_vals,
                      index=questions,
                      name="correct_count")    

    # Row 8 = total empty answers for Q1–Qn    → iloc[7]
    cols = list(range(1, 3)) + list(range(4, 11)) 
    # initailze empty_vals with shape of df
    empty_vals = np.zeros(len(questions))
    empty_vals = df.iloc[7, cols].astype(int).to_numpy()
    # append the empty answers for question 3
    if wfcq:
        empty_vals = np.append(empty_vals, int(df.iloc[10, 3]))
    else:
        empty_vals = np.append(empty_vals, int(df.iloc[9, 3]))
    empty_s = pd.Series(empty_vals, 
                        index=questions, 
                        name="empty_count")

    # Q3 specific data
    if wfcq:
        # For WhyFlow Quiz, Q3 has partial answers in rows 8 and 9
        q3_correct = df.iloc[6, 3]
        q3_partial = df.iloc[7:10, 3]
        q3_empty = df.iloc[10, 3]
        q3_part_s = pd.Series(q3_partial.values,
                        index=["part1", "part2", "part3"],
                        name="partial_count")
    else:
        q3_correct = df.iloc[6, 3]
        q3_partial = df.iloc[7:9, 3]
        q3_empty = df.iloc[9, 3]
        q3_part_s = pd.Series(q3_partial.values,
                        index=["part1", "part2"],
                        name="partial_count")

    return correct_s, empty_s, q3_part_s

# 2) Call it on each DataFrame
wf1_corr, wf1_empty, wf1_part  = extract_counts(whyflow1, wfcq=True)
wf2_corr, wf2_empty, wf2_part = extract_counts(whyflow2)
c1_corr, c1_empty, c1_part = extract_counts(codeql1, wfcq=True)
c2_corr, c2_empty, c2_part = extract_counts(codeql2)

wf_corr = wf1_corr + wf2_corr
wf_empty = wf1_empty + wf2_empty
wf_part = wf1_part + wf2_part
c_corr = c1_corr + c2_corr
c_empty = c1_empty + c2_empty
c_part = c1_part + c2_part

# Banner for the calculation of accuracy results
banner = """
========================================================================================================================================================
 .d8888b. 88888888888     d8888 88888888888 .d8888b.              d8888  .d8888b.   .d8888b.  888     888 8888888b.         d8888  .d8888b. Y88b   d88P 
d88P  Y88b    888        d88888     888    d88P  Y88b            d88888 d88P  Y88b d88P  Y88b 888     888 888   Y88b       d88888 d88P  Y88b Y88b d88P  
Y88b.         888       d88P888     888    Y88b.                d88P888 888    888 888    888 888     888 888    888      d88P888 888    888  Y88o88P   
 "Y888b.      888      d88P 888     888     "Y888b.            d88P 888 888        888        888     888 888   d88P     d88P 888 888          Y888P    
    "Y88b.    888     d88P  888     888        "Y88b.         d88P  888 888        888        888     888 8888888P"     d88P  888 888           888     
      "888    888    d88P   888     888          "888 888888 d88P   888 888    888 888    888 888     888 888 T88b     d88P   888 888    888    888     
Y88b  d88P    888   d8888888888     888    Y88b  d88P       d8888888888 Y88b  d88P Y88b  d88P Y88b. .d88P 888  T88b   d8888888888 Y88b  d88P    888     
 "Y8888P"     888  d88P     888     888     "Y8888P"       d88P     888  "Y8888P"   "Y8888P"   "Y88888P"  888   T88b d88P     888  "Y8888P"     888     
------------------------------------------------------------
                Statistical Tests Results
                   Accuracy Comparison
============================================================
"""
print(banner)

# 3) Print the results
print("\nWhyFlow Quiz Correct Answers:")
print(wf_corr)
print("\nWhyFlow Quiz Empty Answers:")
print(wf_empty)
print("\nWhyFlow Quiz Partial Answers:")
print(wf_part)
print("\nCodeQL Quiz Correct Answers:")
print(c_corr)
print("\nCodeQL Quiz Empty Answers:")
print(c_empty)
print("\nCodeQL Quiz Partial Answers:")
print(c_part)

# Make sure that all data is in the same format int
wf_corr = wf_corr.fillna(0).astype(int)
wf_empty = wf_empty.fillna(0).astype(int)
wf_part = wf_part.fillna(0).astype(int)
c_corr = c_corr.fillna(0).astype(int)
c_empty = c_empty.fillna(0).astype(int)
c_part = c_part.fillna(0).astype(int)

# 4) Perform statistical tests. CodeQL Quiz is the baseline, so we will compare WhyFlow Quiz Config 1 and Config 2 against it.
# Perform t-tests for correct answers
t_stat_corr, p_val_corr = t_test(wf_corr.values, c_corr.values)
t_stat_empty, p_val_empty = t_test(wf_empty.values, c_empty.values)
t_stat_part, p_val_part = t_test(wf_part.values, c_part.values)

# mann_whitney_u_test for non-parametric comparison
u_stat_corr, p_val_corr_mw = mann_whitney_u_test(wf_corr.values, c_corr.values)
u_stat_empty, p_val_empty_mw = mann_whitney_u_test(wf_empty.values, c_empty.values)
u_stat_part, p_val_part_mw = mann_whitney_u_test(wf_part.values, c_part.values)

# paired t-test for paired samples
paired_t_stat_corr, paired_p_val_corr = paired_t_test(wf_corr.values, c_corr.values)
paired_t_stat_empty, paired_p_val_empty = paired_t_test(wf_empty.values, c_empty.values)
paired_t_stat_part, paired_p_val_part = paired_t_test(wf_part.values, c_part.values)


# Print the results
print("\nStatistical Test Results:")

print("T-Test Results:")
print(f"WhyFlow Quiz Correct Answers vs CodeQL Quiz: t-statistic = {t_stat_corr}, p-value = {p_val_corr}")
print(f"WhyFlow Quiz Empty Answers vs CodeQL Quiz: t-statistic = {t_stat_empty}, p-value = {p_val_empty}")
print(f"WhyFlow Quiz Partial Answers vs CodeQL Quiz: t-statistic = {t_stat_part}, p-value = {p_val_part}")

print("\nMann-Whitney U Test Results:")
print(f"WhyFlow Quiz Correct Answers vs CodeQL Quiz: U-statistic = {u_stat_corr}, p-value = {p_val_corr_mw}")
print(f"WhyFlow Quiz Empty Answers vs CodeQL Quiz: U-statistic = {u_stat_empty}, p-value = {p_val_empty_mw}")
print(f"WhyFlow Quiz Partial Answers vs CodeQL Quiz: U-statistic = {u_stat_part}, p-value = {p_val_part_mw}")

# Paired T-Test Results
print("\nPaired T-Test Results:")
print(f"WhyFlow Quiz Correct Answers vs CodeQL Quiz: t-statistic = {paired_t_stat_corr}, p-value = {paired_p_val_corr}")
print(f"WhyFlow Quiz Empty Answers vs CodeQL Quiz: t-statistic = {paired_t_stat_empty}, p-value = {paired_p_val_empty}")
print(f"WhyFlow Quiz Partial Answers vs CodeQL Quiz: t-statistic = {paired_t_stat_part}, p-value = {paired_p_val_part}")


# Std deviation for each configuration
print("\nStandard Deviation Results:")
print(f"WhyFlow Quiz Correct Answers Std Dev: {wf_corr.std()}")
print(f"WhyFlow Quiz Empty Answers Std Dev: {wf_empty.std()}")
print(f"WhyFlow Quiz Partial Answers Std Dev: {wf_part.std()}")
print(f"CodeQL Quiz Correct Answers Std Dev: {c_corr.std()}")
print(f"CodeQL Quiz Empty Answers Std Dev: {c_empty.std()}")
print(f"CodeQL Quiz Partial Answers Std Dev: {c_part.std()}")


p_values = {
    "WhyFlow Quiz Correct Answers vs CodeQL Quiz (t-test)": p_val_corr,
    "WhyFlow Quiz Empty Answers vs CodeQL Quiz (t-test)": p_val_empty,
    "WhyFlow Quiz Partial Answers vs CodeQL Quiz (t-test)": p_val_part,
    "WhyFlow Quiz Correct Answers vs CodeQL Quiz (U-test)": p_val_corr_mw,
    "WhyFlow Quiz Empty Answers vs CodeQL Quiz (U-test)": p_val_empty_mw,
    "WhyFlow Quiz Partial Answers vs CodeQL Quiz (U-test)": p_val_part_mw,
    "WhyFlow Quiz Correct Answers vs CodeQL Quiz (paired t-test)": paired_p_val_corr,
    "WhyFlow Quiz Empty Answers vs CodeQL Quiz (paired t-test)": paired_p_val_empty,
    "WhyFlow Quiz Partial Answers vs CodeQL Quiz (paired t-test)": paired_p_val_part
}

# get decisions
decisions = summarize_significance(p_values, alpha=0.05, correction=None)

print("\n" + "="*60)
print("🔎\033[1m Significance Results \033[0m🔎")
print("="*60)
for test, (p, thr, sig) in decisions.items():
    status = "✅\033[92m SIGNIFICANT\033[0m" if sig else "❌\033[91m not significant\033[0m"
    print(f" • {test}: p={p:.4g} < {thr:.4g}? {status}")

print("\n" + "="*60)

# Calculate Cohen's d for each comparison
cohen_d_results = {
    "WhyFlow Quiz Correct Answers vs CodeQL Quiz": cohen_d(wf_corr, c_corr),
    "WhyFlow Quiz Empty Answers vs CodeQL Quiz": cohen_d(wf_empty, c_empty),
    "WhyFlow Quiz Partial Answers vs CodeQL Quiz": cohen_d(wf_part, c_part)
}

# Print Cohen's d results
print("\nCohen's d Results:")
for comparison, d in cohen_d_results.items():
    print(f" • {comparison}: Cohen's d = {d:.4f}")

# Save the results to a CSV file
results_df = pd.DataFrame({
    "Test": list(p_values.keys()),
    "P-Value": list(p_values.values()),
    "Significance": [decisions[test][2] for test in p_values.keys()],
})
results_df.to_csv('statistical_test_results.csv', index=False)

print("\nStatistical test results saved to 'statistical_test_results.csv'.")


# Banner for the calculation of nasa-tlx results
banner = """
==============================================================================================================================================
 .d8888b. 88888888888     d8888 88888888888 .d8888b.         888b    888        d8888  .d8888b.        d8888 88888888888 888      Y88b   d88P 
d88P  Y88b    888        d88888     888    d88P  Y88b        8888b   888       d88888 d88P  Y88b      d88888     888     888       Y88b d88P  
Y88b.         888       d88P888     888    Y88b.             88888b  888      d88P888 Y88b.          d88P888     888     888        Y88o88P   
 "Y888b.      888      d88P 888     888     "Y888b.          888Y88b 888     d88P 888  "Y888b.      d88P 888     888     888         Y888P    
    "Y88b.    888     d88P  888     888        "Y88b.        888 Y88b888    d88P  888     "Y88b.   d88P  888     888     888         d888b    
      "888    888    d88P   888     888          "888 888888 888  Y88888   d88P   888       "888  d88P   888     888     888        d88888b   
Y88b  d88P    888   d8888888888     888    Y88b  d88P        888   Y8888  d8888888888 Y88b  d88P d8888888888     888     888       d88P Y88b  
 "Y8888P"     888  d88P     888     888     "Y8888P"         888    Y888 d88P     888  "Y8888P" d88P     888     888     88888888 d88P   Y88b                                                                                                                                                                                                                                                                                  
------------------------------------------------------------
                Statistical Tests Results
                   NASA-TLX Comparison
============================================================
"""
print(banner)

# Statistical test calculations for NASA-TLX data
tlx_data = pd.read_csv('[WHYFLOW] Post-Task Questionnaire (Responses) - Form Responses 1.csv')

# Extract NASA-TLX scores for CodeQL and WhyFlow
tlx_codeql = tlx_data.iloc[0:12, 2:].astype(float)
tlx_whyflow = tlx_data.iloc[12:24, 2:].astype(float)

print("\nNASA-TLX Scores for CodeQL:")
print(tlx_codeql)
print("\nNASA-TLX Scores for WhyFlow:")
print(tlx_whyflow)

# Mental demand
mental_demand1 = tlx_codeql.iloc[:, 0].values
mental_demand2 = tlx_whyflow.iloc[:, 0].values

# Hurriedness
hurriedness1 = tlx_codeql.iloc[:, 1].values
hurriedness2 = tlx_whyflow.iloc[:, 1].values

# Perceived success
perceived_success1 = tlx_codeql.iloc[:, 2].values
perceived_success2 = tlx_whyflow.iloc[:, 2].values

# Effort
effort1 = tlx_codeql.iloc[:, 3].values
effort2 = tlx_whyflow.iloc[:, 3].values

# Stress
stress1 = tlx_codeql.iloc[:, 4].values
stress2 = tlx_whyflow.iloc[:, 4].values

# Perform t-tests for NASA-TLX scores
tlx_mental_demand_t_stat, tlx_mental_demand_p_val = t_test(mental_demand1, mental_demand2)
tlx_hurriedness_t_stat, tlx_hurriedness_p_val = t_test(hurriedness1, hurriedness2)
tlx_perceived_success_t_stat, tlx_perceived_success_p_val = t_test(perceived_success1, perceived_success2)
tlx_effort_t_stat, tlx_effort_p_val = t_test(effort1, effort2)
tlx_stress_t_stat, tlx_stress_p_val = t_test(stress1, stress2)  

# Perform Mann-Whitney U tests for NASA-TLX scores
tlx_mental_demand_u_stat, tlx_mental_demand_p_val_mw = mann_whitney_u_test(mental_demand1, mental_demand2)
tlx_hurriedness_u_stat, tlx_hurriedness_p_val_mw = mann_whitney_u_test(hurriedness1, hurriedness2)
tlx_perceived_success_u_stat, tlx_perceived_success_p_val_mw = mann_whitney_u_test(perceived_success1, perceived_success2)
tlx_effort_u_stat, tlx_effort_p_val_mw = mann_whitney_u_test(effort1, effort2)
tlx_stress_u_stat, tlx_stress_p_val_mw = mann_whitney_u_test(stress1, stress2)  

# Perform paired t-tests for NASA-TLX scores
paired_tlx_mental_demand_t_stat, paired_tlx_mental_demand_p_val = paired_t_test(mental_demand1, mental_demand2)
paired_tlx_hurriedness_t_stat, paired_tlx_hurriedness_p_val = paired_t_test(hurriedness1, hurriedness2)
paired_tlx_perceived_success_t_stat, paired_tlx_perceived_success_p_val = paired_t_test(perceived_success1, perceived_success2)
paired_tlx_effort_t_stat, paired_tlx_effort_p_val = paired_t_test(effort1, effort2)
paired_tlx_stress_t_stat, paired_tlx_stress_p_val = paired_t_test(stress1, stress2) 

# Print the NASA-TLX results
print("\nNASA-TLX Statistical Test Results:")
print("Mental Demand:")
print(f"  T-Test: t-statistic = {tlx_mental_demand_t_stat}, p-value = {tlx_mental_demand_p_val}")
print(f"  Mann-Whitney U Test: U-statistic = {tlx_mental_demand_u_stat}, p-value = {tlx_mental_demand_p_val_mw}")
print(f"  Paired T-Test: t-statistic = {paired_tlx_mental_demand_t_stat}, p-value = {paired_tlx_mental_demand_p_val}")  

print("Hurriedness:")
print(f"  T-Test: t-statistic = {tlx_hurriedness_t_stat}, p-value = {tlx_hurriedness_p_val}")
print(f"  Mann-Whitney U Test: U-statistic = {tlx_hurriedness_u_stat}, p-value = {tlx_hurriedness_p_val_mw}")
print(f"  Paired T-Test: t-statistic = {paired_tlx_hurriedness_t_stat}, p-value = {paired_tlx_hurriedness_p_val}")

print("Perceived Success:")
print(f"  T-Test: t-statistic = {tlx_perceived_success_t_stat}, p-value = {tlx_perceived_success_p_val}")
print(f"  Mann-Whitney U Test: U-statistic = {tlx_perceived_success_u_stat}, p-value = {tlx_perceived_success_p_val_mw}")
print(f"  Paired T-Test: t-statistic = {paired_tlx_perceived_success_t_stat}, p-value = {paired_tlx_perceived_success_p_val}")

print("Effort:")
print(f"  T-Test: t-statistic = {tlx_effort_t_stat}, p-value = {tlx_effort_p_val}")
print(f"  Mann-Whitney U Test: U-statistic = {tlx_effort_u_stat}, p-value = {tlx_effort_p_val_mw}")
print(f"  Paired T-Test: t-statistic = {paired_tlx_effort_t_stat}, p-value = {paired_tlx_effort_p_val}")

print("Stress:")
print(f"  T-Test: t-statistic = {tlx_stress_t_stat}, p-value = {tlx_stress_p_val}")
print(f"  Mann-Whitney U Test: U-statistic = {tlx_stress_u_stat}, p-value = {tlx_stress_p_val_mw}")
print(f"  Paired T-Test: t-statistic = {paired_tlx_stress_t_stat}, p-value = {paired_tlx_stress_p_val}")

# Print the standard deviations for each NASA-TLX category
print("\nStandard Deviations for NASA-TLX Categories:")
print(f"Mental Demand Std Dev: {tlx_codeql.iloc[:, 0].std()}")
print(f"Hurriedness Std Dev: {tlx_codeql.iloc[:, 1].std()}")
print(f"Perceived Success Std Dev: {tlx_codeql.iloc[:, 2].std()}")
print(f"Effort Std Dev: {tlx_codeql.iloc[:, 3].std()}")
print(f"Stress Std Dev: {tlx_codeql.iloc[:, 4].std()}") 

# Collect all NASA-TLX p-values
tlx_p_values = {
    "Mental Demand (t-test)": tlx_mental_demand_p_val,
    "Hurriedness (t-test)": tlx_hurriedness_p_val,
    "Perceived Success (t-test)": tlx_perceived_success_p_val,
    "Effort (t-test)": tlx_effort_p_val,
    "Stress (t-test)": tlx_stress_p_val,
    "Mental Demand (U-test)": tlx_mental_demand_p_val_mw,
    "Hurriedness (U-test)": tlx_hurriedness_p_val_mw,
    "Perceived Success (U-test)": tlx_perceived_success_p_val_mw,
    "Effort (U-test)": tlx_effort_p_val_mw,
    "Stress (U-test)": tlx_stress_p_val_mw,
    "Mental Demand (paired t-test)": paired_tlx_mental_demand_p_val,
    "Hurriedness (paired t-test)": paired_tlx_hurriedness_p_val,
    "Perceived Success (paired t-test)": paired_tlx_perceived_success_p_val,
    "Effort (paired t-test)": paired_tlx_effort_p_val,
    "Stress (paired t-test)": paired_tlx_stress_p_val
}

# Get decisions for NASA-TLX
tlx_decisions = summarize_significance(tlx_p_values, alpha=0.05, correction=None)

# Print the NASA-TLX significance results (all categories)
print("\n" + "="*60)
print("🔎\033[1m NASA-TLX Significance Results \033[0m🔎")
print("="*60)
for test, (p, thr, sig) in tlx_decisions.items():
    status = "✅\033[92m SIGNIFICANT\033[0m" if sig else "❌\033[91m not significant\033[0m"
    print(f" • {test}: p={p:.4g} < {thr:.4g}? {status}")
print("\n" + "="*60)

# Calculate Cohen's d for each NASA-TLX category
cohen_d_results = {
    "Mental Demand": cohen_d(tlx_codeql.iloc[:, 0], tlx_whyflow.iloc[:, 0]),
    "Hurriedness": cohen_d(tlx_codeql.iloc[:, 1], tlx_whyflow.iloc[:, 1]),
    "Perceived Success": cohen_d(tlx_codeql.iloc[:, 2], tlx_whyflow.iloc[:, 2]),
    "Effort": cohen_d(tlx_codeql.iloc[:, 3], tlx_whyflow.iloc[:, 3]),
    "Stress": cohen_d(tlx_codeql.iloc[:, 4], tlx_whyflow.iloc[:, 4])
}

# Print Cohen's d results
print("\nCohen's d Results for NASA-TLX Categories:")
for category, d in cohen_d_results.items():
    print(f" • {category}: Cohen's d = {d:.4f}")

# Save the NASA-TLX results to a CSV file
tlx_results_df = pd.DataFrame({
    "Test": list(tlx_p_values.keys()),
    "P-Value": list(tlx_p_values.values()),
    "Significance": [tlx_decisions[test][2] for test in tlx_p_values.keys()],
})
tlx_results_df.to_csv('nasa_tlx_statistical_test_results.csv', index=False)

print("\nNASA-TLX statistical test results saved to 'nasa_tlx_statistical_test_results.csv'.")

# Banner for the calculation of confidence and ease of use results
banner = """
                                                                                                        
==============================================================================================================================================
 .d8888b. 88888888888     d8888 88888888888 .d8888b.          .d88888b.         d8888 
d88P  Y88b    888        d88888     888    d88P  Y88b        d88P" "Y88b       d88888 
Y88b.         888       d88P888     888    Y88b.             888     888      d88P888 
 "Y888b.      888      d88P 888     888     "Y888b.          888     888     d88P 888 
    "Y88b.    888     d88P  888     888        "Y88b.        888     888    d88P  888 
      "888    888    d88P   888     888          "888 888888 888 Y8b 888   d88P   888 
Y88b  d88P    888   d8888888888     888    Y88b  d88P        Y88b.Y8b88P  d8888888888 
 "Y8888P"     888  d88P     888     888     "Y8888P"          "Y888888"  d88P     888 
                                                                    Y8b               
                                                                                      
------------------------------------------------------------
                Statistical Tests Results
                   Confidence and Ease of Use Comparison
============================================================
"""
print(banner)

# Read the confidence and ease of use data
qa = pd.read_csv('qa_confidence_ease.csv')

# Extract the confidence and ease of use scores for CodeQL and WhyFlow
confidence_whyflow = qa.iloc[:, 1].astype(float)
confidence_codeql = qa.iloc[:, 2].astype(float)

ease_whyflow = qa.iloc[:, 3].astype(float)
ease_codeql = qa.iloc[:, 4].astype(float)

print("\nConfidence Scores for WhyFlow:")
print(confidence_whyflow.mean())

print("\nConfidence Scores for CodeQL:")
print(confidence_codeql.mean())

print("\nEase of Use Scores for WhyFlow:")
print(ease_whyflow.mean())

print("\nEase of Use Scores for CodeQL:")
print(ease_codeql.mean())

# Perform t-tests for confidence and ease of use scores
confidence_t_stat, confidence_p_val = t_test(confidence_whyflow, confidence_codeql)
ease_t_stat, ease_p_val = t_test(ease_whyflow, ease_codeql)

# Perform Mann-Whitney U tests for confidence and ease of use scores
confidence_u_stat, confidence_p_val_mw = mann_whitney_u_test(confidence_whyflow, confidence_codeql)
ease_u_stat, ease_p_val_mw = mann_whitney_u_test(ease_whyflow, ease_codeql)

# Perform paired t-tests for confidence and ease of use scores
paired_confidence_t_stat, paired_confidence_p_val = paired_t_test(confidence_whyflow, confidence_codeql)
paired_ease_t_stat, paired_ease_p_val = paired_t_test(ease_whyflow, ease_codeql)

# Print the confidence and ease of use results
print("\nConfidence and Ease of Use Statistical Test Results:")
print("Confidence Scores:")
print(f"  T-Test: t-statistic = {confidence_t_stat}, p-value = {confidence_p_val}")
print(f"  Mann-Whitney U Test: U-statistic = {confidence_u_stat}, p-value = {confidence_p_val_mw}")
print(f"  Paired T-Test: t-statistic = {paired_confidence_t_stat}, p-value = {paired_confidence_p_val}")

print("Ease of Use Scores:")
print(f"  T-Test: t-statistic = {ease_t_stat}, p-value = {ease_p_val}")
print(f"  Mann-Whitney U Test: U-statistic = {ease_u_stat}, p-value = {ease_p_val_mw}")
print(f"  Paired T-Test: t-statistic = {paired_ease_t_stat}, p-value = {paired_ease_p_val}")

# Print the standard deviations for confidence and ease of use scores
print("\nStandard Deviations for Confidence and Ease of Use Scores:")
print(f"Confidence Scores Std Dev: {confidence_whyflow.std()}")
print(f"Ease of Use Scores Std Dev: {ease_whyflow.std()}")

# Collect all confidence and ease of use p-values
confidence_ease_p_values = {
    "Confidence Scores (t-test)": confidence_p_val,
    "Ease of Use Scores (t-test)": ease_p_val,
    "Confidence Scores (U-test)": confidence_p_val_mw,
    "Ease of Use Scores (U-test)": ease_p_val_mw,
    "Confidence Scores (paired t-test)": paired_confidence_p_val,
    "Ease of Use Scores (paired t-test)": paired_ease_p_val
}

# Get decisions for confidence and ease of use
confidence_ease_decisions = summarize_significance(confidence_ease_p_values, alpha=0.05, correction=None)

# Print the confidence and ease of use significance results
print("\n" + "="*60)
print("🔎\033[1m Confidence and Ease of Use Significance Results \033[0m🔎")
print("="*60)
for test, (p, thr, sig) in confidence_ease_decisions.items():
    status = "✅\033[92m SIGNIFICANT\033[0m" if sig else "❌\033[91m not significant\033[0m"
    print(f" • {test}: p={p:.4g} < {thr:.4g}? {status}")
print("\n" + "="*60)

# Calculate Cohen's d for confidence and ease of use scores
confidence_cohen_d = cohen_d(confidence_whyflow, confidence_codeql)
ease_cohen_d = cohen_d(ease_whyflow, ease_codeql)

# Print Cohen's d results for confidence and ease of use scores
print("\nCohen's d Results for Confidence and Ease of Use Scores:")
print(f" • Confidence Scores: Cohen's d = {confidence_cohen_d:.4f}")
print(f" • Ease of Use Scores: Cohen's d = {ease_cohen_d:.4f}")

# Save the confidence and ease of use results to a CSV file
confidence_ease_results_df = pd.DataFrame({
    "Test": [],
    "p-value": [],
    "Threshold": [],
    "Significant": [],
})

for test, (p, thr, sig) in confidence_ease_decisions.items():
    confidence_ease_results_df = confidence_ease_results_df._append({
        "Test": test,
        "p-value": p,
        "Threshold": thr,
        "Significant": sig,
    }, ignore_index=True)

confidence_ease_results_df.to_csv("confidence_ease_results.csv", index=False)

print("\nConfidence and Ease of Use statistical test results saved to 'confidence_ease_results.csv'.")

# End of the script
print("\nAll statistical tests completed successfully.")
print("Results saved to 'statistical_test_results.csv', 'nasa_tlx_statistical_test_results.csv', and 'confidence_ease_results.csv'.")