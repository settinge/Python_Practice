# Load the CSV into a pandas DataFrame.
import pandas as pd
import numpy as np
import os

df = pd.read_csv("claims_raw.csv")

# Clean the data:
# Drop rows with a missing member_id (can't attribute a claim to no one).
df = df[df['member_id'].notna()]
print(df)
# Normalize drug_name and pharmacy_state to consistent casing (title case / uppercase).
df['drug_name'] = np.where(df['drug_name']!=df['drug_name'].str.istitle(), df['drug_name'].str.title(), df['drug_name'])
print(df)
df['pharmacy_state'] = np.where(df['pharmacy_state']!=df['pharmacy_state'].str.isupper(), df['pharmacy_state'].str.upper(), df['pharmacy_state'])
print(df)
# Parse fill_date into a proper datetime — note the inconsistent format in row C1004 (2024/01/18 vs 2024-01-15).
mask = df['fill_date'].str.contains("/")
df.loc[mask,'fill_date'] = df.loc[mask,'fill_date'].str.replace("/","-")
print(df)
# print(df['fill_date'].dtype)
# df.loc[df['fill_date'].str.contains("/")] = df['fill_date'].str.replace("/","-",regex=True)
# =df['fill_date'].str.replace("/","-")
# print(df)
# Handle missing total_cost — decide and justify: drop, impute with the mean cost for that drug, or flag it.
mask = df['total_cost'].isna()
unmask = df['total_cost'].notna()
df.loc[mask,"total_cost"] = df.loc[unmask,"total_cost"].mean()
print(df)
# df.loc[~df['total_cost'].notna()] = df.loc[df['total_cost'].notna()].astype('float').mean()
# Handle missing ndc_code — flag rows where it's blank rather than dropping (this matters for auditability in healthcare data).
print(df[df['ndc_code'].isna()])
# Transform:
# Add a cost_per_day column (total_cost / days_supply).
df['cost_per_day'] = round(df['total_cost']/df['days_supply'],2)
print(df)
# Add a fill_month column (e.g., "2024-01") for aggregation.
df['fill_month']= pd.to_datetime(df['fill_date']).dt.to_period('M')
print(df)
# Flag potential duplicate claims — same member_id + ndc_code filled within a suspiciously short window (e.g., < 25 days apart), which could indicate an early refill.
df['fill_date'] = pd.to_datetime(df['fill_date'],errors='coerce')
df = df.sort_values(['ndc_code','fill_date'])
df['days_since_last_fill'] = (df.groupby(['ndc_code'])['fill_date'].diff().dt.days)
print(df)
df['early_refill'] = df['days_since_last_fill'] <=25
print(df)
# print(duplicated_df)
# Aggregate:
# Produce a summary DataFrame: total cost and total claim count per member, per month.
first_summary = (df.groupby(['member_id','fill_month'])['total_cost'].sum())
print(first_summary)

# Produce a second summary: total cost and average cost_per_day per drug, across all members.
second_summary = df.groupby('member_id').agg({'total_cost':'sum', 'cost_per_day':'mean'})
print(second_summary)
# Write output:
# Write the cleaned, transformed claim-level data to output/claims_cleaned.csv.
os.makedirs("output/",exist_ok=True)
df.to_csv('output/claims_cleaned.csv')
# Write the two summary DataFrames to output/member_monthly_summary.csv and output/drug_summary.csv.
# Create the output/ directory if it doesn't already exist.
first_summary.to_csv('output/member_monthly_summary.csv')
second_summary.to_csv('output/drug_summary.csv')