import json
import random
from datetime import datetime, timedelta
from run import db
from models import Zone, EnvironmentReport, MalariaAlert
from risk_engine import calcular_score


def seed_database():
    db.drop_all()
    db.create_all()

    zonas_data = [
        {"nome": "Talatona", "lat": -8.915, "lon": 13.2, "elev": 85, "dens": 2500, "tipo": "urbana"},
        {"nome": "Viana", "lat": -9.0, "lon": 13.3, "elev": 50, "dens": 1800, "tipo": "periurbana"},
        {"nome": "Cazenga", "lat": -8.83, "lon": 13.27, "elev": 30, "dens": 4500, "tipo": "urbana"},
        {"nome": "Cacuaco", "lat": -8.78, "lon": 13.38, "elev": 20, "dens": 3200, "tipo": "periurbana"},
        {"nome": "Belas", "lat": -9.05, "lon": 13.1, "elev": 120, "dens": 800, "tipo": "rural"},
    ]

    zonas = []
    for z in zonas_data:
        zone = Zone(
            nome=z["nome"],
            latitude=z["lat"],
            longitude=z["lon"],
            elevacao=z["elev"],
            densidade_populacional=z["dens"],
            tipo_zona=z["tipo"],
        )
        db.session.add(zone)
        zonas.append(zone)

    db.session.commit()

    for zone in zonas:
        for dias_atras in range(30, 0, -1):
            temp_base = 24 + random.uniform(-3, 5)
            precip = random.uniform(0, 25)
            hum = random.uniform(45, 90)
            agua_parada = precip > 10 or random.random() < 0.3
            saneamento = random.randint(1, 5)
            ndvi = random.uniform(0.1, 0.7)

            score, nivel, fatores, pesos = calcular_score(
                temperatura_media=round(temp_base, 1),
                precipitacao=round(precip, 1),
                humidade=round(hum, 1),
                agua_parada=agua_parada,
                ndvi=round(ndvi, 2),
                saneamento=saneamento,
            )

            data_envio = datetime.utcnow() - timedelta(days=dias_atras)

            report = EnvironmentReport(
                zone_id=zone.id,
                temperatura_media=round(temp_base, 1),
                precipitacao=round(precip, 1),
                humidade=round(hum, 1),
                agua_parada=agua_parada,
                saneamento=saneamento,
                ndvi=round(ndvi, 2),
                elevacao=zone.elevacao,
                score_risco=score,
                nivel_risco=nivel,
                fonte="seed",
                data_coleta=data_envio,
            )
            db.session.add(report)

            if nivel in ("alto", "critico") and random.random() < 0.3:
                alerta = MalariaAlert(
                    zone_id=zone.id,
                    score_risco=score,
                    nivel_risco=nivel,
                    mensagem=f"Alerta de MALÁRIA em {zone.nome}: risco {nivel.upper()} (score {score}/100)",
                    fatores_risco=json.dumps(fatores, ensure_ascii=False),
                    data_alerta=data_envio,
                )
                db.session.add(alerta)

    db.session.commit()
    print("Base de dados semeada com sucesso!")
    print(f"Zonas: {len(zonas)}")
    print(f"Relatórios: {EnvironmentReport.query.count()}")
    print(f"Alertas: {MalariaAlert.query.count()}")


if __name__ == "__main__":
    from run import app
    with app.app_context():
        seed_database()
