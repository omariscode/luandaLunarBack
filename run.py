from app_setup import app, db

import routes

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True, port=5555, host='0.0.0.0')
