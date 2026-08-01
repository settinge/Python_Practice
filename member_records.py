import pandas as pd
import json

def load_records(file_path):
    with open("member_records.json") as file_object:
        json_df =json.load(file_object)
    # print(json_df.head())
    # json_df = json_df.iloc[0:2]
    # print(json_df)
    # breakpoint()
    for row in json_df:
        if not row.get("claims"):
            row["claims"] =[{}]
    json_df_normalized = pd.json_normalize(json_df, record_path = "claims", meta=["member_id","plan"])
    print(json_df_normalized)
    not_upper_plan = ~json_df_normalized["plan"].str.isupper()
    json_df_normalized.loc[not_upper_plan,"plan"] = json_df_normalized.loc[not_upper_plan,"plan"].str.upper()
    print(json_df_normalized)
    claims_aggregate = json_df_normalized.groupby(["member_id"]).agg({"amount":"sum"})
    no_claims = json_df_normalized.loc[json_df_normalized["amount"].isna()]
    print(claims_aggregate)
    print(no_claims)








load_records("member_records.json")