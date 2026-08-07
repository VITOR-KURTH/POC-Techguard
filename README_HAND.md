# HAND — Mapeamento de Suscetibilidade a Inundações em Blumenau/SC
**Americas TechGuard | UniSENAI/SC**

**Estudante:** Vitor Kurth Vasconcellos Ferreira

## Objetivo

Calcular o índice **HAND** (Height Above Nearest Drainage — altura vertical acima da drenagem mais próxima) para o território completo do município de Blumenau/SC, usando dados de elevação reais, para identificar áreas topograficamente suscetíveis a inundação.

## Dados de entrada

- Contorno oficial do município de Blumenau/SC: **IBGE** (malha municipal)
- Modelo digital de elevação: **Copernicus DEM GLO-30** (resolução nominal ~30m), obtido via Microsoft Planetary Computer
- Imagem de satélite de referência para visualização: **Esri World Imagery** (via `contextily`)

## Pipeline

```
Contorno IBGE (Blumenau) → recorte do DEM Copernicus (Planetary Computer)
   → preenchimento de depressões (WhiteboxTools)
   → direção de fluxo D8 → acumulação de fluxo → extração de drenagem
   → cálculo do HAND (elevation_above_stream)
   → classificação em 4 faixas de suscetibilidade
   → mapa sobre imagem de satélite real, com bairros de referência geocodificados
```

## Como executar

Requer Python 3.10+ e as bibliotecas: `geopandas`, `rioxarray`, `rasterio`, `contextily`, `whitebox`, `pystac_client`, `planetary_computer`, `geopy`.

```bash
pip install geopandas rioxarray rasterio contextily whitebox pystac_client planetary_computer geopy
jupyter notebook HAND_Blumenau_Completo.ipynb
```

Rode as células em ordem. A primeira execução do `whitebox` baixa automaticamente o binário pré-compilado da ferramenta (necessário estar online nessa etapa).

## Resultado

Classificação de suscetibilidade em 4 faixas, baseada na altura acima da drenagem (HAND):

| Classe | HAND | Suscetibilidade |
|---|---|---|
| 0 | ≤ 5m | Muito alta |
| 1 | 5–15m | Alta |
| 2 | 15–40m | Moderada |
| 3 | > 40m | Baixa |

**34,2% do território de Blumenau está em suscetibilidade alta a muito alta** (classes 0+1), concentrada ao longo da drenagem principal — consistente com a geografia do vale do Itajaí-Açu.

Saída: `output.png` / `outputs_hand_blumenau/mapa_suscetibilidade_bairros.png`.

## Limitações

- Suscetibilidade topográfica, não risco operacional: não incorpora intensidade de chuva, capacidade de drenagem urbana instalada, ou histórico de eventos.
- Bairros marcados no mapa são pontos de referência geocodificados (Nominatim/OpenStreetMap), não polígonos oficiais de limite administrativo.
- Resolução do DEM (~30m) limita a precisão em escala de quadra/rua.

## Integração com o restante do Americas TechGuard

Este mapa fornece a geografia real de risco de Blumenau, complementar à previsão temporal do modelo U-RNN (https://github.com/VITOR-KURTH/U-RNN-Vitor-TechGuard) — que demonstra a metodologia de nowcasting em um dataset de benchmark, sem geolocalização real. O mapa gerado aqui é exibido no dashboard da solução de alerta: https://github.com/VITOR-KURTH/LoRa-Meshtastic-JSON. Próximo passo natural: treinar/calibrar o U-RNN especificamente sobre o DEM real usado neste projeto.
