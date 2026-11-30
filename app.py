import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Kirana Mandi Intelligence",
    page_icon="🛒",
    layout="wide",
)


@st.cache_data
def load_data():
    prices_df = pd.read_csv("data/processed/clean_mandi_prices.csv")
    prices_df["date"] = pd.to_datetime(prices_df["date"])
    forecasts_df = pd.read_csv("data/processed/forecasts.csv")
    return prices_df, forecasts_df


prices_df, forecasts_df = load_data()

st.title("Kirana Mandi Intelligence")
st.caption("Wholesale Mandi Rates, Stock-Up Signals & Distributor Rate Checker for Retailers")

cities = sorted(forecasts_df["city"].unique().tolist())
selected_city = st.selectbox("Select City", cities)

city_prices_df = prices_df[prices_df["city"] == selected_city]
city_forecasts_df = forecasts_df[forecasts_df["city"] == selected_city]

stock_up_count = int((city_forecasts_df["signal"] == "STOCK UP").sum())
normal_count = int((city_forecasts_df["signal"] == "BUY NORMAL").sum())
wait_count = int((city_forecasts_df["signal"] == "WAIT").sum())

col1, col2, col3, col4 = st.columns(4)
col1.metric("City", selected_city)
col2.metric("Stock Up Signals", stock_up_count)
col3.metric("Buy Normal", normal_count)
col4.metric("Wait Signals", wait_count)

st.divider()

selected_commodity = st.selectbox(
    "Select Commodity to Inspect",
    city_forecasts_df["commodity"].tolist(),
)

item_forecast = city_forecasts_df[city_forecasts_df["commodity"] == selected_commodity].iloc[0]
item_history = city_prices_df[city_prices_df["commodity"] == selected_commodity].tail(90)

st.subheader(f"{selected_commodity} ({item_forecast['unit_pack']})")

m1, m2, m3, m4 = st.columns(4)
m1.metric(
    "Today's Mandi Rate",
    f"₹{item_forecast['current_pack_price']:,.2f}",
    f"{item_forecast['expected_change_pct']:+.2f}% (14d est.)",
)
m2.metric("14-Day Predicted Rate", f"₹{item_forecast['predicted_14d_price']:,.2f}")
m3.metric("30-Day Average", f"₹{item_forecast['ma_30d']:,.2f}")
m4.metric("Price Rise Chance", f"{item_forecast['prob_increase_pct']}%")

if item_forecast["signal"] == "STOCK UP":
    st.success(f"Signal: STOCK UP — {item_forecast['reason']}")
elif item_forecast["signal"] == "WAIT":
    st.error(f"Signal: WAIT — {item_forecast['reason']}")
else:
    st.warning(f"Signal: BUY NORMAL — {item_forecast['reason']}")

left_col, right_col = st.columns([2, 1])

with left_col:
    st.markdown("**Last 90 Days Wholesale Pack Price Trend**")
    chart_df = item_history.set_index("date")[["pack_price", "ma_30d"]].rename(
        columns={"pack_price": "Mandi Pack Price (₹)", "ma_30d": "30-Day Avg (₹)"}
    )
    st.line_chart(chart_df)

with right_col:
    st.markdown("**Distributor Rate Checker**")
    quoted_price = st.number_input(
        f"Enter distributor quote for 1 {item_forecast['unit_pack']} (₹)",
        min_value=0.0,
        value=float(item_forecast["current_pack_price"]),
        step=10.0,
    )
    diff = quoted_price - float(item_forecast["current_pack_price"])
    diff_pct = (diff / float(item_forecast["current_pack_price"])) * 100

    if diff_pct <= 2.0:
        st.success(f"Fair Rate: ₹{diff:+.2f} ({diff_pct:+.1f}%) vs Mandi")
    elif diff_pct <= 5.0:
        st.warning(f"Slightly High: ₹{diff:+.2f} ({diff_pct:+.1f}%) vs Mandi — Negotiate")
    else:
        st.error(f"Overpriced: ₹{diff:+.2f} ({diff_pct:+.1f}%) above Mandi rate!")

st.divider()

st.subheader("Stock-Up Profit Calculator")
st.caption(f"Estimate extra profit if you stock up {selected_commodity} ({item_forecast['unit_pack']}) today")

calc_col1, calc_col2, calc_col3 = st.columns(3)

with calc_col1:
    extra_packs = st.number_input(
        f"Extra {item_forecast['unit_pack']} to buy",
        min_value=1,
        max_value=500,
        value=10,
        step=1,
    )

with calc_col2:
    buy_rate = st.number_input(
        "Your buying rate per pack (₹)",
        min_value=0.0,
        value=float(item_forecast["current_pack_price"]),
        step=10.0,
    )

with calc_col3:
    handling_cost = st.number_input(
        "Transport / storage cost per pack (₹)",
        min_value=0.0,
        value=25.0,
        step=5.0,
    )

total_investment = extra_packs * (buy_rate + handling_cost)
predicted_pack_rate = float(item_forecast["predicted_14d_price"])
expected_value = extra_packs * predicted_pack_rate
net_profit = expected_value - total_investment
roi_pct = (net_profit / total_investment) * 100 if total_investment > 0 else 0.0

res1, res2, res3, res4 = st.columns(4)
res1.metric("Total Investment", f"₹{total_investment:,.2f}")
res2.metric("14-Day Expected Value", f"₹{expected_value:,.2f}")
res3.metric("Estimated Net Profit", f"₹{net_profit:+,.2f}")
res4.metric("14-Day ROI", f"{roi_pct:+.2f}%")

if net_profit > 0:
    st.success(
        f"Profitable Stock-Up: {extra_packs} packs pe 14 din mein lagbhag ₹{net_profit:,.2f} extra margin ban sakta hai."
    )
elif net_profit == 0:
    st.info("Break-even: Extra stock uthane se koi khaas fayda nahi hoga.")
else:
    st.error(
        f"Risky Stock-Up: Current forecast ke hisaab se ₹{abs(net_profit):,.2f} ka nuksaan ho sakta hai. Normal stock hi rakho."
    )

st.divider()

st.subheader(f"All Commodities — {selected_city} Summary")
display_df = city_forecasts_df[
    [
        "commodity",
        "unit_pack",
        "current_pack_price",
        "predicted_14d_price",
        "prob_increase_pct",
        "signal",
        "reason",
    ]
].rename(
    columns={
        "commodity": "Item",
        "unit_pack": "Pack Size",
        "current_pack_price": "Today (₹)",
        "predicted_14d_price": "14d Forecast (₹)",
        "prob_increase_pct": "Rise Prob (%)",
        "signal": "Signal",
        "reason": "Why",
    }
)
st.dataframe(display_df, width="stretch", hide_index=True)

st.divider()

st.subheader("WhatsApp Morning Alert Preview")
alert_lines = [f"*Mandi Morning Update ({city_forecasts_df['date'].iloc[0]} - {selected_city})*\n"]
for _, row in city_forecasts_df.iterrows():
    alert_lines.append(
        f"• {row['commodity']} ({row['unit_pack']}): ₹{row['current_pack_price']:,.0f} | {row['signal']} ({row['prob_increase_pct']}% rise chance)"
    )
whatsapp_text = "\n".join(alert_lines)
st.code(whatsapp_text, language="text")
