from app_setup import db
from datetime import datetime


class Zone(db.Model):
    __tablename__ = "zones"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    elevacao = db.Column(db.Float, nullable=True)
    densidade_populacional = db.Column(db.Integer, nullable=True)
    tipo_zona = db.Column(db.String(20), nullable=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)

    reports = db.relationship("EnvironmentReport", backref="zone", lazy=True)
    alerts = db.relationship("MalariaAlert", backref="zone", lazy=True)


class EnvironmentReport(db.Model):
    __tablename__ = "environment_reports"

    id = db.Column(db.Integer, primary_key=True)
    zone_id = db.Column(db.Integer, db.ForeignKey("zones.id"), nullable=False)

    temperatura_media = db.Column(db.Float, nullable=True)
    temperatura_min = db.Column(db.Float, nullable=True)
    temperatura_max = db.Column(db.Float, nullable=True)
    precipitacao = db.Column(db.Float, nullable=True)
    humidade = db.Column(db.Float, nullable=True)

    ndvi = db.Column(db.Float, nullable=True)
    proximidade_agua = db.Column(db.Float, nullable=True)
    elevacao = db.Column(db.Float, nullable=True)

    agua_parada = db.Column(db.Boolean, nullable=True)
    saneamento = db.Column(db.Integer, nullable=True)
    lixo_acumulado = db.Column(db.Boolean, nullable=True)

    score_risco = db.Column(db.Float, nullable=True)
    nivel_risco = db.Column(db.String(20), nullable=True)

    data_coleta = db.Column(db.DateTime, default=datetime.utcnow)
    fonte = db.Column(db.String(50), nullable=True)


class MalariaAlert(db.Model):
    __tablename__ = "malaria_alerts"

    id = db.Column(db.Integer, primary_key=True)
    zone_id = db.Column(db.Integer, db.ForeignKey("zones.id"), nullable=False)

    score_risco = db.Column(db.Float, nullable=False)
    nivel_risco = db.Column(db.String(20), nullable=False)
    mensagem = db.Column(db.String(300), nullable=False)
    fatores_risco = db.Column(db.Text, nullable=True)
    data_alerta = db.Column(db.DateTime, default=datetime.utcnow)
