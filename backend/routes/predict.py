import json

from flask import Blueprint, jsonify, request

from db import db
from models import AlertRecipient, PredictionHistory
from services.alert_service import send_fire_alert, send_warning_message
from services.image_predictor import ImagePredictor
from services.risk_predictor import RiskPredictor


predict_bp = Blueprint("predict", __name__)

image_predictor = ImagePredictor()
risk_predictor = RiskPredictor()


@predict_bp.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"})


@predict_bp.route("/predict-image", methods=["POST"])
def predict_image():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image = request.files["image"]

    try:
        result = image_predictor.predict(image)
    except Exception as exc:
        return jsonify({"error": f"Image prediction failed: {str(exc)}"}), 500

    warning = {"sent": False, "triggered": False, "message": "No warning triggered"}
    if result["label"] == "Fire":
        warning = send_fire_alert(result["confidence"])
        warning["triggered"] = True
        warning["message"] = "Fire detected. Warning message was triggered."

    history = PredictionHistory(
        prediction_type="image",
        label=result["label"],
        confidence=result["confidence"],
        extra_data=json.dumps(
            {
                "fire_probability": result["fire_probability"],
                "warning": warning,
            }
        ),
    )
    try:
        db.session.add(history)
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        return jsonify({"error": f"Failed to save image prediction: {str(exc)}"}), 500

    return jsonify({**result, "warning": warning})


@predict_bp.route("/predict-risk", methods=["POST"])
def predict_risk():
    payload = request.get_json(silent=True) or {}
    required = ["temperature", "humidity", "wind_speed", "rainfall"]

    if not all(k in payload for k in required):
        return jsonify({"error": "Missing one or more required fields"}), 400

    try:
        temperature = float(payload["temperature"])
        humidity = float(payload["humidity"])
        wind_speed = float(payload["wind_speed"])
        rainfall = float(payload["rainfall"])
    except ValueError:
        return jsonify({"error": "Inputs must be numeric"}), 400

    try:
        result = risk_predictor.predict(temperature, humidity, wind_speed, rainfall)
    except Exception as exc:
        return jsonify({"error": f"Risk prediction failed: {str(exc)}"}), 500

    warning = {"sent": False, "triggered": False, "message": "No warning triggered"}
    if result["risk_level"] == "HIGH":
        warning = send_warning_message(
            subject="Forest Fire Risk Warning",
            message=(
                "Warning: HIGH forest fire risk predicted. "
                f"Probability: {result['risk_probability']:.2f}. "
                f"Temp={temperature}, Humidity={humidity}, "
                f"Wind={wind_speed}, Rainfall={rainfall}."
            ),
        )
        warning["triggered"] = True
        warning["message"] = "HIGH risk detected. Warning message was triggered."

    history = PredictionHistory(
        prediction_type="risk",
        label=result["risk_level"],
        confidence=result["risk_probability"],
        temperature=temperature,
        humidity=humidity,
        wind_speed=wind_speed,
        rainfall=rainfall,
        extra_data=json.dumps({"warning": warning}),
    )
    try:
        db.session.add(history)
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        return jsonify({"error": f"Failed to save risk prediction: {str(exc)}"}), 500

    return jsonify({**result, "warning": warning})


@predict_bp.route("/warning-history", methods=["GET"])
def warning_history():
    rows = (
        PredictionHistory.query.order_by(PredictionHistory.created_at.desc())
        .limit(150)
        .all()
    )

    entries = []
    for row in rows:
        parsed = {}
        if row.extra_data:
            try:
                parsed = json.loads(row.extra_data)
            except ValueError:
                parsed = {}

        warning = parsed.get("warning")
        if not warning:
            continue

        entries.append(
            {
                "id": row.id,
                "created_at": row.created_at.isoformat(),
                "prediction_type": row.prediction_type,
                "label": row.label,
                "triggered": bool(warning.get("triggered", False)),
                "sent": bool(warning.get("sent", False)),
                "channels": warning.get("channels", []),
                "message": warning.get("message", ""),
                "details": warning.get("details", []),
            }
        )

    return jsonify(entries)


@predict_bp.route("/recipients", methods=["GET"])
def list_recipients():
    rows = AlertRecipient.query.order_by(AlertRecipient.created_at.desc()).all()
    return jsonify([row.to_dict() for row in rows])


@predict_bp.route("/recipients", methods=["POST"])
def create_recipient():
    payload = request.get_json(silent=True) or {}
    name = payload.get("name")
    email = payload.get("email")
    phone = payload.get("phone")
    is_active = bool(payload.get("is_active", True))

    if not email and not phone:
        return jsonify({"error": "At least one of email or phone is required"}), 400

    if email:
        existing = AlertRecipient.query.filter_by(email=email).first()
        if existing:
            return jsonify({"error": "Recipient with this email already exists"}), 409

    if phone:
        existing = AlertRecipient.query.filter_by(phone=phone).first()
        if existing:
            return jsonify({"error": "Recipient with this phone already exists"}), 409

    recipient = AlertRecipient(
        name=name,
        email=email,
        phone=phone,
        is_active=is_active,
    )
    db.session.add(recipient)
    db.session.commit()
    return jsonify(recipient.to_dict()), 201


@predict_bp.route("/recipients/<int:recipient_id>", methods=["PATCH"])
def update_recipient(recipient_id):
    recipient = AlertRecipient.query.get(recipient_id)
    if not recipient:
        return jsonify({"error": "Recipient not found"}), 404

    payload = request.get_json(silent=True) or {}
    if "name" in payload:
        recipient.name = payload["name"]
    if "email" in payload:
        recipient.email = payload["email"]
    if "phone" in payload:
        recipient.phone = payload["phone"]
    if "is_active" in payload:
        recipient.is_active = bool(payload["is_active"])

    db.session.commit()
    return jsonify(recipient.to_dict())


@predict_bp.route("/recipients/<int:recipient_id>", methods=["DELETE"])
def delete_recipient(recipient_id):
    recipient = AlertRecipient.query.get(recipient_id)
    if not recipient:
        return jsonify({"error": "Recipient not found"}), 404

    db.session.delete(recipient)
    db.session.commit()
    return jsonify({"deleted": True, "id": recipient_id})


@predict_bp.route("/history", methods=["GET"])
def get_history():
    rows = (
        PredictionHistory.query.order_by(PredictionHistory.created_at.desc())
        .limit(100)
        .all()
    )
    return jsonify([row.to_dict() for row in rows])


@predict_bp.route("/trends", methods=["GET"])
def get_trends():
    rows = (
        PredictionHistory.query.filter_by(prediction_type="risk")
        .order_by(PredictionHistory.created_at.asc())
        .all()
    )

    result = []
    for row in rows:
        result.append(
            {
                "date": row.created_at.strftime("%Y-%m-%d"),
                "risk_probability": row.confidence,
                "risk_level": row.label,
            }
        )

    return jsonify(result)


@predict_bp.route("/australia-hotspots", methods=["GET"])
def australia_hotspots():
    return jsonify(
        [
            {"region": "NSW", "lat": -33.8688, "lng": 151.2093, "risk": "HIGH"},
            {"region": "Victoria", "lat": -37.8136, "lng": 144.9631, "risk": "MEDIUM"},
            {"region": "Queensland", "lat": -27.4698, "lng": 153.0251, "risk": "MEDIUM"},
            {"region": "South Australia", "lat": -34.9285, "lng": 138.6007, "risk": "LOW"},
        ]
    )
