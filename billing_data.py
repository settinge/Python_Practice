import pandas as pd
import numpy as np


# provider_name has inconsistent casing ("DR. JONES", "dr. smith") — normalize it.
# service_date has a mixed format in row B2004 (03/05/2024 vs 2024-03-01) — parse both correctly into a single datetime column.
# allowed_amount is missing in row B2002 — decide a fill strategy (e.g., impute using the average allowed_amount for that procedure_code).
# provider_name is missing in row B2004 — flag rather than drop, since provider_id still identifies the row.
# 2. Vectorizing (avoid .apply() / row-by-row loops)
# Create a charge_ratio column: allowed_amount / billed_amount. Do this with plain vectorized division, not .apply(lambda row: ...).
# Create a patient_age_group column bucketing patient_age into "Pediatric" (<18), "Adult" (18–64), "Senior" (65+) — use pd.cut rather than a .apply() with if/elif logic.
# 3. Conditional updates (.loc, targeted fixes)
# billed_amount in row B2004 is negative (a data entry error — billing amounts shouldn't be negative). Using .loc, replace any negative billed_amount values with their absolute value, without touching rows that are already valid.
# patient_age in row B2006 is 200 — clearly invalid. Using .loc, set any patient_age over 120 to NaN (flag as missing rather than guessing a real value).
# 4. Aggregating
# Per provider_id: total billed_amount, total allowed_amount, and claim count.
# Per procedure_code: average charge_ratio — this tells you, on average, what fraction of billed amount actually gets paid per procedure type.
# Per visit_type + month: total billed amount (you'll need a service_month column first, same pattern as the earlier fill_month example).
# 5. Flagging anomalies
# Duplicate billing: flag potential duplicate claims — same provider_id + procedure_code + service_date appearing more than once (could indicate double-billing).
# Unusual charge ratio: flag any claim where charge_ratio is below 0.5 (allowed amount is less than half of billed — could indicate a billing/coding error) or above 1.0 (allowed amount exceeds billed amount, which shouldn't happen).
# Rapid re-billing: similar to the earlier early-refill problem — flag if the same provider_id bills the same procedure_code for a claim within 3 days of a previous claim for that same combination (possible duplicate submission racing through before the first was processed).

def transform_data(data):
    df = pd.read_csv(data)
    print(df.head())
    print(df.info())
    print(df.shape)
    df['provider_name'] = np.where(df['provider_name']!=df['provider_name'].str.istitle(), df['provider_name'].str.title(), df['provider_name'])
    masked = df['service_date'].str.contains("/")
    print(masked)
    df.loc[masked, 'service_date'] = pd.to_datetime(df.loc[masked, 'service_date'],format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    df['service_date'] = pd.to_datetime(df['service_date'],errors='coerce')
    print(df)
    df['allowed_amount'] = df['allowed_amount'].fillna(value = df['allowed_amount'].mean())
    print(df)
    missing_provider_name = df.loc[df['provider_name'].isna()]
    print(missing_provider_name)
    df['charge_ratio'] = round(df['allowed_amount']/df['billed_amount'],2)
    negative_billed_amount = df['billed_amount']<0
    df.loc[negative_billed_amount,'billed_amount'] = df.loc[negative_billed_amount,'billed_amount'].abs()
    df['patient_age'] = df['patient_age'].mask(df['patient_age']>=120)
    provider_id_aggregates = df.groupby("provider_id").agg({"billed_amount":"sum","allowed_amount":"sum","claim_id":"count"})
    print(provider_id_aggregates)
    procedure_type_aggregates = df.groupby("procedure_code").agg({'charge_ratio':'mean'})
    print(procedure_type_aggregates)
    df['service_month'] = pd.to_datetime(df['service_date']).dt.to_period("M")
    visit_type_aggregates = df.groupby(["service_month","visit_type"]).agg({'billed_amount':'sum'}).reset_index()
    print(visit_type_aggregates)
    df = df.sort_values(['provider_id','procedure_code','service_date'])
    df['duplicate_dates'] = df.groupby(["provider_id","procedure_code"])["service_date"].diff().dt.days
    potential_duplicate_claims = df[df['duplicate_dates'] <15]
    print(df)
    print(potential_duplicate_claims)
    unusual_charge_ratio = df[(df['charge_ratio']<0.5) | (df['charge_ratio']>1)]
    print(unusual_charge_ratio)
    custom_edges = [0,18,65,100]
    labels = ["youth","adult","senior"]
    aged_buckets = pd.cut(df['patient_age'], bins=custom_edges, labels=labels)
    print(aged_buckets)








transform_data("billing_raw.csv")