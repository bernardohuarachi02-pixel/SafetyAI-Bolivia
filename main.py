from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse # <--- Nuevo
from pydantic import BaseModel
from safety_engine import MotorSeguridadIndustrial
import shutil
import os

app = FastAPI()

# Configuración para la Nube
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

motor = MotorSeguridadIndustrial()

class DatosRiesgo(BaseModel):
    probabilidad: str
    consecuencia: str

# --- ESTA ES LA CLAVE: Servir el HTML ---
@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/api/evaluar-riesgo")
def evaluar_riesgo(datos: DatosRiesgo):
    return motor.evaluar_riesgo_insht(datos.probabilidad, datos.consecuencia)

@app.post("/api/analizar-imagen")
async def analizar_imagen(file: UploadFile = File(...)):
    # Guardar temporalmente
    file_location = f"temp_{file.filename}"
    with open(file_location, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)
    
    # Simulación IA
    filename = file.filename.lower()
    if "casco" in filename or "guante" in filename:
        resultado = {
            "deteccion": "EPP Detectado", 
            "accion": "Zona Segura", 
            "color": "VERDE",
            "confianza": "98%"
        }
    else:
        resultado = {
            "deteccion": "Riesgo: Sin EPP", 
            "accion": "ALERTA: Usar Casco", 
            "color": "ROJO",
            "confianza": "95%"
        }
    
    os.remove(file_location)
    return resultado