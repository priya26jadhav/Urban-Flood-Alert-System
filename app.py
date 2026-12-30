import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from alerts import send_alerts
from model import FEATURES, alert_level, load_data, train

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")


@st.cache_resource
def setup():
    df = load_data(ROOT / "data" / "flood_data.csv")
    return (df, *train(df))


def load_recipients():
    path = ROOT / "data" / "recipients.csv"
    if not path.exists():
        path = ROOT / "data" / "recipients.example.csv"
    return pd.read_csv(path, dtype=str)


def main():
    st.title("Urban Flood Alert System")
    st.caption("Demonstration only. Trained on synthetic-style data; not for real warnings.")
    df, model, name, scores = setup()

    st.subheader("Model comparison (held-out 20%)")
    st.dataframe(pd.DataFrame(scores).T.style.format("{:.6f}"))

    location = st.sidebar.selectbox("Location", sorted(df["Location"].unique()))
    values = {
        f: st.sidebar.slider(f, int(df[f].min()), int(df[f].max()), int(df[f].median()))
        for f in FEATURES
    }
    probability = float(model.predict(pd.DataFrame([values]))[0])
    level = alert_level(probability)

    st.subheader(f"Prediction for {location}")
    st.metric(f"Flood probability ({name})", f"{probability:.1%}")
    st.write(f"Alert level: **{level or 'No alert'}**")

    st.subheader("Average predicted risk by location (dataset rows)")
    ranking = df.assign(Risk=model.predict(df[FEATURES])).groupby("Location")["Risk"].mean()
    st.bar_chart(ranking)

    st.subheader("Send alerts")
    live = os.getenv("ALERTS_LIVE") == "true"
    st.info("LIVE mode: real messages will be sent." if live else "Dry run: nothing is sent.")
    confirmed = st.checkbox(f"I confirm an alert for {location}", key=f"ok-{location}-{level}")
    if st.button("Send alerts", disabled=not (level and confirmed)):
        results = send_alerts(load_recipients(), location, level, dry_run=not live)
        for line in results or [f"No recipients registered for {location}."]:
            st.write(line)


if __name__ == "__main__":
    main()
