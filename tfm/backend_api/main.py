import os
import io
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
import fitz  # PyMuPDF
from PIL import Image

# Importamos nuestros módulos de IA
from tfm.backend_api.pln_chat.rag_engine import ProfessionalSenaRAG
from tfm.backend_api.vision_aprendices.detector import SenaVisionProcessor
# Nota: Si tienes classifier.py separado, lo importaríamos aquí también.

app = FastAPI(
    title="Master AI Portfolio API",
    version="1.0.0",
    description="API Gateway para microservicios de Inteligencia Artificial - Proyecto FÉNIX"
)

# --- INICIALIZACIÓN DE MOTORES (Se ejecuta al arrancar el contenedor) ---
try:
    rag_engine = ProfessionalSenaRAG(directorio_raw="data/raw")
    vision_processor = SenaVisionProcessor(model_path="data/model/yolov8n.pt")
    print(f"✅ RAG Engine inicializado con {len(rag_engine.documentos_indexados)} documentos.")
    print(f"✅ Vision Processor inicializado.")
except Exception as e:
    print(f"⚠️ Error al inicializar motores: {e}")
    rag_engine = None
    vision_processor = None

# --- MODELOS DE DATOS (Pydantic) ---
class QueryRequest(BaseModel):
    query: str

# --- ENDPOINTS BASE ---
@app.get("/")
def read_root():
    return {"status": "ok", "message": "Backend FastAPI operativo"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

# --- ENDPOINT 1: RAG (CONOCIMIENTO SENA) ---
@app.post("/api/v1/rag/consulta")
def consultar_rag(request: QueryRequest):
    if not rag_engine:
        raise HTTPException(status_code=500, detail="El motor RAG no está inicializado.")
    try:
        respuesta = rag_engine.consultar(request.query)
        return {"status": "success", "query": request.query, "respuesta": respuesta}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- ENDPOINT 2: VISIÓN ARTIFICIAL (YOLO + OCR) ---
@app.post("/api/v1/vision/detectar")
async def detectar_objetos(file: UploadFile = File(...)):
    if not vision_processor:
        raise HTTPException(status_code=500, detail="El procesador de visión no está inicializado.")
    try:
        # Leer la imagen subida por el usuario
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        
        # Guardar temporalmente para que YOLO lo procese
        temp_path = f"data/temp/{file.filename}"
        os.makedirs("data/temp", exist_ok=True)
        image.save(temp_path)

        # Ejecutar el detector
        annotated_img, results = vision_processor.procesar_imagen(temp_path)
        
        # Extraer métricas (simuladas por ahora, pero basadas en el resultado real)
        detecciones = []
        if results and len(results) > 0:
            for box in results[0].boxes:
                detecciones.append({
                    "clase": results[0].names[int(box.cls[0])],
                    "confianza": float(box.conf[0])
                })

        return {
            "status": "success",
            "archivo": file.filename,
            "detecciones": detecciones,
            "estado_auditoria": "Conforme" if len(detecciones) > 0 else "Sin objetos detectados"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- ENDPOINT 3: ANALÍTICA PDF ---
@app.post("/api/v1/pdf/analizar")
async def analizar_pdf(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        doc = fitz.open(stream=contents, filetype="pdf")
        
        paginas = len(doc)
        texto_completo = ""
        for page in doc:
            texto_completo += page.get_text()
            
        doc.close()

        # Simulamos extracción de entidades (en producción usarías spaCy o similar)
        entidades = ["SENA Colombia", "UNIR", "Agentic AI", "MLOps"] if "SENA" in texto_completo else ["Documento General"]

        return {
            "status": "success",
            "documento": file.filename,
            "paginas_detectadas": paginas,
            "entidades_clave": entidades,
            "estatus": "Estructurado en JSON dinámico"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))