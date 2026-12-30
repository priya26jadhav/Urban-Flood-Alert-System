from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

import alerts
from model import alert_level, load_data, train

ROOT = Path(__file__).parent.parent


def test_alert_levels():
    assert [alert_level(p) for p in (0.5, 0.54, 0.57, 0.60)] == [None, "Yellow", "Orange", "Red"]


def test_model_quality_and_no_personal_data():
    df = load_data(ROOT / "data" / "flood_data.csv")
    assert not {"Email", "Phone Number"} & set(df.columns)
    _, _, scores = train(df)
    assert max(s["R2"] for s in scores.values()) > 0.99


def test_dry_run_never_sends(monkeypatch):
    def boom(*args):
        raise AssertionError("sent")

    monkeypatch.setattr(alerts, "send_email", boom)
    monkeypatch.setattr(alerts, "send_sms", boom)
    r = pd.DataFrame([{"Location": "A", "Email": "a@example.com"}])
    assert len(alerts.send_alerts(r, "A", "Red")) == 1


def test_app_runs_and_alerts(monkeypatch):
    monkeypatch.delenv("ALERTS_LIVE", raising=False)
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception
    for slider in at.sidebar.slider:
        slider.set_value(7)
    at.sidebar.selectbox[0].set_value("Ramkund")
    at.run()
    at.checkbox[0].check().run()
    at.button[0].click().run()
    assert not at.exception
    assert any("[dry run]" in m.value for m in at.markdown)


def test_live_mode_uses_both_channels(monkeypatch):
    sent = []
    monkeypatch.setattr(alerts, "send_email", lambda to, *a: sent.append(to))
    monkeypatch.setattr(alerts, "send_sms", lambda to, *a: sent.append(to))
    r = pd.DataFrame([{"Location": "A", "Email": "a@example.com", "Phone": "+910000000000"}])
    alerts.send_alerts(r, "A", "Red", dry_run=False)
    assert sent == ["a@example.com", "+910000000000"]
