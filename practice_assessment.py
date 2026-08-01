# A. Load & Clean (~10 min)
# Load both CSVs into DataFrames.
# Normalize first_name/last_name casing to Title Case in enrollment.
# Normalize state to uppercase.
# Normalize plan_type to uppercase.
# Parse dob, enrollment_date, termination_date, and service_date as proper datetimes.
# Handle the missing first_name in M004 — flag it rather than dropping the row (first_name_missing boolean column, or fill with "UNKNOWN" — justify your choice).
# Fix the negative billed_amount in C003 — claims shouldn't have negative billed amounts (use .loc, targeted, not a blanket rewrite of the whole column).
# Handle the missing billed_amount in C005 — impute using the mean billed_amount for that procedure_code, computed from valid rows.
# Normalize claim_status casing ("paid" → "Paid").
# B. Transform (~5–7 min)
# Add an age column to enrollment, computed from dob as of today.
# Add an is_active boolean column to enrollment — True if termination_date is null (still enrolled).
# In claims, add a claim_month column ("2023-03" format).
# C. Flag Anomalies (~5–7 min)
# Orphaned claims: flag any claim in claims whose member_id does not exist in enrollment (this should catch C009).
# Duplicate billing: flag potential duplicate claims — same member_id + procedure_code billed within 7 days of each other (this should catch C001/C002/C010 for M001).
# D. Aggregate (~5 min)
# Total billed_amount and claim count per member, for Paid claims only.
# Average billed_amount per procedure_code, across all valid (non-orphaned) claims.
# E. Write Output
# Write the cleaned claims DataFrame to output/claims_cleaned.csv.
# Write the per-member summary to output/member_summary.csv.
import pandas as pd
import numpy as np
import os

def load_normalize(enrollment_data, claims_data):
    pd.set_option('display.max_columns', None)
    enrollment_data = pd.read_csv(enrollment_data)
    claims_data = pd.read_csv(claims_data)
    to_title = ["first_name", "last_name","claim_status"]
    to_upper = ["plan_type","state"]
    to_datetime = ["dob","enrollment_date","termination_date","service_date"]
    for non_title in range(0,len(to_title)):
        if non_title <2:
            title(enrollment_data, to_title[non_title])
        else:
            title(claims_data,to_title[non_title])
    print(enrollment_data.head())
    print(claims_data.head())
    for non_upper in to_upper:
        upper(enrollment_data, non_upper)
    print(enrollment_data.head())
    print(claims_data.head())
    for not_datetime in range(0,len(to_datetime)):
        if not_datetime <3:
            datetime(enrollment_data,to_datetime[not_datetime])
        else:
            datetime(claims_data, to_datetime[not_datetime])
    handle_missing_data(enrollment_data, claims_data)

def handle_missing_data(enrollment_df, claims_df):
    missing_data = ["first_name","billed_amount","billed_amount"]
    for data in range(0,len(missing_data)):
        if data == 0:
            missing_column(enrollment_df, missing_data[0],"missing")
        elif data ==1:
            missing_column(claims_df, missing_data[1],"missing")
        else:
            missing_column(claims_df, missing_data[2],"negative")

    print(claims_df)
    claims_df.loc[claims_df["billed_amount"].isna(),"billed_amount"] = claims_df["billed_amount"].mean()
    print(enrollment_df)
    print(claims_df)
    transform(enrollment_df, claims_df)

def transform(enrollment_df, claims_df):
    today = pd.Timestamp.now()
    enrollment_df['age'] = round((today - enrollment_df['dob']).dt.days/365,0)
    print(enrollment_df)
    missing_column(enrollment_df,"termination_date","missing")
    enrollment_df.rename(columns = {"missing_termination_date":"active"},inplace=True)
    print(enrollment_df)
    claims_df["claim_month"] = claims_df["service_date"].dt.to_period("M")
    print(claims_df)
    anomalies(enrollment_df, claims_df)

def anomalies(enrollment_df, claims_df):
    joined_data = pd.merge(claims_df, enrollment_df, how="left",on="member_id", indicator=True)
    not_in_enrollment = joined_data.loc[joined_data['_merge']=='left_only', ['claim_id','service_date']]
    # print(not_in_enrollment)
    claims_df['service_date_diff'] = claims_df.groupby(['member_id','procedure_code'])['service_date'].diff().dt.days
    print(claims_df)
    duplicate_claims = claims_df[claims_df['service_date_diff']<15]
    print(duplicate_claims)
    aggregate(enrollment_df, claims_df,not_in_enrollment)

def aggregate(enrollment_df, claims_df,not_in_enrollment):
    claim_aggregate = claims_df.loc[claims_df['missing_billed_amount']==False]
    total_billed_amount_member = claim_aggregate.groupby(["member_id"]).agg({"billed_amount":"sum","claim_id":"count"})
    print(total_billed_amount_member)
    orphaned_claims = not_in_enrollment['claim_id'].values
    claims_df['orphaned']= claims_df['claim_id'].isin(orphaned_claims)
    print(claims_df)
    setup_aggregate = claims_df.loc[claims_df['orphaned']==False]
    avg_billed_procedure = setup_aggregate.groupby(["procedure_code"]).agg({"billed_amount":"mean"})
    print(avg_billed_procedure)
    os.makedirs("assessment",exist_ok=True)





def title(df, column_name):
    not_title = ~df[column_name].str.istitle()
    df.loc[not_title,column_name] = df.loc[not_title,column_name].str.title()

def upper(df, column_name):
    not_title = ~df[column_name].str.isupper()
    df.loc[not_title,column_name] = df.loc[not_title,column_name].str.upper()

def datetime(df, column_name):
   df[column_name] = pd.to_datetime(df[column_name],errors='coerce')

def missing_column(df, column_name, type):
    new_column = f'{type}_{column_name}'
    if type == 'missing':
        df[new_column] = df[column_name].isna()
    else:
        df[new_column] = df[column_name]<0
        df.loc[df[column_name]<0,column_name] = np.nan





load_normalize("enrollment.csv","claims.csv")