"""
Re-trains the model and exports everything the website needs.

Run this ONLY if you change the data or want to retrain:
    cd training
    pip install -r requirements.txt
    python train_model.py

It writes:
    ../backend/random_forest_model.pkl
    ../backend/preprocessor.pkl
    ../frontend/options.js   (dropdown values for the website form)
"""
import json
import os
import warnings

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore")
pd.options.future.infer_string = False  # keep text columns as plain "object" (no pyarrow needed on the server)

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(HERE, "..", "backend")
FRONTEND = os.path.join(HERE, "..", "frontend")

df = pd.read_csv(os.path.join(HERE, "used_car_1.csv"))
ml_df = df.drop(columns=["Car_ID", "Year"])
X = ml_df.drop(columns=["Price_Lakhs"])
y = ml_df["Price_Lakhs"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)

categorical_features = list(X_train.select_dtypes(include=["object"]).columns)
numerical_features = list(X_train.select_dtypes(exclude=["object"]).columns)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numerical_features),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),
    ]
)
A = preprocessor.fit_transform(X_train)
B = preprocessor.transform(X_test)

# min_samples_leaf=5 keeps the model small enough for Render's free plan (512 MB RAM)
# while keeping accuracy very close to the unlimited-depth forest.
model = RandomForestRegressor(n_estimators=100, min_samples_leaf=5, random_state=42, n_jobs=-1)
model.fit(A, y_train)
pred = model.predict(B)
print(f"R2  : {r2_score(y_test, pred):.4f}")
print(f"MAE : {mean_absolute_error(y_test, pred):.3f} lakhs")

joblib.dump(model, os.path.join(BACKEND, "random_forest_model.pkl"), compress=3)
joblib.dump(preprocessor, os.path.join(BACKEND, "preprocessor.pkl"), compress=3)

# ---- dropdown options for the website, taken straight from the data ----
brand_models = {b: sorted(g["Model"].unique().tolist()) for b, g in df.groupby("Brand")}
body_by_model = df.groupby("Model")["Body_Type"].agg(lambda s: s.mode().iloc[0]).to_dict()
state_cities = {s: sorted(g["City"].unique().tolist()) for s, g in df.groupby("State")}
city_metro = {c: int(g["Is_Metro_City"].max()) for c, g in df.groupby("City")}

options = {
    "brand_models": brand_models,
    "body_by_model": body_by_model,
    "variants": sorted(df["Variant"].unique().tolist()),
    "body_types": sorted(df["Body_Type"].unique().tolist()),
    "fuel_types": sorted(df["Fuel_Type"].unique().tolist()),
    "transmissions": sorted(df["Transmission"].unique().tolist()),
    "owner_types": ["First Owner", "Second Owner", "Third Owner", "Fourth & Above Owner"],
    "colors": sorted(df["Color"].unique().tolist()),
    "insurance_types": sorted(df["Insurance_Type"].unique().tolist()),
    "service_histories": ["Full Service History", "Partial Service History", "No Record"],
    "registration_types": sorted(df["Registration_Type"].unique().tolist()),
    "state_cities": state_cities,
    "city_metro": city_metro,
}
with open(os.path.join(FRONTEND, "options.js"), "w", encoding="utf-8") as f:
    f.write("window.CAR_OPTIONS = " + json.dumps(options, indent=2, ensure_ascii=False) + ";\n")
print("Saved model, preprocessor and options.js")
