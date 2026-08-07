"""
pipeline_urnn_demo.py

Versão da demo final: mesma cadeia do pipeline.py original, mas a fonte
das leituras é a saída real do modelo U-RNN (via urnn_bridge), não mais o
data_simulator sintético.

    urnn_bridge (saída real do U-RNN)
        -> payload_builder -> risk_classifier -> alert_generator -> validator
        -> meshtastic_mock -> dashboard/index.html

Copie este arquivo e urnn_bridge.py para dentro de
lora-meshtastic-alertas/src/ antes de rodar.

Uso:
    python3 src/pipeline_urnn_demo.py
"""

import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))

from urnn_bridge import generate_readings_from_urnn
from payload_builder import build_rain_payload, build_water_level_payload
from risk_classifier import classify_risk
from validator import validate_payload
from meshtastic_mock import simulate_mqtt_publish
from mesh_delivery import simulate_mesh_delivery

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_JSON = os.path.join(BASE_DIR, "data", "examples", "payloads_urnn_demo.json")
DELIVERY_JSON = os.path.join(BASE_DIR, "data", "examples", "entrega_mesh_demo.json")
LOG_FILE = os.path.join(BASE_DIR, "logs", "execucao_pipeline_urnn.log")

# Mensagens PREDITIVAS — diferente do alert_generator.py original (que descreve
# uma leitura "agora"), aqui cada ponto é uma previsão para T+horizon_min no
# futuro. É isso que dá sentido ao nowcasting: avisar antes do nível ser
# atingido, não descrever o que já está acontecendo.
PREV_TEMPLATES = {
    "safe": "Previsão (daqui a {horizon}min): condições normais. Nível estimado {water}cm.",
    "attention": "Previsão (daqui a {horizon}min): nível subindo, estimado {water}cm. Monitorar.",
    "alert": "Previsão (daqui a {horizon}min): risco de alagamento. Nível pode atingir {water}cm. Evite áreas baixas.",
    "critical": "Previsão (daqui a {horizon}min): risco iminente de enchente. Nível pode atingir {water}cm. Busque local seguro.",
}


def generate_predictive_alert_message(risk_level: str, horizon_min: int, water_cm: float) -> str:
    template = PREV_TEMPLATES.get(risk_level, PREV_TEMPLATES["safe"])
    return template.format(horizon=horizon_min, water=water_cm)


def log(msg: str, log_lines: list):
    line = f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
    print(line)
    log_lines.append(line)


def run_pipeline_urnn(n_readings: int = 8):
    log_lines = []
    all_payloads = []
    all_deliveries = []

    log("Iniciando pipeline com leituras REAIS do U-RNN (não sintéticas)...", log_lines)
    readings = generate_readings_from_urnn(n_readings=n_readings)

    for reading in readings:
        risk = classify_risk(reading["rain_mm"], reading["water_cm"])
        alert_msg = generate_predictive_alert_message(
            risk, reading["horizon_min"], reading["water_cm"]
        )

        rain_payload = build_rain_payload(reading, risk_level=risk, alert_message=alert_msg)
        water_payload = build_water_level_payload(reading, risk_level=risk, alert_message=alert_msg)

        # Marca a origem real, diferente do "dado_sintetico" do pipeline original,
        # e propaga o horizonte de previsão (não fazem parte do payload_builder original)
        for payload in (rain_payload, water_payload):
            payload["source"] = "modelo_urnn_nowcasting"
            payload["horizon_min"] = reading["horizon_min"]
            payload["forecast_issued_at"] = reading["forecast_issued_at"]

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
            if payload["sensor_type"] == "water_level":
                simulate_mqtt_publish(payload)  # simula publicação Meshtastic/MQTT ao vivo
                entrega = simulate_mesh_delivery(payload)
                all_deliveries.append(entrega)
                log(
                    f"ENTREGA {payload['device_id']} | {entrega['num_nos_utilizados']} nós | "
                    f"{entrega['tempo_total_entrega_ms']}ms | destino: {entrega['destino_final']} | "
                    f"status: {entrega['status']}",
                    log_lines,
                )

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(all_payloads, f, ensure_ascii=False, indent=2)
    log(f"Payloads salvos em {OUTPUT_JSON}", log_lines)

    with open(DELIVERY_JSON, "w", encoding="utf-8") as f:
        json.dump(all_deliveries, f, ensure_ascii=False, indent=2)
    log(f"Relatório de entrega salvo em {DELIVERY_JSON}", log_lines)

    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))

    return all_payloads


if __name__ == "__main__":
    run_pipeline_urnn()
