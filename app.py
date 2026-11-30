from urllib.parse import quote
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Kirana Mandi Intelligence",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data():
    prices_df = pd.read_csv("data/processed/clean_mandi_prices.csv")
    prices_df["date"] = pd.to_datetime(prices_df["date"])
    forecasts_df = pd.read_csv("data/processed/forecasts.csv")
    return prices_df, forecasts_df


prices_df, forecasts_df = load_data()

with st.sidebar:
    st.markdown("### Controls & Preferences")
    lang = st.radio("Language / भाषा", ["English", "हिंदी"], horizontal=True)
    dark_mode = st.toggle("Dark Mode", value=False)

    st.divider()

    cities = sorted(forecasts_df["city"].unique().tolist())
    selected_city = st.selectbox(
        "Select Mandi City" if lang == "English" else "मंडी शहर चुनें",
        cities,
    )

    city_prices_df = prices_df[prices_df["city"] == selected_city]
    city_forecasts_df = forecasts_df[forecasts_df["city"] == selected_city].copy()

    selected_commodity = st.selectbox(
        "Inspect Commodity" if lang == "English" else "सामान चुनें",
        city_forecasts_df["commodity"].tolist(),
    )

    st.divider()
    st.markdown("### Today's Overview" if lang == "English" else "### आज का हाल")
    stock_up_count = int((city_forecasts_df["signal"] == "STOCK UP").sum())
    normal_count = int((city_forecasts_df["signal"] == "BUY NORMAL").sum())
    wait_count = int((city_forecasts_df["signal"] == "WAIT").sum())

    if lang == "English":
        st.write(f"🟢 **Stock Up:** {stock_up_count} items")
        st.write(f"🟡 **Buy Normal:** {normal_count} items")
        st.write(f"🔴 **Wait:** {wait_count} items")
        st.caption(f"Updated: {city_forecasts_df['date'].iloc[0]}")
    else:
        st.write(f"🟢 **स्टॉक बढ़ाएं:** {stock_up_count} आइटम")
        st.write(f"🟡 **सामान्य खरीदें:** {normal_count} आइटम")
        st.write(f"🔴 **अभी रुकें:** {wait_count} आइटम")
        st.caption(f"अपडेट: {city_forecasts_df['date'].iloc[0]}")

if dark_mode:
    bg_main = "#0B1120"
    bg_card = "#1E293B"
    text_main = "#F1F5F9"
    text_muted = "#94A3B8"
    border_col = "#334155"
    chart_bg = "#1E293B"
    grid_col = "#334155"
