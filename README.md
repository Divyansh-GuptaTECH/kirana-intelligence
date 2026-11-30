# 🛒 Kirana Mandi Intelligence

Automated B2B mandi price intelligence & forecasting dashboard for local kirana retailers — featuring multi-city wholesale rates, 14-day forecasts, stock-up signals, distributor rate auditor, and a profit calculator.

🔗 **Live Dashboard:** [kirana-intelligence.streamlit.app](https://kirana-intelligence.streamlit.app/)

## Key Features
- **90-Day Price Trends & 14-Day Forecasts:** Interactive Plotly charts with 30-day moving averages and 90-day price range position.
- **Actionable Buy Signals:** Automated `STOCK UP`, `BUY NORMAL`, and `WAIT` recommendations with rise probability.
- **Distributor Rate Checker & Profit Calculator:** Verify supplier quotes against mandi rates and estimate 14-day net ROI.
- **Bilingual & Theme Support:** Instant **English / हिंदी** toggle, **Light / Dark mode**, and one-click **WhatsApp Morning Alert** sharing.
- **Automated Daily Pipeline:** GitHub Actions workflow (`daily_pipeline.yml`) collects, cleans, and updates mandi price forecasts daily.

## Tech Stack
- **Frontend:** Streamlit, Plotly, Custom CSS
- **Data & Forecasting:** Python, pandas
- **Automation:** GitHub Actions
