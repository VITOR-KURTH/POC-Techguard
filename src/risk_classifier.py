"""
risk_classifier.py

Regra de classificação de risco combinando chuva acumulada (mm) e nível de
água (cm).

Os limiares de NÍVEL DE ÁGUA usados abaixo vêm diretamente do artigo
principal de referência (Zakaria, Jabbar & Sulaiman, 2023 — "Development of
a smart sensing unit for LoRaWAN-based IoT flood monitoring and warning
system in catchment areas"), que define quatro zonas via sensor ultrassônico
HC-SR04: NORMAL (<50cm), ALERT (50-100cm), CAUTION (100-150cm) e DANGEROUS
(>150cm). Mapeamento direto para o vocabulário de risk_level exigido pela
atividade (safe/attention/alert/critical):

    NORMAL     -> safe
    ALERT      -> attention
    CAUTION    -> alert
    DANGEROUS  -> critical

O artigo original classifica o risco usando APENAS o nível de água (variável
única, medida por um único sensor ultrassônico). Nesta atividade, adaptamos
essa regra combinando o nível de água com a chuva acumulada (mm) — uma
segunda variável, sugerida no próprio enunciado ("por nível de água, chuva
acumulada, taxa de variação ou combinação de variáveis"). Os limiares de
chuva são uma adição própria desta implementação (não vêm do artigo, que não
mede pluviometria), calibrados de forma proporcional e ilustrativa.
"""

# Limiares de NÍVEL DE ÁGUA (cm) — extraídos diretamente do artigo principal
WATER_THRESHOLDS = [
    ("critical", 150),   # DANGEROUS no artigo original
    ("alert", 100),       # CAUTION no artigo original
    ("attention", 50),    # ALERT no artigo original
]

# Limiares de CHUVA (mm) — adaptação própria desta atividade, não vem do artigo
RAIN_THRESHOLDS = [
    ("critical", 60),
    ("alert", 35),
    ("attention", 15),
]


def _classify_by_threshold(value: float, thresholds: list) -> str:
    for level, minimum in thresholds:
        if value >= minimum:
            return level
    return "safe"


def classify_risk(rain_mm: float, water_cm: float) -> str:
    """
    Classifica o risco combinando as duas variáveis: o nível mais severo
    entre chuva e nível de água prevalece (abordagem conservadora, adequada
    a alertas de segurança). O critério de nível de água replica fielmente
    os limiares do artigo principal (Zakaria et al., 2023).
    """
    order = ["safe", "attention", "alert", "critical"]
    water_risk = _classify_by_threshold(water_cm, WATER_THRESHOLDS)
    rain_risk = _classify_by_threshold(rain_mm, RAIN_THRESHOLDS)
    return water_risk if order.index(water_risk) >= order.index(rain_risk) else rain_risk


if __name__ == "__main__":
    examples = [(5, 30), (20, 65), (38, 95), (70, 150), (10, 160)]
    for rain, water in examples:
        print(f"chuva={rain}mm, nível={water}cm -> {classify_risk(rain, water)}")

