"""Tes otomatis tambahan untuk skenario 2 dan 4 pada Tabel 3.8.
Letakkan di folder tests/ lalu jalankan:  python -m pytest -q
Skenario 2: respons API harus identik dengan model yang dipanggil langsung.
Skenario 4: BMI negatif dan Age = 14 harus ditolak dengan kode 422.
"""
from fastapi.testclient import TestClient

from main import app
from model.predict import predict_diabetes

client = TestClient(app)
CONTOH = {"HighBP": 1, "HighChol": 1, "CholCheck": 1, "Smoker": 0, "Stroke": 0, "HeartDiseaseorAttack": 0,
          "PhysActivity": 0, "Fruits": 1, "Veggies": 1, "HvyAlcoholConsump": 0, "AnyHealthcare": 1,
          "NoDocbcCost": 0, "GenHlth": 3, "MentHlth": 0, "PhysHlth": 0, "DiffWalk": 0, "Sex": 1,
          "Education": 4, "Income": 5}


def test_api_sama_dengan_model_langsung():
    data = {**CONTOH, "BMI": 30, "Age": 9}
    lewat_api = client.post("/predict", json=data).json()
    langsung = predict_diabetes(dict(data))
    assert lewat_api["predicted_class"] == langsung["predicted_class"]
    assert lewat_api["probability"] == langsung["probability"]


def test_bmi_negatif_ditolak():
    assert client.post("/predict", json={**CONTOH, "BMI": -5, "Age": 9}).status_code == 422


def test_age_14_ditolak():
    assert client.post("/predict", json={**CONTOH, "BMI": 30, "Age": 14}).status_code == 422
