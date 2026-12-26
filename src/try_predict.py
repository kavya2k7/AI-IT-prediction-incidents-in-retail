
from predict_service import predict

# Values used for all the other fields (you do not type these)
record = {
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

# The 12 important fields you type: (field name, hint)
ASK = [
    ("initial_priority", "P3 – Medium | P2 – High | P1 – Critical"),
    ("customer_error_rate_proxy_band", "Normal Baseline | Elevated | Severe – Visible Customer Impact"),
    ("resolver_group_maturity_score_1_5", "1 to 5"),
    ("concurrent_open_major_incidents_same_resolver_group", "number, e.g. 0 to 6"),
    ("known_error_article_matched", "Yes | No"),
    ("major_incident_bridge_scheduled", "Yes | No"),
    ("status_comms_template_ready", "Yes | No"),
    ("change_or_release_correlated_48h", "Yes | No"),
    ("peak_trading_window_overlap", "Yes | No"),
    ("third_party_api_dependency", "Yes | No"),
    ("vendor_saas_in_scope", "Yes | No"),
    ("resilience_test_passed_90d_for_system", "Yes | No"),
]

print("Type a value, or press Enter to keep the value in [ ].\n")
for field, hint in ASK:
    print(f"  options: {hint}")
    v = input(f"{field} [{record[field]}]: ").strip()
    if v:
        record[field] = int(v) if isinstance(record[field], int) else v

print("\nResult:", predict(record))


