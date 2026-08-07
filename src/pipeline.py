"""
pipeline.py

Orquestra o fluxo completo:
  1. Gerar/receber leituras (data_simulator)
  2. Construir payloads JSON (payload_builder)
  3. Classificar risco (risk_classifier)
  4. Gerar mensagem de alerta (alert_generator)
  5. Validar payload final (validator)
  6. Registrar logs e outputs (evidências de funcionamento)

Uso:
    python src/pipeline.py
Gera:
    data/examples/payloads_gerados.json
    logs/execucao_pipeline.log
"""

import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))

from data_simulator import generate_readings
from payload_builder import build_rain_payload, build_water_level_payload
from risk_classifier import classify_risk
from alert_generator import generate_alert_message
from validator import validate_payload

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_JSON = os.path.join(BASE_DIR, "data", "examples", "payloads_gerados.json")
LOG_FILE = os.path.join(BASE_DIR, "logs", "execucao_pipeline.log")


def log(msg: str, log_lines: list):
    line = f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
    print(line)
    log_lines.append(line)


def run_pipeline(n_readings: int = 12) -> list:
    log_lines = []
    all_payloads = []

    log(f"Iniciando pipeline. Gerando {n_readings} leituras sintéticas...", log_lines)
    readings = generate_readings(n_readings=n_readings)

    for reading in readings:
        risk = classify_risk(reading["rain_mm"], reading["water_cm"])
        alert_msg = generate_alert_message(
            reading["device_id"], risk, reading["rain_mm"], reading["water_cm"]
        )

        rain_payload = build_rain_payload(reading, risk_level=risk, alert_message=alert_msg)
        water_payload = build_water_level_payload(reading, risk_level=risk, alert_message=alert_msg)

        for payload in (rain_payload, water_payload):
            errors = validate_payload(payload)
            if errors:
                log(f"REJEITADO ({payload['device_id']}, {payload['sensor_type']}): {errors}", log_lines)
                continue
            all_payloads.append(payload)
            log(
                f"OK {payload['device_id']} | {payload['sensor_type']}={payload['sensor_value']}{payload['unit']} "
                f"| risco={payload['risk_level']} | alerta=\"{payload['alert_message']}\"",
                log_lines,
            )

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(all_payloads, f, ensure_ascii=False, indent=2)
    log(f"Payloads salvos em {OUTPUT_JSON} ({len(all_payloads)} payloads válidos)", log_lines)

    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))
    log(f"Log salvo em {LOG_FILE}", log_lines)

    risk_counts = {}
    for p in all_payloads:
        risk_counts[p["risk_level"]] = risk_counts.get(p["risk_level"], 0) + 1
    log(f"Resumo por nível de risco: {risk_counts}", log_lines)

    return all_payloads


if __name__ == "__main__":
    run_pipeline()
