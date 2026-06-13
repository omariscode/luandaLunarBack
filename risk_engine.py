import json

NIVEIS = ["baixo", "medio", "alto", "critico"]


def _score_temperatura(temp):
    if temp is None:
        return 0, None
    if temp < 15:
        return 5, "Temperatura muito baixa para desenvolvimento do mosquito"
    if temp < 18:
        return 15, "Temperatura baixa, desenvolvimento lento do parasita"
    if temp < 22:
        return 35, "Temperatura moderada, risco moderado"
    if temp <= 30:
        return 45, "Temperatura ideal para reprodução do Anopheles"
    if temp <= 35:
        return 25, "Temperatura alta, reduz sobrevivência do mosquito"
    return 10, "Temperatura muito alta, inviável para o mosquito"


def _score_precipitacao(precip):
    if precip is None:
        return 0, None
    if precip < 20:
        return 5, "Precipitação muito baixa, poucos criadouros"
    if precip < 50:
        return 15, "Precipitação baixa"
    if precip < 80:
        return 30, "Precipitação moderada"
    if precip <= 200:
        return 40, "Precipitação ideal para formação de criadouros"
    return 30, "Precipitação muito alta, possível efeito de lavagem"


def _score_humidade(hum):
    if hum is None:
        return 0, None
    if hum < 40:
        return 5, "Humidade muito baixa, mosquito não sobrevive"
    if hum < 60:
        return 20, "Humidade moderada"
    if hum < 80:
        return 35, "Humidade favorável ao mosquito"
    return 40, "Humidade ideal para longevidade do mosquito"


def _score_agua_parada(agua):
    if agua is None:
        return 0, None
    if agua:
        return 50, "Água parada detectada — criadouro ativo"
    return 0, "Sem água parada reportada"


def _score_ndvi(ndvi):
    if ndvi is None:
        return 0, None
    if ndvi < 0.2:
        return 5, "Vegetação escassa, poucos abrigos"
    if ndvi < 0.4:
        return 15, "Vegetação moderada"
    return 30, "Vegetação densa, abrigo para o mosquito"


def _score_saneamento(saneamento):
    if saneamento is None:
        return 0, None
    if saneamento <= 2:
        return 40, "Saneamento precário — múltiplos criadouros potenciais"
    if saneamento <= 3:
        return 20, "Saneamento regular"
    return 5, "Saneamento adequado"


def _score_elevacao(elev):
    if elev is None:
        return 0, None
    if elev > 1500:
        return 5, "Altitude elevada, desfavorável ao Anopheles"
    if elev > 800:
        return 15, "Altitude moderada"
    return 25, "Altitude baixa, favorável ao mosquito"


SCORE_MAX = {
    "temperatura": 45,
    "precipitacao": 40,
    "humidade": 40,
    "agua_parada": 50,
    "ndvi": 30,
    "saneamento": 40,
    "elevacao": 25,
}

PESOS = {
    "temperatura": 0.20,
    "precipitacao": 0.20,
    "humidade": 0.15,
    "agua_parada": 0.20,
    "ndvi": 0.10,
    "saneamento": 0.10,
    "elevacao": 0.05,
}


def calcular_score(temperatura_media=None, precipitacao=None, humidade=None,
                   agua_parada=None, ndvi=None, saneamento=None, elevacao=None):
    scores = {}
    fatores = {}

    score, desc = _score_temperatura(temperatura_media)
    scores["temperatura"] = score
    fatores["temperatura"] = {"score": score, "descricao": desc}

    score, desc = _score_precipitacao(precipitacao)
    scores["precipitacao"] = score
    fatores["precipitacao"] = {"score": score, "descricao": desc}

    score, desc = _score_humidade(humidade)
    scores["humidade"] = score
    fatores["humidade"] = {"score": score, "descricao": desc}

    score, desc = _score_agua_parada(agua_parada)
    scores["agua_parada"] = score
    fatores["agua_parada"] = {"score": score, "descricao": desc}

    score, desc = _score_ndvi(ndvi)
    scores["ndvi"] = score
    fatores["ndvi"] = {"score": score, "descricao": desc}

    score, desc = _score_saneamento(saneamento)
    scores["saneamento"] = score
    fatores["saneamento"] = {"score": score, "descricao": desc}

    score, desc = _score_elevacao(elevacao)
    scores["elevacao"] = score
    fatores["elevacao"] = {"score": score, "descricao": desc}

    ativos = [k for k in scores if scores[k] is not None and k in PESOS]
    if not ativos:
        return 0, "baixo", {}, {}

    peso_ativo = sum(PESOS[k] for k in ativos)
    max_possivel = sum(SCORE_MAX[k] * PESOS[k] for k in ativos)
    obtido = sum(scores[k] * PESOS[k] for k in ativos)

    score_final = (obtido / max_possivel * 100) if max_possivel > 0 else 0
    score_final = min(score_final, 100)

    if score_final < 25:
        nivel = "baixo"
    elif score_final < 50:
        nivel = "medio"
    elif score_final < 75:
        nivel = "alto"
    else:
        nivel = "critico"

    return round(score_final, 1), nivel, fatores, PESOS
