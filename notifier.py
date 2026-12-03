import os
import requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "").strip()


def _headers() -> dict:
    return {
        "apikey": SUPABASE_SERVICE_KEY,
        "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates,return=representation",
    }


def save_daily_intelligence(snapshot: dict, analysis: dict) -> None:
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        raise RuntimeError("Mancano SUPABASE_URL o SUPABASE_SERVICE_KEY nel file .env")

    report_date = snapshot["report_date"]

    snapshot_row = {
        "report_date": report_date,
        "market_metrics": snapshot["market_metrics"],
        "economic_calendar": snapshot["economic_calendar"],
        "filtered_news": snapshot["filtered_news"],
        "summary_semplice": analysis["summary_semplice"],
        "summary_esperto": analysis["summary_esperto"],
    }

    r_snap = requests.post(
        f"{SUPABASE_URL}/rest/v1/daily_market_snapshots?on_conflict=report_date",
        headers=_headers(),
        json=snapshot_row,
        timeout=20,
    )
    r_snap.raise_for_status()

    scenarios_rows = []
    for profile_name, payload in analysis["scenarios_by_profile"].items():
        scenarios_rows.append({
            "report_date": report_date,
            "risk_profile": profile_name,
            "scenarios_payload": payload.get("scenarios", {}),
            "allocation_weights": payload.get("allocation_weights", {}),
        })

    r_scen = requests.post(
        f"{SUPABASE_URL}/rest/v1/daily_scenarios?on_conflict=report_date,risk_profile",
        headers=_headers(),
        json=scenarios_rows,
        timeout=20,
    )
    r_scen.raise_for_status()
    print(f"[notifier] Salvati snapshot e scenari per il {report_date} su Supabase.")