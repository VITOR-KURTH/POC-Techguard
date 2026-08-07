"""
mesh_delivery.py

Simula a entrega de uma mensagem de alerta através da rede mesh LoRa/Meshtastic,
respeitando o hop_limit=3 do preset "LongFast" já definido em meshtastic_mock.py
(parâmetro de rádio real, não um número inventado para esta demo).

Não há rede real envolvida — é uma simulação de latência baseada em ordem de
grandeza plausível para esse preset (SF11/125kHz, pacotes curtos), não uma
medição de hardware. Isso deve ser dito com transparência na apresentação.

Cadeia simulada (Trilha B — software-only):
    nó sensor (origem) -> repetidor 1 -> repetidor 2 -> gateway (MQTT bridge / posto de comando)
"""

import json
import random
from datetime import datetime, timezone

from meshtastic_mock import LONGFAST_RADIO_REFERENCE

# Latência de ar estimada por salto para o preset LongFast (SF11/125kHz) —
# ordem de grandeza plausível para pacotes curtos, não medição real de hardware.
HOP_LATENCY_MS_RANGE = (900, 1800)

REDE_MESH_REFERENCIA = [
    {"node": "sensor-origem", "papel": "Nó sensor (origem do alerta)"},
    {"node": "repetidor-01", "papel": "Repetidor intermediário"},
    {"node": "repetidor-02", "papel": "Repetidor intermediário"},
    {"node": "gateway-mqtt", "papel": "Gateway MQTT / posto de comando (destino final)"},
]


def simulate_mesh_delivery(payload: dict, seed: int = None) -> dict:
    """
    Simula a entrega em múltiplos saltos (hops), respeitando o hop_limit do
    preset LongFast (3, valor real do rádio, definido em meshtastic_mock.py).
    Retorna um relatório com rota, latência por salto, tempo total estimado
    e status de entrega.
    """
    rng = random.Random(seed)
    hop_limit = LONGFAST_RADIO_REFERENCE["hop_limit"]
    rota = REDE_MESH_REFERENCIA[: hop_limit + 1]  # origem + até hop_limit saltos

    saltos = []
    tempo_total_ms = 0
    for i in range(1, len(rota)):
        latencia = rng.randint(*HOP_LATENCY_MS_RANGE)
        tempo_total_ms += latencia
        saltos.append({
            "de": rota[i - 1]["node"],
            "para": rota[i]["node"],
            "latencia_ms": latencia,
        })

    return {
        "device_id": payload["device_id"],
        "horizon_min": payload.get("horizon_min"),
        "risk_level": payload["risk_level"],
        "rota": [n["node"] for n in rota],
        "num_nos_utilizados": len(rota),
        "saltos": saltos,
        "tempo_total_entrega_ms": tempo_total_ms,
        "destino_final": rota[-1]["papel"],
        "status": "entregue",
        "simulado_em": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    exemplo = {"device_id": "node-blu-urnn-nowcast", "horizon_min": 25, "risk_level": "critical"}
    print(json.dumps(simulate_mesh_delivery(exemplo, seed=42), ensure_ascii=False, indent=2))
