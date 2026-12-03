import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


def _fallback_analysis(snapshot: dict) -> dict:
    report_date = snapshot["report_date"]
    return {
        "summary_semplice": (
            f"Aggiornamento del {report_date}: i mercati mostrano una fase da monitorare con disciplina. "
            "Mantieni una riserva di liquidità per il breve termine e diversifica tra obbligazionario ed azionario "
            "in base ai tuoi obiettivi, senza rincorrere le oscillazioni giornaliere."
        ),
        "summary_esperto": (
            f"Snapshot {report_date}: lettura cross-asset su proxy azionari (SPY/QQQ/FEZ), duration obbligazionaria (IEF), "
            "oro (GLD) e volatilità implicita (VIXY). Privilegiare controllo del drawdown, sizing graduale e coerenza con "
            "l'orizzonte temporale rispetto al rumore tattico di breve."
        ),
        "scenarios_by_profile": {
            "prudente": {
                "allocation_weights": {"monetario_liquidita": 40, "titoli_stato_obbligazioni": 40, "etf_azionari": 12, "oro_difensivo": 8},
                "scenarios": {
                    "base": "Stabilità con contenuta volatilità: focus su rendimento a basso rischio e protezione del capitale.",
                    "rialzista": "Rallentamento dell'inflazione e calo dei rendimenti: rivalutazione moderata della componente obbligazionaria.",
                    "ribassista": "Ritorno di volatilità: il cuscinetto monetario e obbligazionario riduce l'impatto sul portafoglio."
                }
            },
            "bilanciato": {
                "allocation_weights": {"monetario_liquidita": 20, "titoli_stato_obbligazioni": 35, "etf_azionari": 35, "oro_difensivo": 10},
                "scenarios": {
                    "base": "Crescita moderata e mercati misti: equilibrio tra flussi cedolari/obbligazionari e crescita azionaria globale.",
                    "rialzista": "Espansione degli utili e condizioni finanziarie distese: la quota azionaria traina la performance.",
                    "ribassista": "Correzione azionaria o shock sui tassi: diversificazione e oro aiutano a smorzare le oscillazioni."
                }
            },
            "dinamico": {
                "allocation_weights": {"monetario_liquidita": 10, "titoli_stato_obbligazioni": 20, "etf_azionari": 60, "oro_difensivo": 10},
                "scenarios": {
                    "base": "Propensione alla crescita di medio-lungo periodo con accettazione di oscillazioni anche marcate.",
                    "rialzista": "Momentum positivo sui mercati azionari: maggiore esposizione alla crescita di lungo termine.",
                    "ribassista": "Drawdown significativo in fase di stress: richiede orizzonte lungo e disciplina per non vendere sui minimi."
                }
            }
        }
    }


def generate_market_intelligence(snapshot: dict) -> dict:
    if not client:
        return _fallback_analysis(snapshot)

    prompt = (
        "Sei un motore di Market Intelligence e Scenario Planning educativo in italiano. "
        "Non fornire consulenza finanziaria personalizzata né segnali di acquisto/vendita. "
        "Analizza questo snapshot giornaliero e restituisci ESCLUSIVAMENTE un JSON valido con chiavi: "
        "'summary_semplice' (stringa chiara per principianti), "
        "'summary_esperto' (stringa tecnica e sintetica per utenti esperti), "
        "'scenarios_by_profile' (oggetto con chiavi 'prudente', 'bilanciato', 'dinamico'; ciascuno con "
        "'allocation_weights' che sommano a 100 e 'scenarios' con 'base', 'rialzista', 'ribassista').\n\n"
        f"SNAPSHOT:\n{json.dumps(snapshot, ensure_ascii=False)}"
    )

    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.3,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": "Rispondi sempre in italiano con JSON valido e rigoroso."},
                {"role": "user", "content": prompt},
            ],
        )
        content = resp.choices[0].message.content or "{}"
        parsed = json.loads(content)
        if "summary_semplice" in parsed and "summary_esperto" in parsed and "scenarios_by_profile" in parsed:
            return parsed
    except Exception as exc:
        print(f"[multi_agent_engine] Uso fallback per errore AI: {exc}")

    return _fallback_analysis(snapshot)