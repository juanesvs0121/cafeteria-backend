from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel
from typing import Optional
from database import get_connection

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def crear_tablas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id        SERIAL PRIMARY KEY,
            fecha     DATE DEFAULT CURRENT_DATE,
            total     NUMERIC(10,2) NOT NULL,
            nota      VARCHAR(200)
        );
        CREATE TABLE IF NOT EXISTS compras (
            id          SERIAL PRIMARY KEY,
            fecha       DATE DEFAULT CURRENT_DATE,
            total       NUMERIC(10,2) NOT NULL,
            proveedor   VARCHAR(100),
            nota        VARCHAR(200)
        );
        CREATE TABLE IF NOT EXISTS deudas (
            id      SERIAL PRIMARY KEY,
            fecha   DATE DEFAULT CURRENT_DATE,
            nombre  VARCHAR(100) NOT NULL,
            valor   NUMERIC(10,2) NOT NULL,
            nota    VARCHAR(200),
            pagado  BOOLEAN DEFAULT FALSE
        );
    """)
    conn.commit()
    cursor.close()
    conn.close()

crear_tablas()

# ── Modelos ──────────────────────────────────────────

class Venta(BaseModel):
    total: float
    nota: Optional[str] = None

class Compra(BaseModel):
    total: float
    proveedor: Optional[str] = None
    nota: Optional[str] = None

class Deuda(BaseModel):
    nombre: str
    valor: float
    nota: Optional[str] = None

# ── Ventas ───────────────────────────────────────────

@app.get("/ventas")
def listar_ventas():
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM ventas ORDER BY fecha DESC, id DESC")
    resultado = cursor.fetchall()
    cursor.close()
    conn.close()
    return resultado

@app.post("/ventas")
def crear_venta(venta: Venta):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        INSERT INTO ventas (total, nota) VALUES (%s, %s) RETURNING *
    """, (venta.total, venta.nota))
    nueva = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return nueva

@app.delete("/ventas/{id}")
def eliminar_venta(id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ventas WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"ok": True}

# ── Compras ──────────────────────────────────────────

@app.get("/compras")
def listar_compras():
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM compras ORDER BY fecha DESC, id DESC")
    resultado = cursor.fetchall()
    cursor.close()
    conn.close()
    return resultado

@app.post("/compras")
def crear_compra(compra: Compra):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        INSERT INTO compras (total, proveedor, nota) VALUES (%s, %s, %s) RETURNING *
    """, (compra.total, compra.proveedor, compra.nota))
    nueva = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return nueva

@app.delete("/compras/{id}")
def eliminar_compra(id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM compras WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"ok": True}

# ── Deudas ───────────────────────────────────────────

@app.get("/deudas")
def listar_deudas():
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM deudas ORDER BY pagado ASC, fecha DESC")
    resultado = cursor.fetchall()
    cursor.close()
    conn.close()
    return resultado

@app.post("/deudas")
def crear_deuda(deuda: Deuda):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        INSERT INTO deudas (nombre, valor, nota) VALUES (%s, %s, %s) RETURNING *
    """, (deuda.nombre, deuda.valor, deuda.nota))
    nueva = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return nueva

@app.patch("/deudas/{id}/pagado")
def marcar_pagado(id: int):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        UPDATE deudas SET pagado = NOT pagado WHERE id = %s RETURNING *
    """, (id,))
    actualizada = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return actualizada

@app.delete("/deudas/{id}")
def eliminar_deuda(id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM deudas WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"ok": True}

# ── Resumen ──────────────────────────────────────────

@app.get("/resumen")
def resumen():
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        SELECT
            (SELECT COALESCE(SUM(total), 0) FROM ventas WHERE fecha = CURRENT_DATE) as ventas_hoy,
            (SELECT COUNT(*) FROM ventas WHERE fecha = CURRENT_DATE) as num_ventas_hoy,
            (SELECT COALESCE(SUM(total), 0) FROM compras WHERE fecha = CURRENT_DATE) as compras_hoy,
            (SELECT COALESCE(SUM(valor), 0) FROM deudas WHERE pagado = FALSE) as total_deudas
    """)
    resultado = cursor.fetchone()
    cursor.close()
    conn.close()
    return resultado
@app.delete("/reiniciar-dia")
def reiniciar_dia():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ventas")
    cursor.execute("DELETE FROM compras")
    conn.commit()
    cursor.close()
    conn.close()
    return {"ok": True}