else:
    bg_main = "#F8FAFC"
    bg_card = "#FFFFFF"
    text_main = "#0F172A"
    text_muted = "#64748B"
    border_col = "#E2E8F0"
    chart_bg = "#FFFFFF"
    grid_col = "#F1F5F9"

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {bg_main};
        color: {text_main};
    }}
    .block-container {{
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }}
    .hero-box {{
        background: linear-gradient(135deg, #0F766E 0%, #115E59 100%);
        padding: 1.35rem 1.75rem;
        border-radius: 14px;
        color: #FFFFFF;
        margin-bottom: 1.1rem;
        box-shadow: 0 4px 14px rgba(15, 118, 110, 0.18);
    }}
    .hero-title {{
        font-size: 1.7rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.02em;
    }}
    .hero-sub {{
        font-size: 0.93rem;
        color: #CCFBF1;
        margin-top: 0.25rem;
        margin-bottom: 0;
    }}
    .deal-card {{
        background-color: {bg_card};
        border: 1px solid {border_col};
        border-radius: 12px;
        padding: 0.95rem 1.1rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }}
    .deal-label {{
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: {text_muted};
        margin-bottom: 0.2rem;
    }}
    .deal-value {{
        font-size: 1.1rem;
        font-weight: 700;
        color: {text_main};
    }}
    .deal-sub {{
        font-size: 0.84rem;
        color: #0D9488;
        margin-top: 0.15rem;
    }}
    div[data-testid="stMetric"] {{
        background-color: {bg_card};
        border: 1px solid {border_col};
        padding: 14px 18px;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }}
    .signal-card {{
        padding: 0.95rem 1.2rem;
        border-radius: 12px;
        border-left: 5px solid;
        margin: 0.8rem 0 1rem 0;
    }}
    .signal-stock {{
        background-color: #ECFDF5;
        border-color: #059669;
        color: #065F46;
    }}
    .signal-wait {{
        background-color: #FEF2F2;
        border-color: #DC2626;
        color: #991B1B;
    }}
    .signal-normal {{
        background-color: #FFFBEB;
        border-color: #D97706;
        color: #92400E;
    }}
    .range-box {{
        background-color: {bg_card};
        border: 1px solid {border_col};
        border-radius: 12px;
        padding: 0.9rem 1.2rem;
        margin-bottom: 1.1rem;
    }}
    .wa-btn {{
        display: inline-block;
        background-color: #16A34A;
        color: #FFFFFF !important;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        border-radius: 10px;
        text-decoration: none;
        margin-top: 0.6rem;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

hero_sub = (
    "Wholesale mandi rates, 14-day price forecasts, distributor rate audit & margin calculator"
    if lang == "English"
    else "थोक मंडी भाव, 14-दिन का अनुमान, डिस्ट्रीब्यूटर रेट जांच और मुनाफा कैलकुलेटर"
)
st.markdown(
    f"""
    <div class="hero-box">
        <p class="hero-title">Kirana Mandi Intelligence — {selected_city}</p>
        <p class="hero-sub">{hero_sub}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

best_stock_row = city_forecasts_df.sort_values(by="expected_change_pct", ascending=False).iloc[0]
city_forecasts_df["vs_ma_pct"] = (
    (city_forecasts_df["current_pack_price"] - city_forecasts_df["ma_30d"]) / city_forecasts_df["ma_30d"]
) * 100
cheapest_row = city_forecasts_df.sort_values(by="vs_ma_pct", ascending=True).iloc[0]
biggest_drop_row = city_forecasts_df.sort_values(by="expected_change_pct", ascending=True).iloc[0]

d1, d2, d3 = st.columns(3)
with d1:
    lbl = "Top Stock-Up Pick" if lang == "English" else "सबसे फायदेमंद स्टॉक"
    st.markdown(
        f"""
        <div class="deal-card">
            <div class="deal-label">🟢 {lbl}</div>
            <div class="deal-value">{best_stock_row['commodity']} ({best_stock_row['unit_pack']})</div>
            <div class="deal-sub">₹{best_stock_row['current_pack_price']:,.0f} → {best_stock_row['expected_change_pct']:+.2f}% est.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with d2:
    lbl = "Cheapest vs 30d Avg" if lang == "English" else "30-दिन औसत से सबसे सस्ता"
    st.markdown(
        f"""
        <div class="deal-card">
            <div class="deal-label">🏷️ {lbl}</div>
            <div class="deal-value">{cheapest_row['commodity']} ({cheapest_row['unit_pack']})</div>
            <div class="deal-sub">₹{cheapest_row['current_pack_price']:,.0f} ({cheapest_row['vs_ma_pct']:+.2f}% vs avg)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with d3:
    lbl = "Price Drop / Wait Watch" if lang == "English" else "भाव गिरने की संभावना"
    st.markdown(
        f"""
        <div class="deal-card">
            <div class="deal-label">🔴 {lbl}</div>
            <div class="deal-value">{biggest_drop_row['commodity']} ({biggest_drop_row['unit_pack']})</div>
            <div class="deal-sub">₹{biggest_drop_row['current_pack_price']:,.0f} ({biggest_drop_row['expected_change_pct']:+.2f}% est.)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

item_forecast = city_forecasts_df[city_forecasts_df["commodity"] == selected_commodity].iloc[0]
item_history = city_prices_df[city_prices_df["commodity"] == selected_commodity].tail(90)

m1, m2, m3, m4 = st.columns(4)
m1.metric(
    f"{'Today Rate' if lang == 'English' else 'आज का भाव'} ({item_forecast['unit_pack']})",
    f"₹{item_forecast['current_pack_price']:,.2f}",
    f"{item_forecast['expected_change_pct']:+.2f}% (14d)",
)
m2.metric(
    "14-Day Forecast" if lang == "English" else "14-दिन का अनुमान",
    f"₹{item_forecast['predicted_14d_price']:,.2f}",
)
m3.metric(
    "30-Day Average" if lang == "English" else "30-दिन का औसत",
    f"₹{item_forecast['ma_30d']:,.2f}",
)
m4.metric(
    "Rise Probability" if lang == "English" else "तेजी की संभावना",
    f"{item_forecast['prob_increase_pct']}%",
)

sig = item_forecast["signal"]
if sig == "STOCK UP":
    card_cls = "signal-stock"
    badge = "🟢 RECOMMENDATION: STOCK UP" if lang == "English" else "🟢 सलाह: अभी स्टॉक बढ़ाएं (STOCK UP)"
elif sig == "WAIT":
    card_cls = "signal-wait"
    badge = "🔴 RECOMMENDATION: WAIT" if lang == "English" else "🔴 सलाह: अभी रुकें (WAIT)"
else:
    card_cls = "signal-normal"
    badge = "🟡 RECOMMENDATION: BUY NORMAL" if lang == "English" else "🟡 सलाह: सामान्य खरीद करें (BUY NORMAL)"

st.markdown(
    f"""
    <div class="signal-card {card_cls}">
        <strong>{badge} — {selected_commodity}</strong><br/>
        <span>{item_forecast['reason']}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

low_90 = float(item_forecast["min_90d"])
high_90 = float(item_forecast["max_90d"])
curr_p = float(item_forecast["current_pack_price"])
range_span = max(high_90 - low_90, 1.0)
pos_pct = int(max(0, min(100, round(((curr_p - low_90) / range_span) * 100))))

range_title = (
    f"90-Day Price Position: ₹{curr_p:,.0f} is at {pos_pct}% of the 90-day range (Low: ₹{low_90:,.0f} — High: ₹{high_90:,.0f})"
    if lang == "English"
    else f"90-दिन भाव की स्थिति: आज का भाव ₹{curr_p:,.0f} पिछले 90 दिनों के निचले (₹{low_90:,.0f}) और ऊपरी (₹{high_90:,.0f}) स्तर के {pos_pct}% पर है"
)
st.markdown(
    f"""
    <div class="range-box">
        <div style="font-size:0.88rem; font-weight:600; margin-bottom:0.45rem;">{range_title}</div>
        <div style="background:#E2E8F0; height:10px; border-radius:999px; position:relative;">
            <div style="background:linear-gradient(90deg, #10B981, #F59E0B, #EF4444); width:100%; height:10px; border-radius:999px; opacity:0.35;"></div>
            <div style="position:absolute; top:-4px; left:calc({pos_pct}% - 9px); width:18px; height:18px; background:#0F766E; border:2px solid #FFFFFF; border-radius:50%; box-shadow:0 1px 4px rgba(0,0,0,0.3);"></div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=item_history["date"],
        y=item_history["pack_price"],
        mode="lines",
        name="Mandi Pack Price (₹)" if lang == "English" else "मंडी पैक भाव (₹)",
        line=dict(color="#14B8A6" if dark_mode else "#0F766E", width=2.5),
        fill="tozeroy",
        fillcolor="rgba(20, 184, 166, 0.12)",
    )
)
fig.add_trace(
    go.Scatter(
        x=item_history["date"],
        y=item_history["ma_30d"],
        mode="lines",
        name="30-Day Moving Avg (₹)" if lang == "English" else "30-दिन औसत भाव (₹)",
        line=dict(color="#F59E0B", width=2, dash="dash"),
    )
)
fig.update_layout(
    title=f"{selected_commodity} — 90-Day Wholesale Trend ({item_forecast['unit_pack']})",
    xaxis_title="",
    yaxis_title="Price per Pack (₹)",
    hovermode="x unified",
    plot_bgcolor=chart_bg,
    paper_bgcolor=chart_bg,
    font=dict(color=text_main),
    margin=dict(l=20, r=20, t=50, b=20),
    height=360,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
fig.update_xaxes(showgrid=True, gridcolor=grid_col)
fig.update_yaxes(showgrid=True, gridcolor=grid_col)
st.plotly_chart(fig, use_container_width=True)

tab_names = (
    ["Retailer Tools (Audit & Profit)", "All Commodities Summary", "WhatsApp Morning Alert"]
    if lang == "English"
    else ["दुकानदार टूल्स (रेट जांच व मुनाफा)", "सभी सामानों की लिस्ट", "व्हाट्सएप सुबह का अपडेट"]
)
tab1, tab2, tab3 = st.tabs(tab_names)

with tab1:
    left_tool, right_tool = st.columns(2)

    with left_tool:
        st.markdown("#### Distributor Rate Checker" if lang == "English" else "#### डिस्ट्रीब्यूटर रेट जांचें")
        st.caption(
            "Check if your supplier quote is fair compared to today's mandi rate."
            if lang == "English"
            else "जानें कि सप्लायर का रेट आज के मंडी भाव से सही है या महंगा।"
        )
        quoted_price = st.number_input(
            f"{'Distributor quote for 1' if lang == 'English' else 'सप्लायर का रेट प्रति'} {item_forecast['unit_pack']} (₹)",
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

    with right_tool:
        st.markdown("#### Stock-Up Profit Calculator" if lang == "English" else "#### स्टॉक मुनाफा कैलकुलेटर")
        st.caption(
            "Estimate 14-day net margin on extra inventory."
            if lang == "English"
            else "अतिरिक्त माल खरीदने पर 14 दिनों में संभावित मुनाफा देखें।"
        )
        c1, c2 = st.columns(2)
        with c1:
            extra_packs = st.number_input(
                f"{'Extra' if lang == 'English' else 'अतिरिक्त'} {item_forecast['unit_pack']}",
                min_value=1,
                max_value=500,
                value=10,
                step=1,
            )
        with c2:
            handling_cost = st.number_input(
                "Transport/storage per pack (₹)" if lang == "English" else "भाड़ा/खर्च प्रति पैक (₹)",
                min_value=0.0,
                value=25.0,
                step=5.0,
            )

        buy_rate = float(item_forecast["current_pack_price"])
        total_inv = extra_packs * (buy_rate + handling_cost)
        expected_val = extra_packs * float(item_forecast["predicted_14d_price"])
        net_profit = expected_val - total_inv
        roi_pct = (net_profit / total_inv) * 100 if total_inv > 0 else 0.0

        p1, p2 = st.columns(2)
        p1.metric(
            "Est. Net Profit (14d)" if lang == "English" else "संभावित शुद्ध मुनाफा",
            f"₹{net_profit:+,.2f}",
            f"{roi_pct:+.2f}% ROI",
        )
        p2.metric(
            "Total Outlay" if lang == "English" else "कुल लागत",
            f"₹{total_inv:,.2f}",
        )

with tab2:
    st.markdown(f"#### {'All Commodities' if lang == 'English' else 'सभी सामानों का भाव'} — {selected_city}")
    styled_df = city_forecasts_df[
        [
            "commodity",
            "unit_pack",
            "current_pack_price",
            "predicted_14d_price",
            "prob_increase_pct",
            "signal",
            "reason",
        ]
    ].copy()

    def format_signal_badge(val):
        if val == "STOCK UP":
            return "🟢 STOCK UP"
        elif val == "WAIT":
            return "🔴 WAIT"
        return "🟡 BUY NORMAL"

    styled_df["signal"] = styled_df["signal"].apply(format_signal_badge)
    styled_df = styled_df.rename(
        columns={
            "commodity": "Item",
            "unit_pack": "Pack Size",
            "current_pack_price": "Today (₹)",
            "predicted_14d_price": "14d Forecast (₹)",
            "prob_increase_pct": "Rise Chance",
            "signal": "Signal",
            "reason": "Market Reason",
        }
    )
    st.dataframe(
        styled_df,
        width="stretch",
        hide_index=True,
        column_config={
            "Today (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "14d Forecast (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Rise Chance": st.column_config.ProgressColumn(
                min_value=0,
                max_value=100,
                format="%d%%",
            ),
        },
    )

with tab3:
    st.markdown("#### Ready-to-Forward WhatsApp Update" if lang == "English" else "#### व्हाट्सएप पर भेजने के लिए तैयार अपडेट")
    header_line = (
        f"*Mandi Morning Update ({city_forecasts_df['date'].iloc[0]} - {selected_city})*\n"
        if lang == "English"
        else f"*मंडी सुबह का अपडेट ({city_forecasts_df['date'].iloc[0]} - {selected_city})*\n"
    )
    alert_lines = [header_line]
    for _, row in city_forecasts_df.iterrows():
        alert_lines.append(
            f"• {row['commodity']} ({row['unit_pack']}): ₹{row['current_pack_price']:,.0f} | {row['signal']} ({row['prob_increase_pct']}%)"
        )
    wa_message = "\n".join(alert_lines)
    st.code(wa_message, language="text")

    wa_url = f"https://wa.me/?text={quote(wa_message)}"
    btn_text = "Send Directly on WhatsApp" if lang == "English" else "सीधे WhatsApp पर भेजें"
    st.markdown(f'<a href="{wa_url}" target="_blank" class="wa-btn">📲 {btn_text}</a>', unsafe_allow_html=True)
