# Part 2: Python / Pandas Tasks (aim for ~32 minutes — wrangling gets more time here)
# A. Load & Wrangle (~15 min — this is the heavy part)
# Load both CSVs.
# Standardize ndc_code formatting. NDC codes should all resolve to the same 11-digit unhyphenated form so they can be joined against formulary.csv (e.g., 00071-0155-23, 71015523, and 00071015523 should all normalize to the same value). Write a function to do this rather than one-off .str.replace() calls, since you'll reuse it.
# Trim whitespace and normalize casing on drug_name (note the leading/trailing spaces in RX003, and the ALL CAPS in RX006).
# Normalize unit to uppercase.
# Parse fill_date — note three different formats across rows (2024-01-05, 01/18/2024, 2024/01/22). Handle all three in one column.
# Handle the missing member_id in RX009 — decide whether to drop or flag, and justify it (hint: think about whether this row is usable for any downstream aggregation without a member).
# Handle the negative quantity in RX006 — flag and correct it.
# Handle missing total_cost (RX003) and missing copay (RX004) — pick and justify an imputation or flagging strategy for each; they may warrant different treatment from each other.
# Join the cleaned claims against formulary.csv on the standardized ndc_code. Note that RX011's NDC (99999-9999-99) won't match anything in the formulary — decide how to handle unmatched rows (this is deliberately similar to the "orphaned claims" pattern from the last exercise, just applied to a drug reference table instead of a member table).
# B. Transform (~7 min)
# Add a cost_per_day column (total_cost / days_supply).
# Add a fill_month column.
# Add an is_generic_available boolean pulled from the formulary join.
# Add a days_supply_per_fill_unit sanity column: for TAB units, quantity / days_supply should roughly equal doses-per-day — flag any row where this ratio seems implausible (e.g., over 10, which likely signals a data entry error rather than a real prescription).
# C. Flag Anomalies (~7 min)
# Early refill flag: for the same member_id + ndc_code (using the standardized NDC, not the raw messy one — this matters, since RX001/RX002/RX007 for M001 use two different raw formats of the same drug), flag fills that occur less than days_supply * 0.8 days after the previous fill (i.e., refilling meaningfully earlier than the prescription should have run out).
# Prior-auth risk flag: flag any claim where formulary.requires_prior_auth == 'Y' — these are claims worth a closer compliance look.
# Unmatched formulary flag: flag any claim (like RX011) that didn't match a formulary record at all.
# D. Aggregate (~5 min)
# Total total_cost and claim count per member.
# Average cost_per_day per formulary tier.
# Count of claims per pharmacy_id where requires_prior_auth == 'Y' — a plausible real question ("which pharmacies are submitting the most prior-auth-required claims").
# E. Write Output
# Write the cleaned/joined claims DataFrame to output/pharmacy_claims_cleaned.csv.
# Write the per-member summary to output/pharmacy_member_summary.csv.




import pandas as pd
import numpy as np
import os
import logging

logging.basicConfig(level = logging.INFO, format='%(levelname)s:%(message)s')
logger = logging.getLogger(__name__)

logging.basicConfig(level = logging.INFO, format = '%(levelname)s:%(message)s')
logger = logging.getLogger(__name__)

def load_data(pharmacy_path:str, formulary_path:str) -> tuple[pd.DataFrame, pd.DataFrame]:
    try:
        pharmacy_df = pd.read_csv(pharmacy_path)
        formulary_df = pd.read_csv(formulary_path)
        return pharmacy_df, formulary_df
    except Exception as e:
        print(e)

def standardize_formatting(df:pd.DataFrame) -> pd.DataFrame:
    df['ndc_code'] = df['ndc_code'].str.replace("-","")
    df['ndc_code'] = df['ndc_code'].str.zfill(11)
    return df

def parse_date(df:pd.DataFrame) -> pd.DataFrame:
    df['fill_date'] = pd.to_datetime(df['fill_date'],format='mixed',errors='coerce')
    return df

