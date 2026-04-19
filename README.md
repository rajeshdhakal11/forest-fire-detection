# Forest Fire Detection and Risk Prediction

This project provides:
- Image fire detection (Fire / No Fire)
- Weather-based fire risk prediction (Low / Medium / High)
- React dashboard with charts, map, and prediction history

## Project Structure

- backend: Flask API, models, and training scripts
- frontend: React dashboard (Vite)
- dataset: Weather sample CSV and image dataset folder
- notebooks: Jupyter notebooks for experiments

## Backend Setup

1. Open terminal in backend folder.
2. Create and activate Python environment.
3. Install dependencies:
   - `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and update values.
5. Run API:
   - `python app.py`

API base URL: `http://localhost:5000/api`

Endpoints:
- `POST /predict-image` with `multipart/form-data` image field name `image`
- `POST /predict-risk` JSON fields: `temperature`, `humidity`, `wind_speed`, `rainfall`
- `GET /history`
- `GET /trends`
- `GET /australia-hotspots`
- `GET /warning-history`
- `GET /recipients`
- `POST /recipients`
- `PATCH /recipients/<id>`
- `DELETE /recipients/<id>`

Warning messages:
- Fire detection and HIGH risk predictions can trigger warning messages.
- Configure channels with `ALERT_CHANNELS` in `.env`.
- Supported values: `email`, `sms`, or `email,sms`.
- Recipients are read from PostgreSQL table `alert_recipients` (active users only).
- Email requires: `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USERNAME`, `EMAIL_PASSWORD`.
- SMS requires Twilio: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_PHONE`.
- `ALERT_EMAIL_TO` and `ALERT_PHONE_TO` are optional fallbacks when recipient table is empty.

PostgreSQL setup:
- Create database `forest_fire` in PostgreSQL.
- Set `DATABASE_URL` in `.env` for PostgreSQL, e.g.
   - `postgresql+psycopg2://postgres:postgres@localhost:5432/forest_fire`
- Start API once; tables are auto-created by SQLAlchemy (`prediction_history`, `alert_recipients`).

Recipient payload examples:
- Create recipient (email):
   - `{"name":"Teacher","email":"teacher@example.com","is_active":true}`
- Create recipient (sms):
   - `{"name":"Field Officer","phone":"+61400000000","is_active":true}`

## Frontend Setup

1. Open terminal in frontend folder.
2. Install dependencies:
   - `npm install`
3. Run dev server:
   - `npm run dev`

Frontend URL: `http://localhost:5173`

## Train Models

Risk model:
- Put your weather data in `dataset/weather_fire_data.csv`
- Run from backend/train:
  - `python train_risk_model.py`

Fire image model:
- Place images in `dataset/fire_images` with class folders (for example `Fire` and `NoFire`)
- Run from backend/train:
  - `python train_fire_model.py`

## Notes

- If trained models are not found, APIs still run with fallback logic for demo purposes.
- Set MySQL in `.env` using `DATABASE_URL`. Default fallback is SQLite.
