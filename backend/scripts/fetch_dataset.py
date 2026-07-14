from datasets import load_dataset
import pandas as pd
import os

print("Downloading HUPD sample (Jan 2016 filings)... this may take a few minutes.")

dataset_dict = load_dataset(
    "HUPD/hupd",
    name="sample",
    data_files="https://huggingface.co/datasets/HUPD/hupd/blob/main/hupd_metadata_2022-02-22.feather",
    icpr_label=None,
    train_filing_start_date="2016-01-01",
    train_filing_end_date="2016-01-21",
    val_filing_start_date="2016-01-22",
    val_filing_end_date="2016-01-31",
    trust_remote_code=True,
)

train_df = dataset_dict["train"].to_pandas()
val_df = dataset_dict["validation"].to_pandas()
df = pd.concat([train_df, val_df], ignore_index=True)
print(f"Raw rows fetched: {len(df)}")
print(df.columns.tolist())
print(df.head(1).T)


def build_source_url(row):
    num = str(row["patent_number"])
    if not num.startswith("US"):
        num = f"US{num}"
    return f"https://patents.google.com/patent/{num}"


df["source_url"] = df.apply(build_source_url, axis=1)


def build_source_url(row):
    num = row.get("patent_number") or row.get("publication_number")
    if not num:
        return ""
    num = str(num)
    if not num.startswith("US"):
        num = f"US{num}"
    return f"https://patents.google.com/patent/{num}"


df["source_url"] = df.apply(build_source_url, axis=1)

clean = df[
    [
        "patent_number",
        "title",
        "abstract",
        "filing_date",
        "date_published",
        "decision",
        "cpc_label",
        "ipc_label",
        "source_url",
    ]
].copy()

clean = clean[
    clean["title"].notna() &
    clean["abstract"].notna()
].reset_index(drop=True)

os.makedirs("data/raw", exist_ok=True)
clean.to_csv("data/raw/patents_corpus.csv", index=False)

print(f"Saved {len(clean)} cleaned patents to data/raw/patents_corpus.csv")
print(clean.head(3))
