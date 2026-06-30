from flask import Flask
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')

    db.init_app(app)


    from app.routes.auth_routes import auth_bp
    from app.routes.account_routes import account_bp
    from app.routes.file_routes import file_bp
    from app.routes.folder_routes import folder_bp
    from app.routes.sharing_routes import sharing_bp
    from app.routes.upload_routes import upload_bp
    from app.routes.batch_routes import batch_bp
    from app.routes.storage_routes import storage_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(file_bp)
    app.register_blueprint(folder_bp)
    app.register_blueprint(sharing_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(batch_bp)
    app.register_blueprint(storage_bp)

    @app.route("/")
    def index():
        from flask import render_template
        return render_template("dashboard.html")

    return app
