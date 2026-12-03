import argparse
import time
import schedule
from collector import collect_market_snapshot
from multi_agent_engine import generate_market_intelligence
from notifier import save_daily_intelligence


def run_job() -> None:
    print("[FinCopilot] Avvio raccolta dati e generazione scenari...")
    snapshot = collect_market_snapshot()
    analysis = generate_market_intelligence(snapshot)
    save_daily_intelligence(snapshot, analysis)
    print("[FinCopilot] Ciclo completato con successo.")


def main() -> None:
    parser = argparse.ArgumentParser(description="FinCopilot AI Daily Runner")
    parser.add_argument("--once", action="store_true", help="Esegue una sola volta e termina")
    args = parser.parse_args()

    run_job()
    if args.once:
        return

    schedule.every().day.at("07:00").do(run_job)
    print("[FinCopilot] Scheduler attivo: prossima esecuzione ogni giorno alle 07:00.")
    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()