from app import create_app, db
from config import Config

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Database tables created successfully (if they didn't exist).")
    app.run(host="0.0.0.0", port=Config.APP_PORT, debug=True)
