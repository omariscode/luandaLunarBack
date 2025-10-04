from datetime import datetime, timedelta
import random
from run import db
from models import Zone, Hospital, HospitalReport, Alert

def seed_database():
    db.drop_all()
    db.create_all()

    zonas_nomes = [
        ("Talatona", -8.915, 13.2),
        ("Viana", -9.0, 13.3),
        ("Cazenga", -8.83, 13.27),
    ]

    zonas = []
    for nome, lat, lon in zonas_nomes:
        z = Zone(nome=nome, latitude=lat, longitude=lon)
        db.session.add(z)
        zonas.append(z)

    hospitais_nomes = [
        "Hospital Geral de Luanda",
        "Clínica Vida Nova",
        "Centro de Saúde Talatona",
        "Hospital Municipal de Viana"
    ]

    hospitais = []
    for nome in hospitais_nomes:
        h = Hospital(nome=nome, localizacao="Luanda", contato="244900000000")
        db.session.add(h)
        hospitais.append(h)

    db.session.commit()

    doencas = ["malaria", "dengue", "colera"]
    niveis = ["baixo", "medio", "alto"]

    print("Report from hospitals...")
    for i in range(80):
        hospital = random.choice(hospitais)
        zona = random.choice(zonas)
        doenca = random.choice(doencas)
        nivel = random.choices(niveis, weights=[0.3, 0.4, 0.3])[0]
        casos = random.randint(1, 50)
        data_envio = datetime.utcnow() - timedelta(days=random.randint(0, 15))

        r = HospitalReport(
            hospital_id=hospital.id,
            zona_id=zona.id,
            doenca=doenca,
            nivel_risco=nivel,
            casos_confirmados=casos,
            observacoes=f"Simulação automática para {doenca}",
            data_envio=data_envio
        )
        db.session.add(r)

    db.session.commit()

    print("Alert...")
    for zona in zonas:
        for doenca in doencas:
            nivel = random.choice(niveis)
            if nivel == "alto":  
                a = Alert(
                    zona_id=zona.id,
                    doenca=doenca,
                    nivel_risco=nivel,
                    mensagem=f"Alerta de {doenca.upper()} em {zona.nome}: risco {nivel.upper()} detectado!",
                    data_alerta=datetime.utcnow()
                )
                db.session.add(a)

    db.session.commit()

    print("Sucess...!")


if __name__ == "__main__":
    seed_database()
