"""
test_validator.py

Testes simples (sem pytest, para manter o projeto sem dependências externas)
que demonstram o tratamento de erros básicos de formato:
"Validar os campos mínimos do payload e tratar erros básicos de formato."

Uso:
    python src/test_validator.py
"""

from validator import validate_payload, is_valid

VALID_PAYLOAD = {
    "device_id": "node-blu-garcia-03",
    "timestamp": "2026-07-11T15:39:14+00:00",
    "latitude": -26.9096,
    "longitude": -49.0561,
    "sensor_type": "water_level",
    "sensor_value": 93.8,
    "unit": "cm",
    "risk_level": "alert",
    "alert_message": "ALERTA node-blu-garcia-03: risco de alagamento.",
    "source": "dado_sintetico",
}


def test_valid_payload_passes():
    errors = validate_payload(VALID_PAYLOAD)
    assert errors == [], f"Payload válido não deveria gerar erros: {errors}"
    assert is_valid(VALID_PAYLOAD) is True
    print("[OK] Payload válido aceito sem erros.")


def test_missing_required_field():
    bad = dict(VALID_PAYLOAD)
    del bad["device_id"]
    errors = validate_payload(bad)
    assert any("device_id" in e for e in errors)
    print(f"[OK] Campo ausente detectado corretamente: {errors}")


def test_invalid_latitude():
    bad = dict(VALID_PAYLOAD)
    bad["latitude"] = 999
    errors = validate_payload(bad)
    assert any("latitude" in e for e in errors)
    print(f"[OK] Latitude fora do intervalo detectada: {errors}")


def test_invalid_risk_level():
    bad = dict(VALID_PAYLOAD)
    bad["risk_level"] = "catastrofico"  
    errors = validate_payload(bad)
    assert any("risk_level" in e for e in errors)
    print(f"[OK] risk_level inválido detectado: {errors}")


def test_non_numeric_sensor_value():
    bad = dict(VALID_PAYLOAD)
    bad["sensor_value"] = "noventa e três"
    errors = validate_payload(bad)
    assert any("sensor_value" in e for e in errors)
    print(f"[OK] sensor_value não numérico detectado: {errors}")


if __name__ == "__main__":
    test_valid_payload_passes()
    test_missing_required_field()
    test_invalid_latitude()
    test_invalid_risk_level()
    test_non_numeric_sensor_value()
    print("\nTodos os testes de validação passaram.")
