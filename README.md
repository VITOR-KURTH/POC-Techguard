# Integração LoRa-Meshtastic, JSON e Alertas Ambientais
**Período 8 — Americas TechGuard | UniSENAI/SC**

**Estudante:** Vitor Kurth Vasconcellos Ferreira
**Trilha escolhida:** B — Software-only / Simulação (sem acesso ao hardware disponível em Joinville)

---

## 1. Objetivo

Estruturar, validar, classificar e simular o envio de dados ambientais em JSON, numa arquitetura aplicada de LoRa/Meshtastic (com referência conceitual à LoRaWAN), voltada à geração de alertas móveis no contexto do Americas TechGuard.

Cadeia implementada: **geração de leituras → payload JSON → validação → classificação de risco → mensagem de alerta → simulação de envio via Meshtastic/MQTT**, com evidências reproduzíveis (notebook executado, logs, payloads de exemplo, dashboard).

## 2. Materiais de referência

| Material | Uso nesta solução |
|---|---|
| Zakaria, Jabbar & Sulaiman — *Development of a smart sensing unit for LoRaWAN-based IoT flood monitoring and warning system in catchment areas* (2023) | Fonte dos limiares de risco por nível de água e da lógica geral de sensoriamento/alerta |
| Garzon Andosilla & Rugeles — *A Meshtastic-based LoRa Mesh System for Smart Campus Applications* (arXiv:2605.20379, 2026) | Fonte da arquitetura de rede mesh (papéis CLIENT/ROUTER/GATEWAY/TRACKER) e dos parâmetros de rádio do preset LongFast |
| Documentação Meshtastic — módulos MQTT/JSON e Telemetry | Formato de tópico e granularidade de payload usados em `meshtastic_mock.py` |

**Problema resolvido pelo artigo principal:** sistemas de monitoramento de enchente tradicionais têm defasagem de dados de ~1h e pouco alcance ao público. Os autores propõem um sensor de nível de água (HC-SR04 + Arduino) que transmite via LoRaWAN a um gateway próprio, disparando alertas automáticos (SMS/e-mail/ligação) quando o nível ultrapassa limiares. Testaram o enlace de rádio (RSSI, SNR, PDR, delay) para SF7 e SF12, de 100 a 600m — enlace confiável em toda a faixa, com SF7 mais rápido e SF12 com maior alcance.

**O que o artigo complementar traz:** uma rede mesh Meshtastic real, implantada em campus universitário (UMNG, Colômbia), com 4 nós heterogêneos + 1 rastreador GNSS, pipeline de dados conteinerizado (MQTT → InfluxDB → Grafana) e um enlace de longo alcance testado (2,47km, SNR +2,75dB). **Conexão relevante:** os próprios autores citam, como trabalho futuro, "monitoramento de enchente induzido por chuva" e "alertas automáticos por limiar" — o mesmo problema que o artigo principal resolve.

**LoRa vs. LoRaWAN vs. Meshtastic:** LoRa é a camada de rádio; LoRaWAN é uma arquitetura de rede ampla com gateway/servidor central (usada aqui só como referência conceitual); Meshtastic é o protocolo mesh descentralizado usado como aplicativo-base de comunicação nesta solução. O projeto não trata Meshtastic como sinônimo de LoRaWAN.

**Principais adaptações feitas em relação aos artigos:**
- Limiares de nível de água (`risk_classifier.py`) replicam exatamente os valores do artigo principal (safe/attention/alert/critical = NORMAL/ALERT/CAUTION/DANGEROUS, 50/100/150cm)
- Chuva acumulada foi adicionada como segunda variável de risco (não vem do artigo, é adaptação própria)
- Gateway LoRaWAN físico + TagoIO/ThingSpeak → substituídos por `meshtastic_mock.py` + dashboard HTML próprio
- Papéis de nó e parâmetros de rádio do artigo Meshtastic → documentados como referência, não implementados fisicamente (Trilha B)

## 3. Arquitetura da solução

```
data_simulator.py → payload_builder.py → validator.py → risk_classifier.py
→ alert_generator.py → meshtastic_mock.py → pipeline.py → dashboard/index.html
```

## 4. Payload JSON

Definido em [`schema/payload_schema.json`](schema/payload_schema.json). Campos mínimos: `device_id`, `timestamp`, `latitude`, `longitude`, `sensor_type`, `sensor_value`, `unit`, `risk_level`, `alert_message`, `source`. Exemplos reais em [`data/examples/payloads_gerados.json`](data/examples/payloads_gerados.json).

## 5. Origem dos dados