def handle_incorrect_values(df:pd.DataFrame) ->pd.DataFrame:
    df = df[~df['member_id'].isna()]
    neg_quantity = df['quantity']<0
    df.loc[neg_quantity,'quantity'] =  df.loc[neg_quantity,'quantity'].astype(int).abs()
    return df

def handle_missing_values(df:pd.DataFrame) ->pd.DataFrame:
    missing_value = df['copay'].isna()
    print(missing_value)
    df.loc[missing_value, 'copay'] = df.loc[~missing_value, 'copay'].mode()[0]
    missing_cost = df['total_cost'].isna()
    df.loc[missing_cost, 'total_cost'] = df.loc[~missing_cost, 'total_cost'].mean()
    return df

def transform_data(pharmacy_df:pd.DataFrame, formulary_df:pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    joined_df = pd.merge(pharmacy_df[['member_id','rx_claim_id','ndc_code','total_cost','days_supply','fill_date','quantity']], formulary_df, how='left',on="ndc_code",indicator=True)
    print(joined_df)
    only_pharmacy = joined_df.loc[joined_df["_merge"]=='left_only']
    joined_df['cost_per_day'] = joined_df['total_cost']/joined_df['days_supply']
    joined_df['fill_month'] = joined_df['fill_date'].dt.to_period("M")
    joined_df['is_generic'] = joined_df['generic_available']=='Y'
    joined_df['days_supply_per_fill_unit'] = joined_df['quantity']/joined_df['days_supply']
    invalid_quantity = joined_df.loc[joined_df['days_supply_per_fill_unit']<1]
    return only_pharmacy,joined_df,invalid_quantity


    
    
    


def normalize_casing(pharmacy_df:pd.DataFrame) -> pd.DataFrame:
    masked_drug= pharmacy_df['drug_name'].str.istitle()
    pharmacy_df.loc[~masked_drug,'drug_name'] = pharmacy_df.loc[~masked_drug,'drug_name'].str.title()
    pharmacy_df['drug_name'] = pharmacy_df['drug_name'].str.strip("")
    masked_unit = pharmacy_df['unit'].str.isupper()
    pharmacy_df.loc[~masked_drug,'unit'] = pharmacy_df.loc[~masked_drug,'unit'].str.upper()
    return pharmacy_df

def anomalies(joined_df:pd.DataFrame)  -> tuple[pd.DataFrame, pd.DataFrame]:
    joined_df['early_refills'] = joined_df.groupby(['member_id','ndc_code'])['fill_date'].diff().dt.days
    early_refills = joined_df.loc[joined_df['early_refills']<15]
    prior_auth = joined_df.loc[joined_df['requires_prior_auth']=='Y']
    total_cost_member = joined_df.groupby(['member_id']).agg({"rx_claim_id":"count","total_cost":"sum"})
    return joined_df, early_refills,prior_auth,total_cost_member


    

def main(pharmacy_path:str = "pharmacy_claims.csv", formulary_path:str = "formulary.csv") -> None:
    pharmacy_df, formulary_df = load_data(pharmacy_path, formulary_path)
    logger.info("Loaded %d pharmacy rows, %d formulary rows", len(pharmacy_df),len(formulary_df))
    pharmacy_df = standardize_formatting(pharmacy_df)
    formulary_df = standardize_formatting(formulary_df)
    pharmacy_df = normalize_casing(pharmacy_df)
    print(pharmacy_df)
    print(formulary_df)
    pharmacy_df = parse_date(pharmacy_df)
    print(pharmacy_df)
    pharmacy_df = handle_incorrect_values(pharmacy_df)
    print(pharmacy_df)
    pharmacy_df = handle_missing_values(pharmacy_df)
    print(pharmacy_df)
    only_pharm,joined_df,invalid_quantity = transform_data(pharmacy_df,formulary_df)
    print(joined_df)
    logger.info("number of records only appearing in pharamcy_df %d ", len(only_pharm))
    logger.info("invalid prescription quantity recrods %s ", invalid_quantity.to_string())
    joined_df, early_refills,prior_auth,total_cost_member = anomalies(joined_df)
    print(early_refills)
    print(prior_auth)
    print(total_cost_member)


if __name__ =='__main__':
    main()