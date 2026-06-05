from pydantic import BaseModel, EmailStr
from datetime import date

class LoginRequest(BaseModel):
    username: str
    password: str

class VecinoRegister(BaseModel):
    username: str
    password: str
    nombre_completo: str
    correo: EmailStr
    vivienda: str

class VisitaNormalRequest(BaseModel):
    dpi_licencia: str
    nombre_visitante: str
    placa_vehiculo: str
    codigo_unico_vecino: str
    agente_nombre: str

class PrerregistroRequest(BaseModel):
    vecino_id: int
    nombre_visitante: str
    dpi_visitante: str
    placa_vehiculo: str
    fecha_valida: date

class QRCheckRequest(BaseModel):
    qr_codigo: str
    agente_nombre: str