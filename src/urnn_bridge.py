"""
urnn_bridge.py

Substitui o data_simulator.generate_readings() por uma PREVISÃO derivada da
saída REAL do modelo U-RNN (profundidade média de inundação prevista),
exportada previamente em outputs/urnn_hidrograma.json (ver
CELULA_exportar_urnn.py).

Importante: isto NÃO é um log de leituras passadas — é uma previsão única,
emitida agora, com pontos no FUTURO (T+0min, T+5min, ..., T+35min). É assim
que o nowcasting deve ser comunicado: o valor de utilidade dele é o aviso
ANTES do evento acontecer, não um registro do que já aconteceu.

Nada aqui é sintético: os valores de nível de água vêm de uma inferência
real do U-RNN já executada. A variável de chuva permanece zerada nesta
integração porque o U-RNN não expõe a série de chuva como saída — é uma
limitação declarada, não um dado inventado.

Uso: mesma assinatura de generate_readings(), para ser um substituto
direto dentro de pipeline.py.
"""

import json
import os
from datetime import datetime, timedelta, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URNN_JSON = os.path.join(BASE_DIR, "outputs", "urnn_hidrograma.json")

# Nó de referência: ponto de monitoramento coincidente com a área modelada
# pelo U-RNN em Blumenau/SC.
URNN_NODE = {"device_id": "node-blu-urnn-nowcast", "latitude": -26.9096, "longitude": -49.0561, "altitude_m": 22}


def generate_readings_from_urnn(n_readings: int = None, step_min: int = 5) -> list:
    """
    Lê outputs/urnn_hidrograma.json (saída real do U-RNN) e converte cada
    passo de tempo num ponto de PREVISÃO no formato esperado pelo restante
    do pipeline (mesmas chaves de data_simulator.generate_readings, mais
    'horizon_min' e 'forecast_issued_at').

    Todos os pontos compartilham o mesmo forecast_issued_at (agora). O campo
    'timestamp' de cada ponto é agora + horizon_min — ou seja, é QUANDO o
    modelo prevê que aquele nível será atingido, não quando foi medido.

    n_readings: quantos passos amostrar (None = todos). Use um subconjunto
    (ex.: 6-8) para caber no tempo de demo.
    step_min: de quantos em quantos passos amostrar a série (para não repetir
    valores muito parecidos na demo).
    """
    if not os.path.exists(URNN_JSON):
        raise FileNotFoundError(
            f"{URNN_JSON} não encontrado. Rode a célula de exportação no "
            "notebook do U-RNN antes de usar esta integração."
        )

    with open(URNN_JSON, "r", encoding="utf-8") as f:
        hidrograma = json.load(f)

    amostras = hidrograma[::step_min]
    if n_readings is not None:
        amostras = amostras[:n_readings]

    forecast_issued_at = datetime.now(timezone.utc)
    readings = []
    for ponto in amostras:
        water_cm = round(ponto["depth_m"] * 100, 1)
        horizon_min = ponto["t_min"]
        future_timestamp = (forecast_issued_at + timedelta(minutes=horizon_min)).isoformat()
        readings.append({
            "device_id": URNN_NODE["device_id"],
            "latitude": URNN_NODE["latitude"],
            "longitude": URNN_NODE["longitude"],
            "altitude_m": URNN_NODE["altitude_m"],
            "timestamp": future_timestamp,
            "forecast_issued_at": forecast_issued_at.isoformat(),
            "horizon_min": horizon_min,
            "rain_mm": 0.0,  # não exposto pela saída do U-RNN nesta integração
            "water_cm": water_cm,
            "scenario": f"urnn_t{horizon_min}min",
        })
    return readings


if __name__ == "__main__":
    for r in generate_readings_from_urnn(n_readings=8):
        print(r)
