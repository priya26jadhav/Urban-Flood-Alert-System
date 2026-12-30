# Urban Flood Alert System

A Streamlit app that estimates flood probability from 20 environmental, infrastructure
and planning scores, assigns an alert level, and notifies registered recipients by
email (Gmail) and SMS (Twilio).

> Demonstration project. It is not a real flood warning system.

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

Tests: `pytest`

## Alerts
Dry run is the default. To send for real, copy `.env.example` to `.env`, add your
credentials, set `ALERTS_LIVE=true`, and copy `data/recipients.example.csv` to
`data/recipients.csv`. Phone numbers use the +91... format. Only message people who agreed to receive alerts.
SMS to Indian numbers may need extra Twilio/DLT registration.

## Model
Linear Regression and Random Forest are compared on a 20% held-out split.

## Limitations
- In this dataset the target is exactly `0.005 * sum(20 features)`, which indicates
  synthetic data. Linear Regression therefore scores a perfect R². This does **not**
  show real-world forecasting accuracy.
- Location names (areas of Nashik) are labels in the data, not measured geography.
- Alert thresholds (0.54 / 0.57 / 0.60) are chosen for demonstration.
- No live sensor or weather feed; inputs are entered with sliders.

## Next steps
Use real rainfall and river-level data, and validate against past flood events.
