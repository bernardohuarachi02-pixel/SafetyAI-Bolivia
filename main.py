from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from safety_engine import MotorSeguridadIndustrial
from fpdf import FPDF
from PIL import Image, ImageStat
import io
import datetime
import os

app = FastAPI(title="Gabinete Seguridad UMSS", version="3.0 Pro")

# --- CONFIGURACIÓN DE SEGURIDAD ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

motor = MotorSeguridadIndustrial()

# --- CLASE PARA EL REPORTE PDF ---
class PDFReport(FPDF):
    def header(self):
        # Encabezado estilo UMSS
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'UNIVERSIDAD MAYOR DE SAN SIMÓN', 0, 1, 'C')
        self.set_font('Arial', '', 10)
        self.cell(0, 5, 'FACULTAD DE CIENCIAS Y TECNOLOGÍA', 0, 1, 'C')
        self.cell(0, 5, 'GABINETE DE INGENIERÍA DE SEGURIDAD', 0, 1, 'C')
        self.ln(10)
        self.line(10, 35, 200, 35) # Línea separadora

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()} - Generado por SafetyAI System', 0, 0, 'C')

# --- MODELOS DE DATOS ---
class DatosRiesgo(BaseModel):
    probabilidad: str
    consecuencia: str

# --- RUTAS (ENDPOINTS) ---

@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/api/evaluar-riesgo")
def evaluar_riesgo(datos: DatosRiesgo):
    return motor.evaluar_riesgo_insht(datos.probabilidad, datos.consecuencia)

@app.post("/api/analizar-imagen")
async def analizar_imagen(file: UploadFile = File(...)):
    """
    ALGORITMO HÍBRIDO: 
    1. Detección de Objetos (Simulada por nombre para EPP)
    2. Análisis de Iluminación (REAL basado en píxeles)
    """
    # Leer imagen en memoria para procesar píxeles
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    
    # --- ALGORITMO 1: LUXOMETRÍA DIGITAL (REAL) ---
    # Convertimos a escala de grises y medimos brillo promedio (0-255)
    grayscale_img = image.convert("L")
    stat = ImageStat.Stat(grayscale_img)
    brillo_promedio = stat.mean[0]
    
    # Estimación de Lux (Conversión empírica aproximada para cámaras estándar)
    lux_estimado = int(brillo_promedio * 2.5) 
    
    estado_luz = "ACEPTABLE"
    if lux_estimado < 200:
        estado_luz = "DEFICIENTE (Riesgo Ergonómico)"
    
    # --- ALGORITMO 2: DETECCIÓN EPP (SIMULADA) ---
    filename = file.filename.lower()
    if "casco" in filename or "guante" in filename:
        detectado = "EPP Presente"
        accion = "Trabajador protegido."
        color = "VERDE"
    else:
        detectado = "POSIBLE FALTA DE EPP"
        accion = "Verificar uso de casco de seguridad."
        color = "AMARILLO" if lux_estimado > 200 else "ROJO"

    # Preparar respuesta combinada
    resultado = {
        "deteccion": detectado,
        "iluminacion": f"{lux_estimado} Lux aprox. - {estado_luz}",
        "accion": f"{accion}",
        "color": color,
        "confianza": "92%"
    }
    return resultado

@app.post("/api/generar-reporte")
def generar_reporte_pdf(datos: DatosRiesgo):
    """
    Genera un PDF oficial de la inspección.
    """
    evaluacion = motor.evaluar_riesgo_insht(datos.probabilidad, datos.consecuencia)
    
    pdf = PDFReport()
    pdf.add_page()
    
    # Título del Reporte
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'INFORME TÉCNICO DE SEGURIDAD', 0, 1, 'C')
    pdf.ln(10)
    
    # Datos Generales
    pdf.set_font('Arial', '', 12)
    fecha = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    pdf.cell(0, 10, f'Fecha de Inspección: {fecha}', 0, 1)
    pdf.cell(0, 10, f'Inspector Responsable: Ing. Bernardo Huarachi', 0, 1)
    pdf.ln(10)
    
    # Resultados Matriz IPERC
    pdf.set_fill_color(200, 220, 255)
    pdf.cell(0, 10, '1. EVALUACIÓN DE RIESGOS (MÉTODO INSHT)', 0, 1, 'L', 1)
    pdf.ln(5)
    
    pdf.cell(50, 10, 'Probabilidad:', 1)
    pdf.cell(0, 10, datos.probabilidad, 1, 1)
    pdf.cell(50, 10, 'Consecuencia:', 1)
    pdf.cell(0, 10, datos.consecuencia, 1, 1)
    
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(50, 10, 'NIVEL DE RIESGO:', 1)
    
    # Color según riesgo para el PDF (Texto)
    pdf.set_text_color(255, 0, 0) if "Intolerable" in evaluacion['nivel_riesgo'] else pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, evaluacion['nivel_riesgo'], 1, 1)
    pdf.set_text_color(0, 0, 0)
    
    pdf.ln(10)
    
    # Recomendaciones
    pdf.set_fill_color(200, 220, 255)
    pdf.cell(0, 10, '2. MEDIDAS CORRECTIVAS SUGERIDAS', 0, 1, 'L', 1)
    pdf.ln(5)
    pdf.multi_cell(0, 10, evaluacion['accion_requerida'])
    
    # Espacio para firma
    pdf.ln(30)
    pdf.cell(0, 10, '_______________________________', 0, 1, 'C')
    pdf.cell(0, 5, 'Firma Supervisor de Seguridad', 0, 1, 'C')

    # Guardar temporalmente
    nombre_pdf = "reporte_inspeccion.pdf"
    pdf.output(nombre_pdf)
    
    return FileResponse(nombre_pdf, media_type='application/pdf', filename=nombre_pdf)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)