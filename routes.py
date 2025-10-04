import requests
from run import app, db
from sqlalchemy import func
from datetime import datetime
from flask  import jsonify, request
from models import Zone, HospitalReport, Hospital

@app.route("/zones", methods=["GET"])
def get_zones():
    zones = Zone.query.all()
    return jsonify([{"id": z.id, "nome": z.nome, "latitude": z.latitude, "longitude": z.longitude} for z in zones])

@app.route("/zones", methods=["POST"])
def create_zone():
    data = request.json
    new_zone = Zone(
        nome=data.get("nome"),
        latitude=data.get("latitude"),
        longitude=data.get("longitude")
    )
    db.session.add(new_zone)
    db.session.commit()
    return jsonify({"message": "Zona criada com sucesso", "id": new_zone.id})


@app.route("/zones/<int:zone_id>", methods=["GET"])
def get_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    return jsonify({"id": zone.id, "nome": zone.nome, "latitude": zone.latitude, "longitude": zone.longitude})


@app.route("/zones/<int:zone_id>", methods=["PUT"])
def update_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    data = request.json
    zone.nome = data.get("nome", zone.nome)
    zone.latitude = data.get("latitude", zone.latitude)
    zone.longitude = data.get("longitude", zone.longitude)
    zone.data_atualizacao = datetime.utcnow()
    db.session.commit()
    return jsonify({"message": "Zona atualizada"})


@app.route("/zones/<int:zone_id>", methods=["DELETE"])
def delete_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    db.session.delete(zone)
    db.session.commit()
    return jsonify({"message": "Zona removida"})

@app.route('/reports', methods=['GET'])
def get_reports():
    reports = HospitalReport.query.all()

    return jsonify([
        {
            "id": r.id,
            "hospital": r.hospital_id,
            "zona": r.zona_id,
            "doenca": r.doenca,
            "risco": r.nivel_risco,
            "confirmados": r.casos_confirmados,
            "observacoes": r.observacoes,


        } for r in reports
    ])

@app.route('/hospital', methods=['POST'])
def register_hospital():
    data = request.json

    new_hospital = Hospital(nome=data.get('name'), localizacao=data.get('localizacao'), contato=data.get('contato'))
    db.session.add(new_hospital)
    db.session.commit()

    return jsonify({"message": "Hospital added"}, 201)

@app.route("/zones/<int:zone_id>/reports", methods=["POST"])
def create_report(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    data = request.json
    report = HospitalReport(
        zona_id=zone.id,
        hospital_nome=data.get("hospital_nome"),
        doenca=data.get("doenca"),
        nivel_risco=data.get("nivel_risco"),
        casos_confirmados=data.get("casos_confirmados", 0),
        observacoes=data.get("observacoes")
    )
    db.session.add(report)
    db.session.commit()
    return jsonify({"message": "Relatório criado", "id": report.id})


@app.route("/reports/<int:report_id>", methods=["GET"])
def get_report(report_id):
    r = HospitalReport.query.get_or_404(report_id)

    return jsonify({
        "id": r.id,
        "zona_id": r.zona_id,
        "hospital_nome": r.hospital_nome,
        "doenca": r.doenca,
        "nivel_risco": r.nivel_risco,
        "casos_confirmados": r.casos_confirmados,
        "latitude": r.latitude,
        "longitude": r.longitude,
        "observacoes": r.observacoes,
        "data_envio": r.data_envio
    })

@app.route("/zones/<int:zone_id>/statistics", methods=["GET"])
def zone_statistics(zone_id):
    zone = Zone.query.get_or_404(zone_id)

    stats = (
        db.session.query(
            HospitalReport.doenca,
            func.count(HospitalReport.id).label("total_reports"),
            func.sum(HospitalReport.casos_confirmados).label("total_casos")
        )
        .filter(HospitalReport.zona_id == zone_id)
        .group_by(HospitalReport.doenca)
        .all()
    )

    data = [
        {"doenca": s.doenca, "relatorios": s.total_reports, "casos_confirmados": s.total_casos or 0}
        for s in stats
    ]

    return jsonify({
        "zona": zone.nome,
        "estatisticas": data
    })

@app.route("/zones/<int:zone_id>/risks", methods=["GET"])
def zone_risk(zone_id):
    zone = Zone.query.get_or_404(zone_id)

    risks = (
        db.session.query(
            HospitalReport.doenca,
            HospitalReport.nivel_risco,
            func.count(HospitalReport.id).label("ocorrencias")
        )
        .filter(HospitalReport.zona_id == zone_id)
        .group_by(HospitalReport.doenca, HospitalReport.nivel_risco)
        .all()
    )

    result = {}
    for doenca, nivel, count in risks:
        if doenca not in result:
            result[doenca] = {"baixo": 0, "medio": 0, "alto": 0}
        result[doenca][nivel] = count

    consolidated = []
    for doenca, contagem in result.items():
        max_nivel = max(contagem, key=contagem.get)
        consolidated.append({
            "doenca": doenca,
            "risco_consolidado": max_nivel,
            "detalhe": contagem
        })

    return jsonify({
        "zona": zone.nome,
        "risco_consolidado": consolidated
    })

@app.route("/statistics/global", methods=["GET"])
def global_statistics():
    stats = (
        db.session.query(
            HospitalReport.doenca,
            func.count(HospitalReport.id).label("total_reports"),
            func.sum(HospitalReport.casos_confirmados).label("total_casos")
        )
        .group_by(HospitalReport.doenca)
        .all()
    )

    data = [
        {"doenca": s.doenca, "relatorios": s.total_reports, "casos_confirmados": s.total_casos or 0}
        for s in stats
    ]

    return jsonify({
        "estatisticas_globais": data
    })

@app.route("/zones/<int:zone_id>/import/nasa", methods=["POST"])
def import_nasa_data(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    lat, lon = zone.latitude, zone.longitude

    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    params = {
        "parameters": "T2M,PRECTOTCORR",
        "start": "20250901",
        "end": "20250930",
        "latitude": lat,
        "longitude": lon,
        "community": "RE",
        "format": "JSON"
    }

    data = requests.get(url, params=params).json()

    temperaturas = data["properties"]["parameter"]["T2M"]
    precipitacoes = data["properties"]["parameter"]["PRECTOTCORR"]

    temp_media = sum(temperaturas.values()) / len(temperaturas)
    chuva_media = sum(precipitacoes.values()) / len(precipitacoes)

    if temp_media >= 28 and chuva_media >= 10:
        risco = "alto"
    elif temp_media >= 25 and chuva_media >= 5:
        risco = "medio"
    else:
        risco = "baixo"

    report = HospitalReport(
        zona_id=zone.id,
        hospital_nome="NASA",
        doenca="dengue",
        nivel_risco=risco,
        casos_confirmados=0,
        latitude=lat,
        longitude=lon,
        observacoes=f"Temp média: {temp_media:.1f}°C, Chuva média: {chuva_media:.1f}mm"
    )

    db.session.add(report)
    db.session.commit()

    return jsonify({
        "message": "Relatório automático criado com base nos dados da NASA POWER API",
        "zona": zone.nome,
        "nivel_risco": risco,
        "temp_media": round(temp_media, 2),
        "chuva_media": round(chuva_media, 2)
    })

