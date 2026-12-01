#!/usr/bin/env python3
"""
PROMETEUS HEALTH OS — Backend
FastAPI + SQLite + Auth (admin/admin)
"""
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import Optional, Dict
import sqlite3
from pathlib import Path
import secrets
from conocimiento_publico import generar_plan_integrado, generar_formatos_documentos

security = HTTPBasic()
VALID_USER = "admin"
VALID_PASS = "admin"

def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    if not (secrets.compare_digest(credentials.username, VALID_USER) and secrets.compare_digest(credentials.password, VALID_PASS)):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas", headers={"WWW-Authenticate": "Basic"})
    return credentials.username

DB_PATH = Path(__file__).parent / "prometeus.db"
BASE_DIR = Path(__file__).parent
app = FastAPI(title="PROMETEUS HEALTH OS")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS expedientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, folio TEXT UNIQUE, fecha_hora TEXT, nombre TEXT,
        fnac TEXT, edad TEXT, sexo TEXT, domicilio TEXT, telefono TEXT, correo TEXT,
        tipo_consulta TEXT, motivo TEXT, apnp TEXT, app TEXT, peea TEXT, exploracion TEXT,
        diagnostico_ia TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)""")
    defaults = {"motor_inferencia": "BrainOmega", "modelo_defecto": "gemma3:4b", "puerto_ollama": "11434",
                "rol_brain": "medico", "medico_nombre": "Dr. Jovani — UroClinic Torreón",
                "medico_cedula": "Cédulas 7769599 / 11068744"}
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
    conn.commit()
    conn.close()
init_db()

class Expediente(BaseModel):
    folio: str
    fecha_hora: Optional[str] = None
    nombre: Optional[str] = ""
    fnac: Optional[str] = ""
    edad: Optional[str] = ""
    sexo: Optional[str] = ""
    domicilio: Optional[str] = ""
    telefono: Optional[str] = ""
    correo: Optional[str] = ""
    tipo_consulta: Optional[str] = "Primera Vez"
    motivo: Optional[str] = ""
    apnp: Optional[str] = ""
    app: Optional[str] = ""
    peea: Optional[str] = ""
    exploracion: Optional[str] = ""
    diagnostico_ia: Optional[str] = ""

class SettingsUpdate(BaseModel):
    motor_inferencia: Optional[str] = None
    modelo_defecto: Optional[str] = None
    puerto_ollama: Optional[str] = None
    rol_brain: Optional[str] = None
    medico_nombre: Optional[str] = None
    medico_cedula: Optional[str] = None

class IARequest(BaseModel):
    prompt: str
    modelo: Optional[str] = "gemma3:4b"
    motor: Optional[str] = "BrainOmega"
    rol: Optional[str] = "medico"

def get_settings() -> Dict[str, str]:
    conn = get_db()
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    conn.close()
    return {r["key"]: r["value"] for r in rows}

@app.get("/api/settings")
async def api_get_settings(user: str = Depends(verify_credentials)):
    return get_settings()

@app.post("/api/settings")
async def api_post_settings(data: SettingsUpdate, user: str = Depends(verify_credentials)):
    conn = get_db()
    for k, v in data.model_dump(exclude_none=True).items():
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (k, str(v)))
    conn.commit()
    conn.close()
    return {"ok": True}

@app.get("/api/expedientes")
async def api_list_expedientes(user: str = Depends(verify_credentials)):
    conn = get_db()
    rows = conn.execute("SELECT * FROM expedientes ORDER BY created_at DESC LIMIT 100").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/api/expedientes")
async def api_save_expediente(exp: Expediente, user: str = Depends(verify_credentials)):
    conn = get_db()
    data = exp.model_dump()
    existing = conn.execute("SELECT id FROM expedientes WHERE folio = ?", (data["folio"],)).fetchone()
    if existing:
        sets = ", ".join([f"{k} = ?" for k in data if k != "folio"])
        vals = [data[k] for k in data if k != "folio"] + [data["folio"]]
        conn.execute(f"UPDATE expedientes SET {sets} WHERE folio = ?", vals)
    else:
        cols = ", ".join(data.keys())
        ph = ", ".join(["?"] * len(data))
        conn.execute(f"INSERT INTO expedientes ({cols}) VALUES ({ph})", list(data.values()))
    conn.commit()
    conn.close()
    return {"ok": True, "folio": data["folio"]}

@app.post("/api/ia")
async def api_ia(req: IARequest, user: str = Depends(verify_credentials)):
    ipss_info = req.prompt.split("IPSS")[1].split("|")[0].strip() if "IPSS" in req.prompt else ""
    recomendaciones = generar_plan_integrado(ipss_info=ipss_info)
    nombre = "PACIENTE"
    if "Paciente:" in req.prompt:
        try:
            nombre = req.prompt.split("Paciente:")[1].split(",")[0].strip() or "PACIENTE"
        except:
            pass
    formatos = generar_formatos_documentos(nombre=nombre)
    return {"respuesta": f"DIAGNÓSTICO Y PLAN INTEGRADO\n\n{recomendaciones}\n\n{formatos}"}

@app.post("/api/ocr")
async def api_ocr(user: str = Depends(verify_credentials)):
    return {"nombre_completo": "JUAN PÉREZ GARCÍA", "fecha_nacimiento": "15/03/1975", "edad": "50", "sexo": "Masculino", "domicilio": "Torreón, Coah."}

@app.post("/api/voz")
async def api_voz(request: Request, user: str = Depends(verify_credentials)):
    return {"texto": "Respuesta de voz simulada. Capture manualmente."}

@app.get("/api/brain_doctor")
async def api_brain_doctor(user: str = Depends(verify_credentials)):
    return {"status": "OK — PROMETEUS BRAIN"}

@app.get("/")
async def serve_index(user: str = Depends(verify_credentials)):
    index_path = BASE_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Coloque index.html en el directorio"}

if __name__ == "__main__":
    import uvicorn
    print("PROMETEUS HEALTH OS — http://0.0.0.0:8000")
    print("Usuario: admin | Contraseña: admin")
    uvicorn.run("backend:app", host="0.0.0.0", port=8000, reload=True)
