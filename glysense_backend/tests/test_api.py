from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
CONTOH = {"HighBP":1,"HighChol":1,"CholCheck":1,"Smoker":0,"Stroke":0,"HeartDiseaseorAttack":0,
          "PhysActivity":0,"Fruits":1,"Veggies":1,"HvyAlcoholConsump":0,"AnyHealthcare":1,
          "NoDocbcCost":0,"GenHlth":3,"MentHlth":0,"PhysHlth":0,"DiffWalk":0,"Sex":1,
          "Education":4,"Income":5}

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_predict_format_lama():
    r = client.post("/predict", json={**CONTOH, "BMI": 30, "Age": 9})
    assert r.status_code == 200
    assert r.json()["predicted_class"] in (0, 1, 2)

def test_mentah_sama_dengan_format_lama():
    lama = client.post("/predict", json={**CONTOH, "BMI": 27.7, "Age": 9}).json()
    baru = client.post("/predict/mentah", json={**CONTOH, "umur_tahun": 55, "tinggi_cm": 170, "berat_kg": 80}).json()
    assert baru["probability"] == lama["probability"]

def test_input_tidak_valid_ditolak():
    assert client.post("/predict", json={**CONTOH, "BMI": 30, "Age": 99}).status_code == 422
