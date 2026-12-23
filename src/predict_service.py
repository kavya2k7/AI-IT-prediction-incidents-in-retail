import json
import pickle
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
MODELS = BASE / "models"
#part 2


MODEL = pickle.load(open(MODELS / "best_model.pkl", "rb"))
SCALER = pickle.load(open(MODELS / "scaler.pkl", "rb"))
INFO = json.load(open(MODELS / "model_info.json"))
FEATURES = INFO["features"]
SCALE_COLS = INFO["scale_cols"]
THRESHOLD = INFO["threshold"]
#part 3
CAPS = {
    "mtta_minutes_first_response": 68,
    "aged_ticket_backlog_same_group_hours": 55,
    "concurrent_open_major_incidents_same_resolver_group": 6,
    "deployments_last_30d_same_service": 13,
    "resolver_handoffs_first_4h": 5,
}
PRIORITY = {"P3 – Medium": 0, "P2 – High": 1, "P1 – Critical": 2}
ERROR_BAND = {"Normal Baseline": 0, "Elevated": 1, "Severe – Visible Customer Impact": 2}
BLAST = {"Single Site": 0, "Regional": 1, "National": 2, "Global / All Markets": 3}
CAPABILITIES = ["Business Intelligence & Reporting", "Corporate Network & VPN",
                "E-Commerce Checkout & Cart", "Loyalty & Clienteling CRM",
                "Order Management (OMS) / Fulfilment Routing", "PLM / Product Data & Sizing",
                "Store POS & Payments", "Warehouse Management (WMS)"]
CHANNELS = ["Digital Only", "Stores + Digital (Omnichannel)", "Stores Only"]
YES_NO = [
    "peak_trading_window_overlap", "vendor_saas_in_scope", "cloud_provider_status_degraded",
    "change_or_release_correlated_48h", "known_error_article_matched",
    "major_incident_bridge_scheduled", "weekend_or_public_holiday_open",
    "automated_monitoring_alert_triggered", "third_party_api_dependency",
    "database_performance_incident_pattern", "resilience_test_passed_90d_for_system",
    "disaster_recovery_invocation", "parallel_security_event_same_window",
    "status_comms_template_ready", "analytics_etl_job_failure_cascade",
    "mobile_app_crash_rate_spike", "store_connectivity_partner_outage_overlap",
    "config_drift_detected_pre_incident", "executive_escalation_received",
    "runbook_diagnostic_started_within_15m",
]
NUMBERS = [
    "mtta_minutes_first_response", "resolver_group_maturity_score_1_5",
    "concurrent_open_major_incidents_same_resolver_group", "log_error_spike_index_1_5",
    "aged_ticket_backlog_same_group_hours", "deployments_last_30d_same_service",
    "resolver_handoffs_first_4h",
]
HIGH_BACKLOG_CUTOFF = 25

#part4
def _yes_no(v):
    if str(v).strip().lower() in ("yes", "1", "true"):
        return 1
    if str(v).strip().lower() in ("no", "0", "false"):
        return 0
    raise ValueError(f"expected Yes/No, got {v!r}")

