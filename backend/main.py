from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
import uuid
import io
import base64
import qrcode
from datetime import date, datetime

# Importaciones locales de módulos
from database import get_db
from schemas import (
    LoginRequest, VecinoRegister, VisitaNormalRequest, 
    PrerregistroRequest, QRCheckRequest
)

app = FastAPI(
    title="Sistema de Garita Tecnológica", 
    description="Backend robusto y modularizado para control residencial"
)

# Configuración obligatoria de CORS para intercomunicación
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- AUTENTICACIÓN ---
@app.post("/api/auth/login")
def login(data: LoginRequest, db=Depends(get_db)):
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, username, rol, nombre_completo, correo, codigo_unico, vivienda FROM usuarios WHERE username = %s AND password_hash = %s AND estado_activo = TRUE",
        (data.username, data.password)
    )
    user = cursor.fetchone()
    if not user:
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    return user

# --- ADMINISTRACIÓN Y GESTIÓN DE VECINOS ---
@app.post("/api/admin/vecinos")
def registrar_vecino(data: VecinoRegister, db=Depends(get_db)):
    cursor = db.cursor()
    codigo_generado = f"VN-{str(uuid.uuid4()).split('-')[0].upper()}"
    try:
        cursor.execute(
            "INSERT INTO usuarios (username, password_hash, rol, nombre_completo, correo, codigo_unico, vivienda) VALUES (%s, %s, 'vecino', %s, %s, %s, %s) RETURNING id, codigo_unico",
            (data.username, data.password, data.nombre_completo, data.correo, codigo_generado, data.vivienda)
        )
        nuevo = cursor.fetchone()
        db.commit()
        return {"message": "Vecino registrado exitosamente", "data": nuevo}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=400, detail="El nombre de usuario o correo ya se encuentra registrado")

