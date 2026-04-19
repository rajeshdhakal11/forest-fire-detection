import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from db import db
from routes.predict import predict_bp


load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"), override=True)

from config import Config


def warn_missing_models(app):
    model_dir = os.path.join(app.root_path, "model")
    required = ["fire_model.h5", "risk_model.pkl"]

    missing = [name for name in required if not os.path.exists(os.path.join(model_dir, name))]
    if missing:
        print(
            "[Startup Warning] Missing trained model files in backend/model: "
            + ", ".join(missing)
        )


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)
    warn_missing_models(app)

    with app.app_context():
        db.create_all()

    app.register_blueprint(predict_bp, url_prefix="/api")
    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