def build_features(raw):
    d = pd.DataFrame(index=raw.index)

    # 4a: date parts and numbers (capped)
    date = pd.to_datetime(raw["incident_open_date"])
    d["day_of_week"] = date.dt.day_of_week
    d["is_weekend"] = (d["day_of_week"] >= 5).astype(int)
    for c in NUMBERS:
        d[c] = pd.to_numeric(raw[c])
        if c in CAPS:
            d[c] = d[c].clip(upper=CAPS[c])

    # 4b: Yes/No -> 1/0, and ordered categories -> 0,1,2
    for c in YES_NO:
        d[c] = raw[c].map(_yes_no)
    for col, mapping in [("initial_priority", PRIORITY),
                         ("customer_error_rate_proxy_band", ERROR_BAND),
                         ("blast_radius", BLAST)]:
        d[col] = raw[col].map(mapping)
        if d[col].isnull().any():
            raise ValueError(f"unknown value in {col}; allowed: {list(mapping)}")

            # 4c: one-hot (the first category is the dropped one)
    for col, cats in [("affected_capability", CAPABILITIES), ("customer_channel_impact", CHANNELS)]:
        bad = set(raw[col]) - set(cats)
        if bad:
            raise ValueError(f"unknown value in {col}: {bad}; allowed: {cats}")
        for cat in cats[1:]:
            d[f"{col}_{cat}"] = (raw[col] == cat).astype(int)

                # 4d: risk flags and risk_signal_count
    low_maturity = (d["resolver_group_maturity_score_1_5"] <= 2).astype(int)
    high_backlog = (d["aged_ticket_backlog_same_group_hours"] > HIGH_BACKLOG_CUTOFF).astype(int)
    busy_team = (d["concurrent_open_major_incidents_same_resolver_group"] >= 4).astype(int)
    d["many_deployments_flag"] = (d["deployments_last_30d_same_service"] >= 8).astype(int)
    d["change_and_peak"] = d["change_or_release_correlated_48h"] * d["peak_trading_window_overlap"]
    d["p1_with_change"] = (d["initial_priority"] == 2).astype(int) * d["change_or_release_correlated_48h"]
    d["no_safety_net"] = ((d["known_error_article_matched"] == 0)
                          & (d["status_comms_template_ready"] == 0)).astype(int)
    d["risk_signal_count"] = (low_maturity + high_backlog + busy_team + d["many_deployments_flag"]
                              + d["change_and_peak"] + d["p1_with_change"] + d["no_safety_net"]
                              + d["peak_trading_window_overlap"] + d["change_or_release_correlated_48h"])

    return d[FEATURES]

def predict_many(records):
    X = build_features(pd.DataFrame(records))
    if INFO["needs_scaling"]:
        X = X.copy()
        X[SCALE_COLS] = SCALER.transform(X[SCALE_COLS])
    prob = MODEL.predict_proba(X)[:, 1]
    return [{"breach_probability": round(float(p), 4),
             "prediction": int(p >= THRESHOLD),
             "label": "Breach" if p >= THRESHOLD else "No breach"} for p in prob]


def predict(record):
    return predict_many([record])[0]

if __name__ == "__main__":
    sample = {
        "incident_open_date": "2023-01-27", "affected_capability": "E-Commerce Checkout & Cart",
        "initial_priority": "P2 – High", "customer_channel_impact": "Digital Only",
        "blast_radius": "National", "customer_error_rate_proxy_band": "Elevated",
        "peak_trading_window_overlap": "Yes", "vendor_saas_in_scope": "Yes",
        "cloud_provider_status_degraded": "No", "change_or_release_correlated_48h": "No",
        "known_error_article_matched": "No", "major_incident_bridge_scheduled": "No",
        "weekend_or_public_holiday_open": "No", "automated_monitoring_alert_triggered": "Yes",
        "third_party_api_dependency": "Yes", "database_performance_incident_pattern": "No",
        "resilience_test_passed_90d_for_system": "Yes", "disaster_recovery_invocation": "No",
        "parallel_security_event_same_window": "No", "status_comms_template_ready": "Yes",
        "analytics_etl_job_failure_cascade": "No", "mobile_app_crash_rate_spike": "No",
        "store_connectivity_partner_outage_overlap": "No", "config_drift_detected_pre_incident": "No",
        "executive_escalation_received": "No", "runbook_diagnostic_started_within_15m": "Yes",
        "mtta_minutes_first_response": 31, "resolver_group_maturity_score_1_5": 1,
        "concurrent_open_major_incidents_same_resolver_group": 4, "log_error_spike_index_1_5": 3,
        "aged_ticket_backlog_same_group_hours": 5, "deployments_last_30d_same_service": 3,
        "resolver_handoffs_first_4h": 1,
    }
    print(predict(sample))