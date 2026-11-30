import os
import pandas as pd


def clean_mandi_data(raw_path="data/raw/mandi_prices.csv", output_path="data/processed/clean_mandi_prices.csv"):
    df = pd.read_csv(raw_path)

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "city", "commodity", "modal_price_quintal"])
    df = df.drop_duplicates(subset=["date", "city", "commodity"])
    df = df.sort_values(by=["city", "commodity", "date"]).reset_index(drop=True)

    df["price_per_kg"] = (df["modal_price_quintal"] / 100.0).round(2)
    df["pack_price"] = (df["price_per_kg"] * df["pack_kg"]).round(2)
    df["min_pack_price"] = ((df["min_price_quintal"] / 100.0) * df["pack_kg"]).round(2)
    df["max_pack_price"] = ((df["max_price_quintal"] / 100.0) * df["pack_kg"]).round(2)

    grouped = df.groupby(["city", "commodity"])["pack_price"]
    df["ma_7d"] = grouped.transform(lambda s: s.rolling(window=7, min_periods=1).mean()).round(2)
    df["ma_30d"] = grouped.transform(lambda s: s.rolling(window=30, min_periods=1).mean()).round(2)
    df["min_90d"] = grouped.transform(lambda s: s.rolling(window=90, min_periods=1).min()).round(2)
    df["max_90d"] = grouped.transform(lambda s: s.rolling(window=90, min_periods=1).max()).round(2)
    df["pct_change_7d"] = grouped.transform(lambda s: s.pct_change(periods=7) * 100).fillna(0).round(2)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)

    latest = df.groupby(["city", "commodity"]).tail(1)[
        ["city", "commodity", "unit_pack", "pack_price", "ma_30d", "pct_change_7d"]
    ]
    print(f"Saved {len(df)} cleaned rows to {output_path}")
    print(latest.head(10).to_string(index=False))


if __name__ == "__main__":
    clean_mandi_data()
