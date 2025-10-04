from flask import Flask, jsonify, request
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = 'scodilson'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db = SQLAlchemy(app)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True, port=5555, host='0.0.0.0')