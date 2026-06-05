import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import HTTPException

def get_db():
    try:
        conn = psycopg2.connect(
            dbname="garita__db",
            user="postgres",
            password="Shel071004",
            host="localhost",
            port="1070",
            cursor_factory=RealDictCursor
        )
        yield conn
    except Exception as e:
        print(f"Error crítico de conexión a la base de datos: {e}")
        raise HTTPException(status_code=500, detail="No se pudo conectar a la base de datos")
    finally:
        if 'conn' in locals():
            conn.close()