@app.get("/api/admin/reportes")
def obtener_reporte_general(db=Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("""
        SELECT v.id, vis.nombre as visitante, vis.dpi_licencia, v.placa_vehiculo as placa, 
               u.nombre_completo as vecino, u.vivienda, v.fecha_hora_entrada, v.fecha_hora_salida, 
               v.tipo_ingreso, v.agente_registro
        FROM visitas v
        JOIN visitantes vis ON v.visitante_id = vis.id
        JOIN usuarios u ON v.usuario_id = u.id
        ORDER BY v.fecha_hora_entrada DESC
    """)
    return cursor.fetchall()

# --- CONTROL DE OPERACIONES EN GARITA ---
@app.post("/api/garita/ingreso-normal")
def ingreso_normal(data: VisitaNormalRequest, db=Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT id, nombre_completo, correo, vivienda FROM usuarios WHERE codigo_unico = %s AND rol = 'vecino'", (data.codigo_unico_vecino,))
    vecino = cursor.fetchone()
    if not vecino:
        raise HTTPException(status_code=404, detail="El código único de vecino no es válido")
    
    cursor.execute("SELECT id FROM visitantes WHERE dpi_licencia = %s", (data.dpi_licencia,))
    visitante = cursor.fetchone()
    if not visitante:
        cursor.execute("INSERT INTO visitantes (dpi_licencia, nombre) VALUES (%s, %s) RETURNING id", (data.dpi_licencia, data.nombre_visitante))
        visitante = cursor.fetchone()
        
    cursor.execute(
        "INSERT INTO visitas (visitante_id, usuario_id, placa_vehiculo, tipo_ingreso, agente_registro) VALUES (%s, %s, %s, 'normal', %s) RETURNING id",
        (visitante['id'], vecino['id'], data.placa_vehiculo, data.agente_nombre)
    )
    db.commit()
    
    # Simulación por consola del correo obligatorio
    print(f"\nCORREO ENVIADO A: {vecino['correo']} | Notificación de Visita Normal.")
    return {"status": "success", "message": "Acceso registrado. Vecino notificado por correo electrónico."}

# --- GENERACIÓN DE PRERREGISTROS CON QR VISUAL ---
@app.post("/api/vecino/prerregistro")
def crear_prerregistro(data: PrerregistroRequest, db=Depends(get_db)):
    cursor = db.cursor()
    qr_token = f"QR-{str(uuid.uuid4())[:8].upper()}"
    
    cursor.execute(
        "INSERT INTO prerregistros (usuario_id, nombre_visitante, dpi_visitante, placa_vehiculo, qr_codigo, fecha_valida) VALUES (%s, %s, %s, %s, %s, %s)",
        (data.vecino_id, data.nombre_visitante, data.dpi_visitante, data.placa_vehiculo, qr_token, data.fecha_valida)
    )
    db.commit()
    
    # Generar físicamente la imagen del código QR en memoria
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(qr_token)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convertir la imagen a Base64 para enviarla de forma nativa por HTTP
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return {
        "message": "Prerregistro guardado",
        "qr_codigo": qr_token,
        "qr_image_base64": f"data:image/png;base64,{img_str}"
    }

@app.post("/api/garita/ingreso-qr")
def ingreso_con_qr(data: QRCheckRequest, db=Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM prerregistros WHERE qr_codigo = %s AND utilizado = FALSE", (data.qr_codigo,))
    prerregistro = cursor.fetchone()
    
    if not prerregistro:
        raise HTTPException(status_code=400, detail="El código QR no es válido o ya fue utilizado anteriormente")
    
    if prerregistro['fecha_valida'] != date.today():
        raise HTTPException(status_code=400, detail="Este pase de ingreso QR ya expiró o aún no está vigente")
        
    cursor.execute("SELECT nombre_completo, correo FROM usuarios WHERE id = %s", (prerregistro['usuario_id'],))
    vecino = cursor.fetchone()
    
    cursor.execute("SELECT id FROM visitantes WHERE dpi_licencia = %s", (prerregistro['dpi_visitante'],))
    visitante = cursor.fetchone()
    if not visitante:
        cursor.execute("INSERT INTO visitantes (dpi_licencia, nombre) VALUES (%s, %s) RETURNING id", (prerregistro['dpi_visitante'], prerregistro['nombre_visitante']))
        visitante = cursor.fetchone()
        
    cursor.execute(
        "INSERT INTO visitas (visitante_id, usuario_id, placa_vehiculo, tipo_ingreso, agente_registro) VALUES (%s, %s, %s, 'prerregistro', %s)",
        (visitante['id'], prerregistro['usuario_id'], prerregistro['placa_vehiculo'], data.agente_nombre)
    )
    cursor.execute("UPDATE prerregistros SET utilizado = TRUE WHERE id = %s", (prerregistro['id'],))
    db.commit()
    
    print(f"\nCORREO ENVIADO A: {vecino['correo']} | Su visita prerregistrada ha cruzado la garita.")
    return {"status": "success", "message": "Código QR verificado con éxito. Ingreso autorizado."}

@app.get("/api/consultas/placa/{numero_placa}")
def consultar_placa(numero_placa: str, db=Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("""
        SELECT v.fecha_hora_entrada, u.vivienda, u.nombre_completo as vecino, vis.nombre as visitante
        FROM visitas v
        JOIN usuarios u ON v.usuario_id = u.id
        JOIN visitantes vis ON v.visitante_id = vis.id
        WHERE v.placa_vehiculo = %s
        ORDER BY v.fecha_hora_entrada DESC
    """, (numero_placa,))
    return cursor.fetchall()

@app.post("/api/garita/marcar-salida/{visita_id}")
def marcar_salida(visita_id: int, db=Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("UPDATE visitas SET fecha_hora_salida = CURRENT_TIMESTAMP WHERE id = %s AND fecha_hora_salida IS NULL RETURNING id", (visita_id,))
    res = cursor.fetchone()
    if not res:
        raise HTTPException(status_code=400, detail="Visita inválida o salida ya procesada")
    db.commit()
    return {"message": "Salida registrada con éxito"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)