import os
from datetime import timedelta
import numpy as np
import pandas as pd


COMMODITY_SEASONALITY = {
    "Mustard Oil": {10: 0.035, 11: 0.03, 12: 0.025},
    "Refined Oil": {10: 0.03, 11: 0.025, 12: 0.02},
    "Sugar": {3: 0.02, 10: 0.03, 11: 0.02},
    "Toor Dal": {7: 0.02, 8: 0.025, 10: 0.02},
    "Chana Dal": {10: 0.025, 11: 0.02},
    "Wheat Atta": {3: -0.02, 4: -0.025},
    "Basmati Rice": {11: -0.02, 12: -0.015},
}


def get_seasonal_signal(commodity, reference_date):
    future_month = (reference_date + timedelta(days=20)).month
    boost = COMMODITY_SEASONALITY.get(commodity, {}).get(future_month, 0.0)

    if boost > 0:
        return boost, "Upcoming festive/wedding demand for this item"
    elif boost < 0:
        return boost, "Fresh harvest arrival expected to soften prices"
    return 0.0, "Normal seasonal supply"


def generate_forecasts(
    input_path="data/processed/clean_mandi_prices.csv",
    output_path="data/processed/forecasts.csv",
):
    df = pd.read_csv(input_path)
    df["date"] = pd.to_datetime(df["date"])

    results = []

    for (city, commodity), group in df.groupby(["city", "commodity"]):
        group = group.sort_values("date").reset_index(drop=True)
        latest = group.iloc[-1]
        recent = group.tail(14)

        x = np.arange(len(recent))
        y = recent["pack_price"].values
        slope = np.polyfit(x, y, 1)[0]

        current_price = float(latest["pack_price"])
        ma_30d = float(latest["ma_30d"])
        min_90d = float(latest["min_90d"])
        max_90d = float(latest["max_90d"])

        seasonal_boost, season_reason = get_seasonal_signal(commodity, latest["date"])

        projected_change = (slope * 7) + (current_price * seasonal_boost)
        predicted_price = current_price + projected_change
        expected_pct = (projected_change / current_price) * 100
        price_vs_ma = ((current_price - ma_30d) / ma_30d) * 100

        score = 50.0
        score += max(-20.0, min(20.0, expected_pct * 5.0))
        score += max(-15.0, min(15.0, -price_vs_ma * 5.0))

        if seasonal_boost > 0:
            score += 8
        elif seasonal_boost < 0:
            score -= 8

        prob_increase = int(max(15, min(90, round(score))))

        if prob_increase >= 65:
            signal = "STOCK UP"
        elif prob_increase <= 42:
            signal = "WAIT"
        else:
            signal = "BUY NORMAL"

        reasons = []
        if price_vs_ma < -1.0:
            reasons.append("Trading below 30-day average")
        elif price_vs_ma > 1.5:
            reasons.append("Trading above 30-day average")

        if slope > 0:
            reasons.append("Upward 14-day mandi trend")
        else:
            reasons.append("Softening 14-day mandi trend")

        reasons.append(season_reason)

        results.append({
            "date": latest["date"].strftime("%Y-%m-%d"),
            "city": city,
            "commodity": commodity,
            "unit_pack": latest["unit_pack"],
            "current_pack_price": round(current_price, 2),
            "ma_30d": round(ma_30d, 2),
            "min_90d": round(min_90d, 2),
            "max_90d": round(max_90d, 2),
            "predicted_14d_price": round(predicted_price, 2),
            "expected_change_pct": round(expected_pct, 2),
            "prob_increase_pct": prob_increase,
            "signal": signal,
            "reason": " | ".join(reasons),
        })

    forecast_df = pd.DataFrame(results)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    forecast_df.to_csv(output_path, index=False)

    print(f"Saved {len(forecast_df)} forecasts across {forecast_df['city'].nunique()} cities to {output_path}")
    print(
        forecast_df[
            ["city", "commodity", "current_pack_price", "predicted_14d_price", "prob_increase_pct", "signal"]
        ].head(10).to_string(index=False)
    )


if __name__ == "__main__":
    generate_forecasts()
