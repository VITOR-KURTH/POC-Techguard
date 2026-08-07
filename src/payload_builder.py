"""
payload_builder.py

Converte uma leitura bruta (dict gerado pelo data_simulator) em dois payloads
JSON no formato padronizado do schema/payload_schema.json: um para chuva
(rain_gauge) e um para nível de água (water_level). Isso reflete um cenário
real onde diferentes sensores enviam mensagens separadas para a rede
LoRa/Meshtastic, que depois são correlacionadas por device_id/timestamp.
"""

from typing import Optional


def build_rain_payload(reading: dict, risk_level: Optional[str] = None,
                        alert_message: Optional[str] = None) -> dict:
    return {
        "device_id": reading["device_id"],
        "timestamp": reading["timestamp"],
        "latitude": reading["latitude"],
        "longitude": reading["longitude"],
        "altitude_m": reading.get("altitude_m"),
        "sensor_type": "rain_gauge",
        "sensor_value": reading["rain_mm"],
        "unit": "mm",
        "risk_level": risk_level or "safe",
        "alert_message": alert_message or "",
        "source": "dado_sintetico",
        "model_reference": "Inspirado nas variáveis de entrada do modelo U-RNN nowcasting - Americas TechGuard (Blumenau/SC)",
    }


def build_water_level_payload(reading: dict, risk_level: Optional[str] = None,
                               alert_message: Optional[str] = None) -> dict:
    return {
        "device_id": reading["device_id"],
        "timestamp": reading["timestamp"],
        "latitude": reading["latitude"],
        "longitude": reading["longitude"],
        "altitude_m": reading.get("altitude_m"),
        "sensor_type": "water_level",
        "sensor_value": reading["water_cm"],
        "unit": "cm",
        "risk_level": risk_level or "safe",
        "alert_message": alert_message or "",
        "source": "dado_sintetico",
        "model_reference": "Inspirado nas variáveis de entrada do modelo U-RNN nowcasting - Americas TechGuard (Blumenau/SC)",
    }