Trilha B: dados **sintéticos** (`source: "dado_sintetico"`), gerados por `data_simulator.py`. As variáveis (chuva acumulada, nível de água) seguem a mesma semântica das entradas do modelo U-RNN de nowcasting feito em atividade anterior do Americas TechGuard — pensado para que a simulação possa ser trocada pela saída real do modelo no futuro, sem alterar o resto do pipeline.

## 6. Como executar

Requer apenas Python 3.10+ (biblioteca padrão, sem dependências externas).

```bash
python3 src/pipeline.py          # roda o pipeline completo (gera payloads e logs)
python3 src/test_validator.py    # testa o tratamento de erro do validador
python3 src/meshtastic_mock.py   # simula a publicação Meshtastic/MQTT
```

Notebooks (`notebooks/demo.ipynb` — execução comentada; `notebooks/explicacao_arquivos.ipynb` — explicação de cada arquivo): abrir com `jupyter notebook`. O dashboard (`dashboard/index.html`) abre direto no navegador, sem servidor.

## 7. Evidências de funcionamento

- `notebooks/demo.ipynb` — executado, sem erros
- `logs/execucao_pipeline.log` — log de uma execução completa
- `data/examples/payloads_gerados.json` — 24 payloads válidos, cobrindo todos os níveis de risco
- `data/examples/mqtt_publish_simulado.json` — exemplo de publicação Meshtastic/MQTT simulada
- `dashboard/index.html` — réguas de nível por nó, série temporal e log de alertas

## 8. Integração com Meshtastic (Etapa 4)

Trilha B: `meshtastic_mock.py` simula a publicação de um payload no formato MQTT/JSON do Meshtastic (tópico `msh/BR/2/json/LongFast/!<device_id>`), checando se a mensagem cabe em um frame LoRa e documentando os parâmetros do preset LongFast (SF11, 915MHz, TX 22dBm) medidos no artigo complementar.

Se testado em hardware real (TTGO T-Beam, Heltec LoRa 32): flashear firmware Meshtastic → atribuir papel de nó (CLIENT para sensor, ROUTER para repetidor, GATEWAY para ponte com a internet) → habilitar módulo MQTT → publicar os payloads deste pipeline no lugar da chamada mockada.

## 9. Resultados e limitações

Pipeline funcional de ponta a ponta, com tratamento de erro e mensagens compatíveis com o limite de payload LoRa.

**Limitações:** sem hardware real para testar alcance de rádio; limiares de chuva são estimativa própria (os de nível de água vêm do artigo); dados sintéticos, não de sensores físicos; sem validação com usuários finais.

**Melhorias futuras:** calibrar limiares com dados reais; testar em hardware; integrar com fonte de dados real ou com a saída do modelo U-RNN; medir latência ponta a ponta (sensor → Meshtastic → celular).

## 10. Aplicação ao Americas TechGuard (Etapa 6)

O JSON funciona como camada intermediária entre sensores/modelos (U-RNN, HAND) e a rede Meshtastic que levaria o alerta ao celular. Próximos passos possíveis: trocar `data_simulator.py` pela saída real do U-RNN; cruzar `risk_level` com o mapa de suscetibilidade HAND; conectar `meshtastic_mock.py` a um broker real e hardware físico; expandir o dashboard com dados reais de estações pluviométricas.

Cuidados para implantação real: confiabilidade/latência da mesh, tamanho de mensagem, autonomia de bateria, posicionamento de antena, clareza das mensagens para os moradores.

## 11. Entrega Final — integração com U-RNN, HAND e demonstração ao usuário

Esta seção documenta a evolução do pipeline para a Entrega Final do Americas TechGuard, que liga este repositório aos outros dois produzidos ao longo do projeto:

- **U-RNN (nowcasting de inundação urbana):** https://github.com/VITOR-KURTH/U-RNN-Vitor-TechGuard
- **HAND (suscetibilidade a inundação em Blumenau/SC):** repositório separado, ver `README` daquele projeto

### 11.1 Arquitetura integrada

```
U-RNN (inferência já executada, pesos pré-treinados)
   → outputs/urnn_hidrograma.json (profundidade REAL prevista pelo modelo, pico espacial)
   → src/urnn_bridge.py         (converte em leituras futuras, com horizonte T+Xmin)
   → src/risk_classifier.py     (classifica risco: safe/attention/alert/critical)
   → src/pipeline_urnn_demo.py  (mensagem PREDITIVA + orquestra o restante)
   → src/payload_builder.py + src/validator.py
   → src/meshtastic_mock.py     (simula publicação MQTT/Meshtastic)
   → src/mesh_delivery.py       (simula entrega multi-hop, hop_limit=3 do preset LongFast)
   → data/examples/payloads_urnn_demo.json + entrega_mesh_demo.json
   → src/sync_dashboard_data.py (copia para dashboard/)
   → dashboard/index.html       (visão operador: régua, série temporal, previsão, entrega, mapa HAND)
   → dashboard/dispositivo.html (visão usuário final: notificação no celular)
```

