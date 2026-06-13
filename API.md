# Malaria Risk Monitor — API

API de monitorização de risco de malária para Luanda, Angola.
Recolhe dados climáticos (NASA POWER, Open-Meteo) e permite relatórios manuais para calcular o nível de risco de cada zona.

---

## Índice

- [Base URL](#base-url)
- [Modelos de Dados](#modelos-de-dados)
- [Zonas](#zonas)
  - [Listar zonas](#listar-zonas)
  - [Criar zona](#criar-zona)
  - [Obter zona](#obter-zona)
  - [Actualizar zona](#actualizar-zona)
  - [Eliminar zona](#eliminar-zona)
- [Recolha de Dados](#recolha-de-dados)
  - [NASA POWER](#nasa-power)
  - [Open-Meteo](#open-meteo)
  - [Relatório manual](#relatório-manual)
- [Risco](#risco)
  - [Risco detalhado de uma zona](#risco-detalhado-de-uma-zona)
  - [Mapa de risco geral](#mapa-de-risco-geral)
- [Sistema de Risco](#sistema-de-risco)
- [Códigos de Erro](#códigos-de-erro)
- [Como correr o projecto](#como-correr-o-projecto)
- [Exemplos com cURL](#exemplos-com-curl)

---

## Base URL

```
http://127.0.0.1:5555
```

---

## Modelos de Dados

### Zone (Zona)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | int | Identificador único |
| `nome` | string | Nome da zona |
| `latitude` | float | Latitude (-90 a 90) |
| `longitude` | float | Longitude (-180 a 180) |
| `elevacao` | float ou null | Altitude em metros |
| `densidade_populacional` | int ou null | Habitantes por km² |
| `tipo_zona` | string ou null | `urbana`, `periurbana` ou `rural` |
| `data_criacao` | string (ISO 8601) | Data de criação |

### EnvironmentReport (Relatório Ambiental)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | int | Identificador único |
| `zone_id` | int | ID da zona associada |
| `temperatura_media` | float ou null | Temperatura média (ºC) |
| `temperatura_min` | float ou null | Temperatura mínima (ºC) |
| `temperatura_max` | float ou null | Temperatura máxima (ºC) |
| `precipitacao` | float ou null | Precipitação total (mm) |
| `humidade` | float ou null | Humidade relativa média (%) |
| `ndvi` | float ou null | NDVI (0 a 1) |
| `proximidade_agua` | float ou null | Proximidade de água (km) |
| `elevacao` | float ou null | Altitude (m) |
| `agua_parada` | bool ou null | Presença de água parada |
| `saneamento` | int ou null | Nível de saneamento (1–5) |
| `lixo_acumulado` | bool ou null | Lixo acumulado |
| `score_risco` | float ou null | Score de risco (0–100) |
| `nivel_risco` | string ou null | `baixo`, `medio`, `alto`, `critico` |
| `data_coleta` | string (ISO 8601) | Data da coleta |
| `fonte` | string ou null | `nasa`, `openmeteo`, `manual`, `seed` |

### MalariaAlert (Alerta de Malária)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | int | Identificador único |
| `zone_id` | int | ID da zona associada |
| `score_risco` | float | Score de risco |
| `nivel_risco` | string | `alto` ou `critico` |
| `mensagem` | string | Descrição do alerta |
| `fatores_risco` | string (JSON) | Factores que contribuíram |
| `data_alerta` | string (ISO 8601) | Data do alerta |

---

## Zonas

### Listar zonas

```
GET /zones
```

Devolve todas as zonas cadastradas.

**Resposta 200**

```json
[
  {
    "id": 1,
    "nome": "Talatona",
    "latitude": -8.915,
    "longitude": 13.2,
    "elevacao": 85.0,
    "densidade_populacional": 2500,
    "tipo_zona": "urbana",
    "data_criacao": "2026-06-13T05:50:25.074167"
  },
  {
    "id": 2,
    "nome": "Viana",
    "latitude": -9.0,
    "longitude": 13.3,
    "elevacao": 50.0,
    "densidade_populacional": 1800,
    "tipo_zona": "periurbana",
    "data_criacao": "2026-06-13T05:50:25.074175"
  }
]
```

---

### Criar zona

```
POST /zones
Content-Type: application/json
```

**Body**

```json
{
  "nome": "Kilamba",
  "latitude": -8.95,
  "longitude": 13.25,
  "elevacao": 70,
  "densidade_populacional": 3000,
  "tipo_zona": "urbana"
}
```

Todos os campos são opcionais excepto `nome`, `latitude` e `longitude`.

**Resposta 201**

```json
{
  "message": "Zona criada",
  "id": 6
}
```

---

### Obter zona

```
GET /zones/<id>
```

**Resposta 200**

```json
{
  "id": 1,
  "nome": "Talatona",
  "latitude": -8.915,
  "longitude": 13.2,
  "elevacao": 85.0,
  "densidade_populacional": 2500,
  "tipo_zona": "urbana",
  "data_criacao": "2026-06-13T05:50:25.074167"
}
```

**Resposta 404** — zona não encontrada.

---

### Actualizar zona

```
PUT /zones/<id>
Content-Type: application/json
```

**Body** (apenas os campos a alterar)

```json
{
  "nome": "Nova Talatona",
  "densidade_populacional": 3000
}
```

**Resposta 200**

```json
{
  "message": "Zona atualizada"
}
```

---

### Eliminar zona

```
DELETE /zones/<id>
```

**Resposta 200**

```json
{
  "message": "Zona removida"
}
```

---

## Recolha de Dados

### NASA POWER

```
POST /zones/<id>/collect/nasa
```

Recolhe dados dos últimos 30 dias da API NASA POWER (temperatura e precipitação) e calcula o risco.

**Parâmetros da API NASA consultados:**
- `T2M` — Temperatura média a 2m (ºC)
- `T2M_MAX` — Temperatura máxima (ºC)
- `T2M_MIN` — Temperatura mínima (ºC)
- `PRECTOTCORR` — Precipitação corrigida (mm)

**Resposta 200**

```json
{
  "message": "Dados NASA coletados",
  "zona": "Talatona",
  "temperatura_media": 27.34,
  "temp_max": 32.1,
  "temp_min": 22.5,
  "precipitacao_total_mm": 45.2,
  "score_risco": 62.5,
  "nivel_risco": "alto",
  "fatores": {
    "temperatura": { "score": 45, "descricao": "Temperatura ideal para reprodução do Anopheles" },
    "precipitacao": { "score": 15, "descricao": "Precipitação baixa" },
    "humidade": { "score": 0, "descricao": null },
    "agua_parada": { "score": 0, "descricao": null },
    "ndvi": { "score": 0, "descricao": null },
    "saneamento": { "score": 0, "descricao": null },
    "elevacao": { "score": 25, "descricao": "Altitude baixa, favorável ao mosquito" }
  }
}
```

**Resposta 502** — erro ao contactar a NASA ou dados insuficientes.

> **Nota:** Se o risco calculado for `alto` ou `critico`, é criado automaticamente um `MalariaAlert`.

---

### Open-Meteo

```
POST /zones/<id>/collect/openmeteo
```

Recolhe dados dos últimos 30 dias da API Open-Meteo (temperatura, precipitação, humidade) e calcula o risco.

**Parâmetros consultados:**
- `temperature_2m_mean` — Temperatura média (ºC)
- `temperature_2m_max` — Temperatura máxima (ºC)
- `temperature_2m_min` — Temperatura mínima (ºC)
- `precipitation_sum` — Precipitação total (mm)
- `relative_humidity_2m_mean` — Humidade relativa média (%)

**Resposta 200**

```json
{
  "message": "Dados Open-Meteo coletados",
  "zona": "Viana",
  "temperatura_media": 26.8,
  "precipitacao_total_mm": 38.5,
  "humidade_media": 72.3,
  "score_risco": 58.2,
  "nivel_risco": "alto",
  "fatores": { ... }
}
```

**Resposta 502** — erro ao contactar o Open-Meteo ou dados insuficientes.

> **Nota:** Se o risco calculado for `alto` ou `critico`, é criado automaticamente um `MalariaAlert`.

---

### Relatório manual

```
POST /zones/<id>/manual-report
Content-Type: application/json
```

Permite submeter dados observados localmente para calcular o risco.

**Body** (todos os campos são opcionais)

```json
{
  "temperatura_media": 28.5,
  "precipitacao": 60.0,
  "humidade": 78,
  "agua_parada": true,
  "ndvi": 0.45,
  "saneamento": 2,
  "elevacao": 85
}
```

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `temperatura_media` | float | Temperatura média (ºC) |
| `precipitacao` | float | Precipitação (mm) |
| `humidade` | float | Humidade relativa (%) |
| `agua_parada` | bool | Se há água parada |
| `ndvi` | float | NDVI (0–1) |
| `saneamento` | int | Nível de saneamento (1–5) |
| `elevacao` | float | Altitude (m) |

Se `elevacao` não for enviada, usa a altitude registada na zona.

**Resposta 201**

```json
{
  "message": "Relatório manual registado",
  "zona": "Talatona",
  "score_risco": 78.3,
  "nivel_risco": "critico",
  "fatores": { ... }
}
```

> **Nota:** Se o risco calculado for `alto` ou `critico`, é criado automaticamente um `MalariaAlert`.

---

## Risco

### Risco detalhado de uma zona

```
GET /zones/<id>/risk
```

Devolve o risco actual da zona, o último alerta e o histórico dos últimos 30 relatórios.

**Resposta 200**

```json
{
  "zona": "Talatona",
  "risco_atual": {
    "score": 62.5,
    "nivel": "alto",
    "fonte": "nasa",
    "ultima_coleta": "2026-06-13T15:30:00"
  },
  "ultimo_alerta": {
    "nivel": "alto",
    "mensagem": "Alerta de MALÁRIA em Talatona: risco ALTO (score 62.5/100). Factores críticos: [temperatura] (Temperatura ideal para reprodução do Anopheles)",
    "data": "2026-06-13T15:30:00"
  },
  "historico": [
    { "score": 55.0, "nivel": "alto", "fonte": "nasa", "data": "2026-06-12T15:30:00" },
    { "score": 42.3, "nivel": "medio", "fonte": "seed", "data": "2026-06-11T15:30:00" }
  ]
}
```

Campos do `ultimo_alerta`:

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `nivel` | string | `alto` ou `critico` |
| `mensagem` | string | Descrição textual do alerta |
| `data` | string | ISO 8601 |

Caso não exista nenhum alerta, `ultimo_alerta` é `null`.

---

### Mapa de risco geral

```
GET /risk-map
```

Devolve o risco mais recente de **todas as zonas** com as respectivas coordenadas. Ideal para desenhar um mapa de risco.

**Resposta 200**

```json
{
  "zonas": [
    {
      "zona_id": 1,
      "zona_nome": "Talatona",
      "latitude": -8.915,
      "longitude": 13.2,
      "score_risco": 62.5,
      "nivel_risco": "alto",
      "ultima_coleta": "2026-06-13T15:30:00"
    },
    {
      "zona_id": 2,
      "zona_nome": "Viana",
      "latitude": -9.0,
      "longitude": 13.3,
      "score_risco": 28.0,
      "nivel_risco": "medio",
      "ultima_coleta": "2026-06-12T10:00:00"
    }
  ]
}
```

Zonas sem nenhum relatório não aparecem na lista.

---

## Sistema de Risco

### Factores e pontuação máxima

Cada factor contribui com um score parcial. O score final (0–100) é a média ponderada.

| Factor | Score máx | Peso | Descrição |
|--------|-----------|------|-----------|
| temperatura | 45 | 20% | Temperatura média (ºC) |
| precipitacao | 40 | 20% | Precipitação total (mm) |
| humidade | 40 | 15% | Humidade relativa (%) |
| agua_parada | 50 | 20% | Presença de água parada |
| ndvi | 30 | 10% | Vegetação (NDVI) |
| saneamento | 40 | 10% | Nível de saneamento (1–5) |
| elevacao | 25 | 5% | Altitude (m) |

### Níveis de risco

| Score | Nível | Cor | Acção |
|-------|-------|-----|-------|
| 0–24 | `baixo` | Verde | Sem alerta |
| 25–49 | `medio` | Amarelo | Vigilância |
| 50–74 | `alto` | Laranja | Alerta criado |
| 75–100 | `critico` | Vermelho | Alerta criado |

### Quando um alerta é gerado

Sempre que uma coleta (NASA, Open-Meteo ou manual) resultar em risco `alto` ou `critico`, é criado um `MalariaAlert` automaticamente.

### Factores críticos

Na mensagem do alerta são listados os factores cujo score parcial é ≥ 30, indicando os principais contribuintes para o risco elevado.

---

## Códigos de Erro

| Código | Significado |
|--------|-------------|
| 200 | Sucesso |
| 201 | Criado com sucesso |
| 400 | Pedido mal formatado (ex.: zona sem coordenadas) |
| 404 | Recurso não encontrado |
| 502 | Erro ao contactar API externa (NASA, Open-Meteo) ou dados insuficientes |

**Formato de erro:**

```json
{
  "error": "Zona sem coordenadas"
}
```

---

## Como correr o projecto

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Semear a base de dados (opcional — dados de exemplo)

```bash
python seed.py
```

### 3. Iniciar o servidor

```bash
python run.py
```

O servidor arranca em `http://0.0.0.0:5555` com `debug=True`.

### 4. Aceder ao frontend

Abrir `frontend/index.html` no navegador.

---

## Exemplos com cURL

```bash
# Listar todas as zonas
curl http://127.0.0.1:5555/zones

# Criar uma nova zona
curl -X POST http://127.0.0.1:5555/zones \
  -H "Content-Type: application/json" \
  -d '{"nome":"Kilamba","latitude":-8.95,"longitude":13.25,"tipo_zona":"urbana"}'

# Obter risco detalhado da zona 1
curl http://127.0.0.1:5555/zones/1/risk

# Mapa de risco geral
curl http://127.0.0.1:5555/risk-map

# Recolher dados NASA para zona 1
curl -X POST http://127.0.0.1:5555/zones/1/collect/nasa

# Recolher dados Open-Meteo para zona 1
curl -X POST http://127.0.0.1:5555/zones/1/collect/openmeteo

# Submeter relatório manual
curl -X POST http://127.0.0.1:5555/zones/1/manual-report \
  -H "Content-Type: application/json" \
  -d '{"temperatura_media":29,"precipitacao":80,"humidade":75,"agua_parada":true,"saneamento":2}'

# Actualizar zona
curl -X PUT http://127.0.0.1:5555/zones/1 \
  -H "Content-Type: application/json" \
  -d '{"densidade_populacional":3500}'

# Eliminar zona
curl -X DELETE http://127.0.0.1:5555/zones/1
```
