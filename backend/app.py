import os
import warnings

import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS

warnings.filterwarnings("ignore")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)

# Which websites may call this API. Set ALLOWED_ORIGINS on Render to your Vercel link
# (e.g. https://my-car-app.vercel.app). "*" = allow any site (fine while testing).
_origins = os.environ.get("ALLOWED_ORIGINS", "*").strip()
CORS(app, origins="*" if _origins == "*" else [o.strip() for o in _origins.split(",") if o.strip()])

model = joblib.load(os.path.join(BASE_DIR, "random_forest_model.pkl"))
preprocessor = joblib.load(os.path.join(BASE_DIR, "preprocessor.pkl"))

TEXT_FIELDS = {
    "brand": "Brand", "model": "Model", "variant": "Variant", "body_type": "Body_Type",
    "fuel_type": "Fuel_Type", "transmission": "Transmission", "owner_type": "Owner_Type",
    "color": "Color", "insurance_type": "Insurance_Type", "service_history": "Service_History",
    "registration_type": "Registration_Type", "state": "State", "city": "City",
}
NUMBER_FIELDS = {
    "car_age": "Car_Age", "kilometers": "Kilometers_Driven", "seats": "Seats",
    "engine_cc": "Engine_CC", "power_bhp": "Power_BHP", "torque_nm": "Torque_Nm",
    "mileage_kmpl": "Mileage_kmpl", "airbags": "Airbags", "previous_accidents": "Previous_Accidents",
}


@app.get("/")
def health():
    return jsonify(status="ok", service="car-price-api")


@app.post("/api/predict")
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send the car details as JSON."), 400

    row = {}
    for key, column in TEXT_FIELDS.items():
        value = str(data.get(key, "")).strip()
        if not value:
            return jsonify(error=f"Missing field: {key}"), 400
        row[column] = value

    for key, column in NUMBER_FIELDS.items():
        try:
            number = float(data.get(key))
        except (TypeError, ValueError):
            return jsonify(error=f"'{key}' must be a number."), 400
        if number < 0:
            return jsonify(error=f"'{key}' cannot be negative."), 400
        row[column] = number

    metro = str(data.get("is_metro_city", "")).strip().lower()
    row["Is_Metro_City"] = 1 if metro in ("1", "yes", "true") else 0

    frame = pd.DataFrame([row])
    price = float(model.predict(preprocessor.transform(frame))[0])
    return jsonify(predicted_price=round(price, 2))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
