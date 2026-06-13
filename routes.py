import json
import requests
from datetime import datetime, timedelta
from app_setup import app, db
from sqlalchemy import func
from flask import jsonify, request
from models import Zone, EnvironmentReport, MalariaAlert
from risk_engine import calcular_score


@app.route("/zones", methods=["GET"])
def get_zones():
    zones = Zone.query.all()
    return jsonify([
        {
            "id": z.id,
            "nome": z.nome,
            "latitude": z.latitude,
            "longitude": z.longitude,
            "elevacao": z.elevacao,
            "densidade_populacional": z.densidade_populacional,
            "tipo_zona": z.tipo_zona,
            "data_criacao": z.data_criacao.isoformat() if z.data_criacao else None
        }
        for z in zones
    ])


@app.route("/zones", methods=["POST"])
def create_zone():
    data = request.json
    zone = Zone(
        nome=data.get("nome"),
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
        elevacao=data.get("elevacao"),
        densidade_populacional=data.get("densidade_populacional"),
        tipo_zona=data.get("tipo_zona"),
    )
    db.session.add(zone)
    db.session.commit()
    return jsonify({"message": "Zona criada", "id": zone.id}), 201


@app.route("/zones/<int:zone_id>", methods=["GET"])
def get_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    return jsonify({
        "id": zone.id,
        "nome": zone.nome,
        "latitude": zone.latitude,
        "longitude": zone.longitude,
        "elevacao": zone.elevacao,
        "densidade_populacional": zone.densidade_populacional,
        "tipo_zona": zone.tipo_zona,
        "data_criacao": zone.data_criacao.isoformat() if zone.data_criacao else None
    })


@app.route("/zones/<int:zone_id>", methods=["PUT"])
def update_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    data = request.json
    zone.nome = data.get("nome", zone.nome)
    zone.latitude = data.get("latitude", zone.latitude)
    zone.longitude = data.get("longitude", zone.longitude)
    zone.elevacao = data.get("elevacao", zone.elevacao)
    zone.densidade_populacional = data.get("densidade_populacional", zone.densidade_populacional)
    zone.tipo_zona = data.get("tipo_zona", zone.tipo_zona)
    db.session.commit()
    return jsonify({"message": "Zona atualizada"})


@app.route("/zones/<int:zone_id>", methods=["DELETE"])
def delete_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    db.session.delete(zone)
    db.session.commit()
    return jsonify({"message": "Zona removida"})


def _criar_alerta(zone, score, nivel, fatores):
    alerta = MalariaAlert(
        zone_id=zone.id,
        score_risco=score,
        nivel_risco=nivel,
        mensagem=(
            f"Alerta de MALÁRIA em {zone.nome}: risco {nivel.upper()} "
            f"(score {score}/100). Factores críticos: "
            + ", ".join(
                f"[{k}] ({v['descricao']})"
                for k, v in fatores.items()
                if v.get("score") and v["score"] >= 30
            )
        ),
        fatores_risco=json.dumps(fatores, ensure_ascii=False),
    )
    db.session.add(alerta)
    return alerta


