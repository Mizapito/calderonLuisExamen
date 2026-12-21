from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import mysql.connector
from db import get_connection
from validators import VueloCreate, VueloUpdate

router = APIRouter(prefix="/api")

def serializar_vuelo(row: dict) -> dict:
    if row.get("fecha_salida"):
        row["fecha_salida"] = row["fecha_salida"].isoformat()
    if row.get("fecha_llegada"):
        row["fecha_llegada"] = row["fecha_llegada"].isoformat()
    if row.get("creado_en"):
        row["creado_en"] = row["creado_en"].isoformat()
    if row.get("precio_base") is not None:
        row["precio_base"] = float(row["precio_base"])
    return row

@router.get("/estadisticas")
def obtener_estadisticas():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(estado = 'programado') AS programados,
                SUM(estado = 'en_vuelo') AS en_vuelo,
                SUM(estado = 'aterrizado') AS aterrizados,
                SUM(estado = 'cancelado') AS cancelados,
                COALESCE(ROUND(AVG(precio_base), 2), 0) AS precio_promedio,
                COALESCE(SUM(capacidad), 0) AS capacidad_total
            FROM vuelos
        """)
        data = cursor.fetchone()
        return {
            "total": int(data["total"] or 0),
            "programados": int(data["programados"] or 0),
            "en_vuelo": int(data["en_vuelo"] or 0),
            "aterrizados": int(data["aterrizados"] or 0),
            "cancelados": int(data["cancelados"] or 0),
            "precio_promedio": float(data["precio_promedio"] or 0),
            "capacidad_total": int(data["capacidad_total"] or 0),
        }
    finally:
        cursor.close()
        conn.close()

@router.get("/vuelos")
def listar_vuelos(
    origen: Optional[str] = Query(None),
    destino: Optional[str] = Query(None),
    estado: Optional[str] = Query(None),
    fecha_desde: Optional[str] = Query(None),
    fecha_hasta: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        where = []
        params = []

        if origen:
            where.append("origen = %s")
            params.append(origen.strip().upper())
        if destino:
            where.append("destino = %s")
            params.append(destino.strip().upper())
        if estado:
            where.append("estado = %s")
            params.append(estado.strip())
        if fecha_desde:
            where.append("DATE(fecha_salida) >= %s")
            params.append(fecha_desde)
        if fecha_hasta:
            where.append("DATE(fecha_salida) <= %s")
            params.append(fecha_hasta)

        where_sql = f"WHERE {' AND '.join(where)}" if where else ""

        cursor.execute(f"SELECT COUNT(*) AS total FROM vuelos {where_sql}", tuple(params))
        total = cursor.fetchone()["total"]

        offset = (page - 1) * limit
        sql = f"""
            SELECT * FROM vuelos
            {where_sql}
            ORDER BY fecha_salida ASC
            LIMIT %s OFFSET %s
        """
        cursor.execute(sql, tuple(params + [limit, offset]))
        rows = [serializar_vuelo(r) for r in cursor.fetchall()]

        return {
            "data": rows,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "total_pages": max(1, (total + limit - 1) // limit),
            },
        }
    finally:
        cursor.close()
        conn.close()

@router.get("/vuelos/{vuelo_id}")
def obtener_vuelo(vuelo_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM vuelos WHERE id = %s", (vuelo_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Vuelo no encontrado.")
        return serializar_vuelo(row)
    finally:
        cursor.close()
        conn.close()

@router.post("/vuelos", status_code=201)
def crear_vuelo(vuelo: VueloCreate):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            INSERT INTO vuelos (
                numero_vuelo, aerolinea, origen, destino,
                fecha_salida, fecha_llegada, estado, capacidad, precio_base
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            vuelo.numero_vuelo, vuelo.aerolinea, vuelo.origen, vuelo.destino,
            vuelo.fecha_salida, vuelo.fecha_llegada, vuelo.estado,
            vuelo.capacidad, vuelo.precio_base
        ))
        conn.commit()
        nuevo_id = cursor.lastrowid
        cursor.execute("SELECT * FROM vuelos WHERE id = %s", (nuevo_id,))
        return serializar_vuelo(cursor.fetchone())
    except mysql.connector.IntegrityError as e:
        conn.rollback()
        if e.errno == 1062:
            raise HTTPException(status_code=409, detail=f"El número de vuelo {vuelo.numero_vuelo} ya existe.")
        raise HTTPException(status_code=400, detail="Error de integridad en los datos.")
    finally:
        cursor.close()
        conn.close()

@router.put("/vuelos/{vuelo_id}")
def actualizar_vuelo(vuelo_id: int, vuelo: VueloUpdate):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM vuelos WHERE id = %s", (vuelo_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Vuelo no encontrado.")

        cursor.execute("""
            UPDATE vuelos SET
                numero_vuelo = %s,
                aerolinea = %s,
                origen = %s,
                destino = %s,
                fecha_salida = %s,
                fecha_llegada = %s,
                estado = %s,
                capacidad = %s,
                precio_base = %s
            WHERE id = %s
        """, (
            vuelo.numero_vuelo, vuelo.aerolinea, vuelo.origen, vuelo.destino,
            vuelo.fecha_salida, vuelo.fecha_llegada, vuelo.estado,
            vuelo.capacidad, vuelo.precio_base, vuelo_id
        ))
        conn.commit()
        cursor.execute("SELECT * FROM vuelos WHERE id = %s", (vuelo_id,))
        return serializar_vuelo(cursor.fetchone())
    except mysql.connector.IntegrityError as e:
        conn.rollback()
        if e.errno == 1062:
            raise HTTPException(status_code=409, detail=f"El número de vuelo {vuelo.numero_vuelo} ya existe.")
        raise HTTPException(status_code=400, detail="Error de integridad en los datos.")
    finally:
        cursor.close()
        conn.close()

@router.delete("/vuelos/{vuelo_id}")
def eliminar_vuelo(vuelo_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM vuelos WHERE id = %s", (vuelo_id,))
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Vuelo no encontrado.")
        return {"message": "Vuelo eliminado correctamente."}
    finally:
        cursor.close()
        conn.close()