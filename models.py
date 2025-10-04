from run import db
from datetime import datetime

class Zone(db.Model):
    __tablename__ = "zones"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow)

    reports = db.relationship("HospitalReport", backref="zona", lazy=True)
    alerts = db.relationship("Alert", backref="zona", lazy=True)


class Hospital(db.Model):
    __tablename__ = "hospitals"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    localizacao = db.Column(db.String(200), nullable=True)
    contato = db.Column(db.String(120), nullable=True)

    reports = db.relationship("HospitalReport", backref="hospital", lazy=True)


class HospitalReport(db.Model):
    __tablename__ = "hospital_reports"

    id = db.Column(db.Integer, primary_key=True)
    hospital_id = db.Column(db.Integer, db.ForeignKey("hospitals.id"), nullable=False)
    zona_id = db.Column(db.Integer, db.ForeignKey("zones.id"), nullable=False)

    doenca = db.Column(db.Enum("malaria", "dengue", "colera", name="doenca_enum"), nullable=False)
    nivel_risco = db.Column(db.Enum("baixo", "medio", "alto", name="nivel_risco_enum"), nullable=False)
    casos_confirmados = db.Column(db.Integer, nullable=False, default=0)

    observacoes = db.Column(db.Text, nullable=True)
    data_envio = db.Column(db.DateTime, default=datetime.utcnow)


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    zona_id = db.Column(db.Integer, db.ForeignKey("zones.id"), nullable=False)

    doenca = db.Column(db.Enum("malaria", "dengue", "colera", name="alert_doenca_enum"), nullable=False)
    nivel_risco = db.Column(db.Enum("baixo", "medio", "alto", name="alert_nivel_risco_enum"), nullable=False)

    mensagem = db.Column(db.String(250), nullable=False)
    data_alerta = db.Column(db.DateTime, default=datetime.utcnow)