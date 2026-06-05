`![Logo](frontend/logo.png)`

# Sistema de Control de Accesos - Residencial Las Flores

Este es un sistema web modularizado y automatizado para el control de visitas, registro de vehículos y auditoría residencial en garitas tecnológicas. El proyecto cumple con todos los requerimientos solicitados para la entrega final.

## Características Principales
- **Autenticación por Roles:** Interfaces protegidas para Administrador, Agente de Garita y Vecino Propietario.
- **Doble Flujo de Ingreso:** Soporte para ingresos manuales inmediatos e ingresos rápidos mediante **códigos QR reales generados en Base64**.
- **Identidad Visual:** Interfaz adaptada a la paleta de colores corporativa `#59468f` con logotipo y espacio optimizado.
- **Persistencia de Datos:** Conexión completa y manejo de transacciones en PostgreSQL.
- **Acciones Rápidas:** Botones agregados para limpieza de formularios y actualización síncrona de datos en la bitácora.

---

## Estructura del Repositorio
- `backend/`: Código de la API REST construido con Python y FastAPI.
- `frontend/`: Interfaz de usuario interactiva (HTML5, JavaScript asíncrono y Tailwind CSS).
- `documentacion/`: Carpeta que contiene el **Manual de Usuario** y **Manual Técnico** detallados en formato PDF.

---

## Instrucciones de Instalación y Ejecución

Para ejecutar el proyecto localmente, siga estos pasos:

### 1. Requisitos Previos
Es necesario contar con:
- Python 3.10 o superior.
- PostgreSQL 14 o superior.
- Navegador web actualizado.

### 2. Instalación de Dependencia
Ejecute el siguiente comando en su terminal para instalar las librerías de Python necesarias:
Bash
pip install fastapi uvicorn pydantic psycopg2-binary qrcode pillow

### 3. Configuración de Base de Datos
Cree una base de datos en PostgreSQL llamada garita__db.

Ejecute los scripts SQL de creación de tablas detallados en el Manual Técnico.

En el archivo backend/database.py, actualice la línea de conexión con sus credenciales locales:password="SU_CONTRASEÑA_DE_POSTGRES"

### 4. Ejecución
Iniciar el Backend:
Navegue a la carpeta del servidor y arranque el servicio:

Bash
cd backend
python main.py
El servicio estará disponible en http://127.0.0.1:8000

Abrir el Frontend:
Simplemente abra el archivo frontend/index.html en su navegador.