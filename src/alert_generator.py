"""
alert_generator.py

Gera a mensagem de texto curta que seria encaminhada a um celular via app
Meshtastic. O Meshtastic transmite mensagens de texto curtas sobre a rede LoRa
mesh (limite prático bem abaixo de 200 caracteres para não comprometer alcance
e taxa de entrega); por isso o texto é deliberadamente compacto.
"""

TEMPLATES = {
    "safe": "OK {device_id}: condições normais. Chuva {rain}mm, nível {water}cm.",
    "attention": "ATENÇÃO {device_id}: chuva {rain}mm, nível {water}cm subindo. Monitorar.",
    "alert": "ALERTA {device_id}: chuva {rain}mm, nível {water}cm. Risco de alagamento. Evite áreas baixas.",
    "critical": "CRÍTICO {device_id}: chuva {rain}mm, nível {water}cm. Risco iminente de enchente. Busque local seguro.",
}


def generate_alert_message(device_id: str, risk_level: str, rain_mm: float, water_cm: float) -> str:
    template = TEMPLATES.get(risk_level, TEMPLATES["safe"])
    message = template.format(device_id=device_id, rain=rain_mm, water=water_cm)
    if len(message) > 200:
        message = message[:197] + "..."
    return message
