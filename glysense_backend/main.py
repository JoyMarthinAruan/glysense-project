from fastapi import FastAPI
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from model.predict import predict_diabetes

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class PatientInput(BaseModel):
    HighBP: int = Field(ge=0, le=1)
    HighChol: int = Field(ge=0, le=1)
    CholCheck: int = Field(ge=0, le=1)
    BMI: float = Field(gt=0)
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
    Age: int = Field(ge=1, le=13)
    Education: int = Field(ge=1, le=6)
    Income: int = Field(ge=1, le=8)
from model.preprocess import umur_ke_kategori, hitung_bmi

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


class PatientInput(PatientBase):      
    BMI: float = Field(gt=0, le=100)
    Age: int = Field(ge=1, le=13)


class PatientRaw(PatientBase):        
    umur_tahun: int = Field(ge=18, le=120)
    tinggi_cm: float = Field(ge=100, le=250)
    berat_kg: float = Field(ge=25, le=300)

@app.get("/")
def home():
    return {
        "message": "Diabetes Screening API berjalan"
    }


@app.post("/predict")
def predict(data: PatientInput):
    input_data = data.model_dump()

    result = predict_diabetes(input_data)

    return result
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
