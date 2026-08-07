"""
meshtastic_mock.py

Simula o envio de um payload para a rede Meshtastic via módulo MQTT/JSON
(https://meshtastic.org/docs/configuration/module/mqtt/), sem depender de
hardware físico ou broker MQTT real (Trilha B - Software-only).

O Meshtastic MQTT module publica/consome mensagens em tópicos como:
    msh/<região>/2/json/<canal>/<node_id>

Este mock:
  1. Monta o "envelope" MQTT/JSON como o Meshtastic geraria
  2. Calcula o tamanho em bytes da mensagem de alerta, checando contra o
     limite prático de payload de um pacote LoRa (~200-230 bytes por frame,
     dependendo do datarate/spreading factor), conforme discutido no artigo
     complementar sobre Meshtastic/LoRa mesh
  3. Registra (loga) o "envio" simulado como evidência de funcionamento

Não há conexão de rede real: nenhuma mensagem sai da máquina local.
"""

import json
from datetime import datetime, timezone

MQTT_REGION = "BR"
MQTT_CHANNEL = "LongFast"
LORA_MAX_PAYLOAD_BYTES = 230  

LONGFAST_RADIO_REFERENCE = {
    "frequency_mhz": 915,
    "spreading_factor": 11,
    "bandwidth_khz": 125,
    "coding_rate": "4/5",
    "tx_power_dbm": 22,
    "hop_limit": 3,
    "routing_algorithm": "Managed Flooding (SNR-based backoff, duplicate-ID cache)",
}


def build_mqtt_topic(device_id: str) -> str:
    return f"msh/{MQTT_REGION}/2/json/{MQTT_CHANNEL}/!{device_id}"


def simulate_mqtt_publish(payload: dict) -> dict:
    """
    Monta o envelope MQTT/JSON simulado e avalia se a mensagem de alerta
    caberia em um único frame LoRa. Retorna um dicionário com o resultado da
    simulação (não publica de fato em nenhum broker).
    """
    topic = build_mqtt_topic(payload["device_id"])
    envelope = {
        "topic": topic,
        "type": "text", 
        "sender": payload["device_id"],
        "timestamp": payload["timestamp"],
        "payload": {
            "text": payload["alert_message"],
            "risk_level": payload["risk_level"],
            "sensor_type": payload["sensor_type"],
            "sensor_value": payload["sensor_value"],
            "unit": payload["unit"],
            "latitude": payload["latitude"],
            "longitude": payload["longitude"],
        },
    }

    message_bytes = len(payload["alert_message"].encode("utf-8"))
    fits_in_frame = message_bytes <= LORA_MAX_PAYLOAD_BYTES

    result = {
        "simulated_publish_time": datetime.now(timezone.utc).isoformat(),
        "mqtt_topic": topic,
        "message_bytes": message_bytes,
        "fits_single_lora_frame": fits_in_frame,
        "radio_reference_LongFast_preset": LONGFAST_RADIO_REFERENCE,
        "envelope": envelope,
    }
    return result


if __name__ == "__main__":
    example_payload = {
        "device_id": "node-blu-garcia-03",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "latitude": -26.9096,
        "longitude": -49.0561,
        "sensor_type": "water_level",
        "sensor_value": 145.4,
        "unit": "cm",
        "risk_level": "critical",
        "alert_message": "CRÍTICO node-blu-garcia-03: chuva 50.9mm, nível 145.4cm. Risco iminente de enchente. Busque local seguro.",
    }
    result = simulate_mqtt_publish(example_payload)
    print(json.dumps(result, ensure_ascii=False, indent=2))
