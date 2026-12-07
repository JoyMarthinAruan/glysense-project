import logging
import os
import time
from importlib import metadata

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from model.predict import predict_diabetes
from model.preprocess import hitung_bmi, umur_ke_kategori

logger = logging.getLogger("glysense")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WAKTU_MULAI = time.time()

app = FastAPI(title="GlySense Diabetes Screening API", version="1.0.0")

# Asal yang diizinkan, dipisah koma. Bawaan "*" (sama seperti sebelumnya).
_origins = os.getenv("GLYSENSE_CORS_ORIGINS", "*").strip()
ALLOWED_ORIGINS = ["*"] if _origins == "*" else [o.strip() for o in _origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class PatientBase(BaseModel):
    HighBP: int = Field(ge=0, le=1)
    HighChol: int = Field(ge=0, le=1)
    CholCheck: int = Field(ge=0, le=1)
    Smoker: int = Field(ge=0, le=1)
    Stroke: int = Field(ge=0, le=1)
    HeartDiseaseorAttack: int = Field(ge=0, le=1)
    PhysActivity: int = Field(ge=0, le=1)
    Fruits: int = Field(ge=0, le=1)
    Veggies: int = Field(ge=0, le=1)
    HvyAlcoholConsump: int = Field(ge=0, le=1)
    AnyHealthcare: int = Field(ge=0, le=1)
    NoDocbcCost: int = Field(ge=0, le=1)
    GenHlth: int = Field(ge=1, le=5)
    MentHlth: int = Field(ge=0, le=30)
    PhysHlth: int = Field(ge=0, le=30)
    DiffWalk: int = Field(ge=0, le=1)
    Sex: int = Field(ge=0, le=1)
    Education: int = Field(ge=1, le=6)
    Income: int = Field(ge=1, le=8)


class PatientInput(PatientBase):      # format lama, dipakai aplikasi sekarang
    BMI: float = Field(gt=0, le=100)
    Age: int = Field(ge=1, le=13)


class PatientRaw(PatientBase):        # format baru: nilai mentah
    umur_tahun: int = Field(ge=18, le=120)
    tinggi_cm: float = Field(ge=100, le=250)
    berat_kg: float = Field(ge=25, le=300)


def _versi(paket: str):
    try:
        return metadata.version(paket)
    except metadata.PackageNotFoundError:
        return None


@app.get("/")
def home():
    return {"message": "Diabetes Screening API berjalan"}


@app.get("/health")
def health():
    threshold = None
    try:
        with open(os.path.join(BASE_DIR, "artifacts", "prediabetes_threshold.txt")) as f:
            threshold = float(f.read().strip())
    except Exception:
        pass
    return {
        "status": "ok",
        "model_dimuat": True,
        "prediabetes_threshold": threshold,
        "uptime_detik": int(time.time() - WAKTU_MULAI),
        "versi": {
            "scikit-learn": _versi("scikit-learn"),
            "xgboost": _versi("xgboost"),
            "fastapi": _versi("fastapi"),
        },
    }


@app.post("/predict")
def predict(data: PatientInput):
    try:
        return predict_diabetes(data.model_dump())
    except Exception:
        logger.exception("Prediksi gagal")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memproses prediksi.")


@app.post("/predict/mentah")
def predict_mentah(data: PatientRaw):
    d = data.model_dump()
    d["Age"] = umur_ke_kategori(d.pop("umur_tahun"))
    d["BMI"] = hitung_bmi(d.pop("tinggi_cm"), d.pop("berat_kg"))
    try:
        hasil = predict_diabetes(d)
    except Exception:
        logger.exception("Prediksi gagal")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memproses prediksi.")
    hasil["input_turunan"] = {"BMI": d["BMI"], "Age": d["Age"]}
    return hasil
