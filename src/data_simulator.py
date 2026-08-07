"""
data_simulator.py

Gera leituras sintéticas de sensores ambientais (chuva acumulada e nível de água)
para múltiplos nós/dispositivos, simulando o que seria produzido por uma rede de
sensores IoT em uma bacia hidrográfica urbana (conforme o artigo principal:
"Development of a smart sensing unit for LoRaWAN-based IoT flood monitoring and
warning system in catchment areas", 2023).

Origem do dado: dado_sintetico.
"""

import random
from datetime import datetime, timedelta, timezone

# Nós simulados: pontos de monitoramento fictícios em Blumenau/SC
SIMULATED_NODES = [
    {"device_id": "node-blu-itoupava-01", "latitude": -26.8828, "longitude": -49.0658, "altitude_m": 25},
    {"device_id": "node-blu-velha-02", "latitude": -26.9294, "longitude": -49.0947, "altitude_m": 18},
    {"device_id": "node-blu-garcia-03", "latitude": -26.9096, "longitude": -49.0561, "altitude_m": 40},
]


def _simulate_event_scenario(intensity: str) -> dict:
    """
    Gera valores de chuva acumulada (mm) e nível de água (cm) coerentes com um
    cenário de intensidade escolhido, simulando a evolução de um evento chuvoso.

    intensity: "normal", "moderado", "severo"
    """
    if intensity == "normal":
        rain_mm = round(random.uniform(0, 15), 1)
        water_cm = round(random.uniform(20, 60), 1)
    elif intensity == "moderado":
        rain_mm = round(random.uniform(15, 40), 1)
        water_cm = round(random.uniform(60, 110), 1)
    elif intensity == "severo":
        rain_mm = round(random.uniform(40, 90), 1)
        water_cm = round(random.uniform(110, 180), 1)
    else:
        raise ValueError(f"Intensidade desconhecida: {intensity}")
    return {"rain_mm": rain_mm, "water_cm": water_cm}


def generate_readings(n_readings: int = 12, scenario_sequence=None, seed: int = 42) -> list:
    """
    Gera uma lista de leituras brutas (antes de virarem payload JSON), alternando
    entre os nós simulados e uma sequência de cenários de intensidade de chuva.

    scenario_sequence: lista de intensidades ("normal"/"moderado"/"severo") que
    será percorrida ciclicamente. Se None, usa uma progressão que evolui de
    normal -> moderado -> severo, para demonstrar todos os níveis de risco.
    """
    random.seed(seed)
    if scenario_sequence is None:
        scenario_sequence = ["normal", "normal", "moderado", "moderado", "severo", "severo"]

    readings = []
    base_time = datetime.now(timezone.utc) - timedelta(minutes=10 * n_readings)

    for i in range(n_readings):
        node = SIMULATED_NODES[i % len(SIMULATED_NODES)]
        intensity = scenario_sequence[i % len(scenario_sequence)]
        values = _simulate_event_scenario(intensity)
        timestamp = (base_time + timedelta(minutes=10 * i)).isoformat()

        readings.append({
            "device_id": node["device_id"],
            "latitude": node["latitude"],
            "longitude": node["longitude"],
            "altitude_m": node["altitude_m"],
            "timestamp": timestamp,
            "rain_mm": values["rain_mm"],
            "water_cm": values["water_cm"],
            "scenario": intensity,
        })

    return readings


if __name__ == "__main__":
    for r in generate_readings(6):
        print(r)