@app.route("/zones/<int:zone_id>/collect/nasa", methods=["POST"])
def collect_nasa(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    if not zone.latitude or not zone.longitude:
        return jsonify({"error": "Zona sem coordenadas"}), 400

    hoje = datetime.utcnow()
    fim = hoje.strftime("%Y%m%d")
    inicio = (hoje - timedelta(days=30)).strftime("%Y%m%d")

    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    params = {
        "parameters": "T2M,T2M_MAX,T2M_MIN,PRECTOTCORR",
        "start": inicio,
        "end": fim,
        "latitude": zone.latitude,
        "longitude": zone.longitude,
        "community": "RE",
        "format": "JSON",
    }

    try:
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        dados = resp.json()
    except Exception as e:
        return jsonify({"error": f"Erro ao buscar dados NASA: {str(e)}"}), 502

    parametros = dados["properties"]["parameter"]
    temperaturas = parametros.get("T2M", {})
    temps_max = parametros.get("T2M_MAX", {})
    temps_min = parametros.get("T2M_MIN", {})
    precipitacoes = parametros.get("PRECTOTCORR", {})

    if not temperaturas:
        return jsonify({"error": "Sem dados de temperatura"}), 502

    temp_media = sum(v for v in temperaturas.values() if v is not None) / len(temperaturas)
    temp_max = sum(v for v in temps_max.values() if v is not None) / len(temps_max) if temps_max else None
    temp_min = sum(v for v in temps_min.values() if v is not None) / len(temps_min) if temps_min else None
    chuva_total = sum(v for v in precipitacoes.values() if v is not None)

    score, nivel, fatores, pesos = calcular_score(
        temperatura_media=temp_media,
        precipitacao=chuva_total,
        elevacao=zone.elevacao,
    )

    report = EnvironmentReport(
        zone_id=zone.id,
        temperatura_media=round(temp_media, 2),
        temperatura_min=round(temp_min, 2) if temp_min else None,
        temperatura_max=round(temp_max, 2) if temp_max else None,
        precipitacao=round(chuva_total, 2),
        elevacao=zone.elevacao,
        score_risco=score,
        nivel_risco=nivel,
        fonte="nasa",
    )
    db.session.add(report)

    if nivel in ("alto", "critico"):
        _criar_alerta(zone, score, nivel, fatores)

    db.session.commit()

    return jsonify({
        "message": "Dados NASA coletados",
        "zona": zone.nome,
        "temperatura_media": round(temp_media, 2),
        "temp_max": round(temp_max, 2) if temp_max else None,
        "temp_min": round(temp_min, 2) if temp_min else None,
        "precipitacao_total_mm": round(chuva_total, 2),
        "score_risco": score,
        "nivel_risco": nivel,
        "fatores": fatores,
    })


@app.route("/zones/<int:zone_id>/collect/openmeteo", methods=["POST"])
def collect_openmeteo(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    if not zone.latitude or not zone.longitude:
        return jsonify({"error": "Zona sem coordenadas"}), 400

    hoje = datetime.utcnow()
    fim = hoje.strftime("%Y-%m-%d")
    inicio = (hoje - timedelta(days=30)).strftime("%Y-%m-%d")

    url = "https://api.open-meteo.com/v1/archive"
    params = {
        "latitude": zone.latitude,
        "longitude": zone.longitude,
        "start_date": inicio,
        "end_date": fim,
        "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_mean",
        "timezone": "Africa/Luanda",
    }

    try:
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        dados = resp.json()
    except Exception as e:
        return jsonify({"error": f"Erro ao buscar dados Open-Meteo: {str(e)}"}), 502

    daily = dados.get("daily", {})
    temps = [v for v in daily.get("temperature_2m_mean", []) if v is not None]
    temps_max = [v for v in daily.get("temperature_2m_max", []) if v is not None]
    temps_min = [v for v in daily.get("temperature_2m_min", []) if v is not None]
    chuvas = [v for v in daily.get("precipitation_sum", []) if v is not None]
    hums = [v for v in daily.get("relative_humidity_2m_mean", []) if v is not None]

    if not temps:
        return jsonify({"error": "Sem dados climáticos"}), 502

    temp_media = sum(temps) / len(temps)
    temp_max = sum(temps_max) / len(temps_max) if temps_max else None
    temp_min = sum(temps_min) / len(temps_min) if temps_min else None
    chuva_total = sum(chuvas) if chuvas else 0
    hum_media = sum(hums) / len(hums) if hums else None

    score, nivel, fatores, pesos = calcular_score(
        temperatura_media=temp_media,
        precipitacao=chuva_total,
        humidade=hum_media,
        elevacao=zone.elevacao,
    )

    report = EnvironmentReport(
        zone_id=zone.id,
        temperatura_media=round(temp_media, 2),
        temperatura_min=round(temp_min, 2) if temp_min else None,
        temperatura_max=round(temp_max, 2) if temp_max else None,
        precipitacao=round(chuva_total, 2),
        humidade=round(hum_media, 2) if hum_media else None,
        elevacao=zone.elevacao,
        score_risco=score,
        nivel_risco=nivel,
        fonte="openmeteo",
    )
    db.session.add(report)

    if nivel in ("alto", "critico"):
        _criar_alerta(zone, score, nivel, fatores)

    db.session.commit()

    return jsonify({
        "message": "Dados Open-Meteo coletados",
        "zona": zone.nome,
        "temperatura_media": round(temp_media, 2),
        "precipitacao_total_mm": round(chuva_total, 2),
        "humidade_media": round(hum_media, 2) if hum_media else None,
        "score_risco": score,
        "nivel_risco": nivel,
        "fatores": fatores,
    })


@app.route("/zones/<int:zone_id>/manual-report", methods=["POST"])
def manual_report(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    data = request.json

    score, nivel, fatores, pesos = calcular_score(
        temperatura_media=data.get("temperatura_media"),
        precipitacao=data.get("precipitacao"),
        humidade=data.get("humidade"),
        agua_parada=data.get("agua_parada"),
        ndvi=data.get("ndvi"),
        saneamento=data.get("saneamento"),
        elevacao=data.get("elevacao", zone.elevacao),
    )

    report = EnvironmentReport(
        zone_id=zone.id,
        temperatura_media=data.get("temperatura_media"),
        precipitacao=data.get("precipitacao"),
        humidade=data.get("humidade"),
        ndvi=data.get("ndvi"),
        proximidade_agua=data.get("proximidade_agua"),
        elevacao=data.get("elevacao", zone.elevacao),
        agua_parada=data.get("agua_parada"),
        saneamento=data.get("saneamento"),
        lixo_acumulado=data.get("lixo_acumulado"),
        score_risco=score,
        nivel_risco=nivel,
        fonte="manual",
    )
    db.session.add(report)

    if nivel in ("alto", "critico"):
        _criar_alerta(zone, score, nivel, fatores)

    db.session.commit()

    return jsonify({
        "message": "Relatório manual registado",
        "zona": zone.nome,
        "score_risco": score,
        "nivel_risco": nivel,
        "fatores": fatores,
    }), 201


@app.route("/zones/<int:zone_id>/risk", methods=["GET"])
def zone_risk(zone_id):
    zone = Zone.query.get_or_404(zone_id)

    ultimo_report = (
        EnvironmentReport.query
        .filter_by(zone_id=zone_id)
        .order_by(EnvironmentReport.data_coleta.desc())
        .first()
    )

    ultimo_alerta = (
        MalariaAlert.query
        .filter_by(zone_id=zone_id)
        .order_by(MalariaAlert.data_alerta.desc())
        .first()
    )

    historico = (
        EnvironmentReport.query
        .filter_by(zone_id=zone_id)
        .order_by(EnvironmentReport.data_coleta.desc())
        .limit(30)
        .all()
    )

    return jsonify({
        "zona": zone.nome,
        "risco_atual": {
            "score": ultimo_report.score_risco if ultimo_report else None,
            "nivel": ultimo_report.nivel_risco if ultimo_report else None,
            "fonte": ultimo_report.fonte if ultimo_report else None,
            "ultima_coleta": ultimo_report.data_coleta.isoformat() if ultimo_report else None,
        },
        "ultimo_alerta": {
            "nivel": ultimo_alerta.nivel_risco if ultimo_alerta else None,
            "mensagem": ultimo_alerta.mensagem if ultimo_alerta else None,
            "data": ultimo_alerta.data_alerta.isoformat() if ultimo_alerta else None,
        } if ultimo_alerta else None,
        "historico": [
            {
                "score": r.score_risco,
                "nivel": r.nivel_risco,
                "fonte": r.fonte,
                "data": r.data_coleta.isoformat(),
            }
            for r in historico
        ],
    })


@app.route("/risk-map", methods=["GET"])
def risk_map():
    subquery = (
        db.session.query(
            EnvironmentReport.zone_id,
            func.max(EnvironmentReport.data_coleta).label("max_data")
        )
        .group_by(EnvironmentReport.zone_id)
        .subquery()
    )

    reports = (
        db.session.query(EnvironmentReport)
        .join(
            subquery,
            (EnvironmentReport.zone_id == subquery.c.zone_id) &
            (EnvironmentReport.data_coleta == subquery.c.max_data)
        )
        .all()
    )

    zonas = Zone.query.all()
    zona_map = {z.id: z for z in zonas}

    resultado = []
    for r in reports:
        z = zona_map.get(r.zone_id)
        resultado.append({
            "zona_id": r.zone_id,
            "zona_nome": z.nome if z else "Desconhecida",
            "latitude": z.latitude if z else None,
            "longitude": z.longitude if z else None,
            "score_risco": r.score_risco,
            "nivel_risco": r.nivel_risco,
            "ultima_coleta": r.data_coleta.isoformat() if r.data_coleta else None,
        })

    return jsonify({"zonas": resultado})
