from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from src.predict_service import predict

app = FastAPI(
    title="Incident SLA Breach Prediction API",
    description="Predicts whether a high-impact IT incident in fashion retail will miss its resolution SLA.",
    version="1.0",
)

YesNo = Literal["Yes", "No"]
Capability = Literal[
    "Business Intelligence & Reporting", "Corporate Network & VPN",
    "E-Commerce Checkout & Cart", "Loyalty & Clienteling CRM",
    "Order Management (OMS) / Fulfilment Routing", "PLM / Product Data & Sizing",
    "Store POS & Payments", "Warehouse Management (WMS)",
]
Priority = Literal["P3 – Medium", "P2 – High", "P1 – Critical"]
Channel = Literal["Digital Only", "Stores + Digital (Omnichannel)", "Stores Only"]
Blast = Literal["Single Site", "Regional", "National", "Global / All Markets"]
ErrorBand = Literal["Normal Baseline", "Elevated", "Severe – Visible Customer Impact"]


class Incident(BaseModel):
    """The 33 input fields of one incident."""
    model_config = ConfigDict(json_schema_extra={"example": {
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
    }})

    incident_open_date: date
    affected_capability: Capability
    initial_priority: Priority
    customer_channel_impact: Channel
    blast_radius: Blast
    customer_error_rate_proxy_band: ErrorBand

    peak_trading_window_overlap: YesNo
    vendor_saas_in_scope: YesNo
    cloud_provider_status_degraded: YesNo
    change_or_release_correlated_48h: YesNo
    known_error_article_matched: YesNo
    major_incident_bridge_scheduled: YesNo
    weekend_or_public_holiday_open: YesNo
    automated_monitoring_alert_triggered: YesNo
    third_party_api_dependency: YesNo
    database_performance_incident_pattern: YesNo
    resilience_test_passed_90d_for_system: YesNo
    disaster_recovery_invocation: YesNo
    parallel_security_event_same_window: YesNo
    status_comms_template_ready: YesNo
    analytics_etl_job_failure_cascade: YesNo
    mobile_app_crash_rate_spike: YesNo
    store_connectivity_partner_outage_overlap: YesNo
    config_drift_detected_pre_incident: YesNo
    executive_escalation_received: YesNo
    runbook_diagnostic_started_within_15m: YesNo

    mtta_minutes_first_response: float = Field(ge=0, le=1000)
    resolver_group_maturity_score_1_5: int = Field(ge=1, le=5)
    concurrent_open_major_incidents_same_resolver_group: int = Field(ge=0, le=50)
    log_error_spike_index_1_5: int = Field(ge=1, le=5)
    aged_ticket_backlog_same_group_hours: float = Field(ge=0, le=1000)
    deployments_last_30d_same_service: int = Field(ge=0, le=100)
    resolver_handoffs_first_4h: int = Field(ge=0, le=50)


class Prediction(BaseModel):
    breach_probability: float
    prediction: int
    label: str


@app.get("/")
def home():
    return {"message": "Incident SLA Breach Prediction API. Open /docs to try it."}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=Prediction)
def predict_endpoint(incident: Incident):
    try:
        return predict(incident.model_dump(mode="json"))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))