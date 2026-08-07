"""
validator.py

Valida os campos mínimos obrigatórios de um payload JSON, ("Validar os campos mínimos do payload e tratar erros
básicos de formato"). Implementação sem dependências externas (não usa
bibliotecas de JSON Schema) para manter o pipeline enxuto e auditável.
"""

REQUIRED_FIELDS = [
    "device_id", "timestamp", "latitude", "longitude",
    "sensor_type", "sensor_value", "unit", "risk_level",
    "alert_message", "source",
]

VALID_SENSOR_TYPES = {"rain_gauge", "water_level", "humidity", "pressure",
                       "satellite", "water_utility", "simulation"}
VALID_RISK_LEVELS = {"safe", "attention", "alert", "critical"}
VALID_SOURCES = {"hardware_real", "simulacao", "dado_sintetico", "csv",
                  "api_mockada", "entrada_manual", "modelo_urnn_nowcasting"}


class PayloadValidationError(Exception):
    pass


def validate_payload(payload: dict) -> list:
    """
    Retorna uma lista de erros encontrados (vazia se o payload for válido).
    Não lança exceção por padrão, para permitir que o pipeline registre e
    trate o erro sem interromper o processamento de outros payloads.
    """
    errors = []

    for field in REQUIRED_FIELDS:
        if field not in payload or payload[field] in (None, ""):
            errors.append(f"Campo obrigatório ausente ou vazio: '{field}'")

    if "latitude" in payload:
        try:
            lat = float(payload["latitude"])
            if not (-90 <= lat <= 90):
                errors.append(f"latitude fora do intervalo válido: {lat}")
        except (TypeError, ValueError):
            errors.append(f"latitude não é numérica: {payload.get('latitude')!r}")

    if "longitude" in payload:
        try:
            lon = float(payload["longitude"])
            if not (-180 <= lon <= 180):
                errors.append(f"longitude fora do intervalo válido: {lon}")
        except (TypeError, ValueError):
            errors.append(f"longitude não é numérica: {payload.get('longitude')!r}")

    if "sensor_value" in payload:
        try:
            float(payload["sensor_value"])
        except (TypeError, ValueError):
            errors.append(f"sensor_value não é numérico: {payload.get('sensor_value')!r}")

    if payload.get("sensor_type") not in VALID_SENSOR_TYPES:
        errors.append(f"sensor_type inválido: {payload.get('sensor_type')!r}")

    if payload.get("risk_level") not in VALID_RISK_LEVELS:
        errors.append(f"risk_level inválido: {payload.get('risk_level')!r}")

    if payload.get("source") not in VALID_SOURCES:
        errors.append(f"source inválido: {payload.get('source')!r}")

    alert_message = payload.get("alert_message", "")
    if isinstance(alert_message, str) and len(alert_message) > 200:
        errors.append(f"alert_message excede 200 caracteres ({len(alert_message)})")

    return errors


def is_valid(payload: dict) -> bool:
    return len(validate_payload(payload)) == 0