O pipeline original (`pipeline.py`, dados sintéticos) continua funcional e é a base sobre a qual a integração com o U-RNN foi construída — os módulos de validação, classificação de risco e payload são os mesmos, apenas a fonte dos dados muda.

### 11.2 Por que "previsão", não "leitura"

O U-RNN faz *nowcasting*: prevê a evolução futura da inundação a partir do estado atual, não mede o presente. Por isso, a partir da Entrega Final, cada ponto do pipeline carrega um `horizon_min` (minutos no futuro) e `forecast_issued_at` (quando a previsão foi emitida) — as mensagens dizem explicitamente "previsão para daqui a X minutos", nunca tratam o valor como uma leitura de sensor em tempo real. Ver `PREV_TEMPLATES` em `pipeline_urnn_demo.py`.

### 11.3 Como executar a integração completa

```bash
python3 src/pipeline_urnn_demo.py
python3 src/sync_dashboard_data.py data/examples/payloads_urnn_demo.json data/examples/entrega_mesh_demo.json
python3 -m http.server 8000
```
Depois abrir:
- `http://localhost:8000/dashboard/` — visão do operador
- `http://localhost:8000/dashboard/dispositivo.html` — visão do usuário final (celular)

O dashboard precisa ser servido via `http://` (não aberto direto como arquivo `file://`), porque ele busca `data.json` e `entrega.json` dinamicamente via `fetch()` — isso é intencional: o dashboard lê o que o pipeline gerou, em vez de ter os dados fixos no HTML.

Pré-requisito: rodar antes a célula de exportação no notebook do U-RNN (gera `outputs/urnn_hidrograma.json`) — ver `CELULA_exportar_urnn.py` no histórico do projeto.

### 11.4 Entrega em rede mesh — quantos nós, quanto tempo, onde chega

`src/mesh_delivery.py` simula a entrega multi-hop respeitando `hop_limit=3`, o valor real do preset de rádio LongFast já documentado em `meshtastic_mock.py` (não um número inventado para a demo). A rota simulada é: nó sensor → 2 repetidores → gateway MQTT/posto de comando. A latência por salto é uma estimativa de ordem de grandeza para SF11/125kHz, **não uma medição de hardware real** — isso é dito explicitamente na apresentação.

### 11.5 Mapa de suscetibilidade (HAND) no dashboard

O painel de mapa em `dashboard/index.html` exibe a imagem gerada pelo notebook HAND (`dashboard/assets/mapa_suscetibilidade.png`), com o contorno oficial (IBGE) de Blumenau, o raster de suscetibilidade classificado por HAND (altura acima da drenagem: ≤5m = muito alta suscetibilidade, >40m = baixa), e bairros de referência geocodificados via Nominatim/OpenStreetMap (não são polígonos oficiais de limite de bairro).

**Resultado quantitativo real:** 34,2% do território de Blumenau está em suscetibilidade alta a muito alta (classes HAND ≤15m), concentrada ao longo da drenagem principal — consistente com a geografia real do vale do Itajaí-Açu.

### 11.6 Limitações desta integração (declaradas com transparência)

- O grid do U-RNN (128×128) é o dataset de benchmark **UrbanFlood24 Lite**, não está geolocalizado em Blumenau — por isso ele demonstra a *metodologia* de nowcasting espaço-temporal, não prevê diretamente qual rua/bairro alaga. Quem faz essa parte com geografia real é o HAND.
- A variável de chuva (`rain_mm`) fica zerada nas leituras derivadas do U-RNN, porque o modelo não expõe isso como saída — só o nível de água é real.
- A latência de entrega da rede mesh é estimada (ordem de grandeza do preset de rádio), não medida em hardware.
- Os bairros no mapa e na mensagem do celular são pontos de referência geocodificados, não polígonos oficiais de limite administrativo.
- Sem hardware LoRa físico (Trilha B), sem integração com Defesa Civil ou estações pluviométricas oficiais.

**Próximos passos:** treinar/calibrar o U-RNN com o DEM real de Blumenau (o mesmo usado no HAND) para ligar previsão temporal e geografia real na mesma saída; medir latência real em hardware; obter malha oficial de bairros.
