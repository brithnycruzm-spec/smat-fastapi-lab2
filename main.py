from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="SMAT API")

# Modelo de datos para la Estación
class Estacion(BaseModel):
    id: int
    nombre: str
    ubicacion: str

# Base de datos simulada en memoria (se borra al reiniciar el servidor)
db_estaciones = []

@app.post("/estaciones/", status_code=201)
async def crear_estacion(estacion: Estacion):
    """Crea una nueva estación y la guarda en la lista."""
    db_estaciones.append(estacion)
    return {"msj": "Estación creada", "data": estacion}

@app.get("/estaciones/", response_model=List[Estacion])
async def listar_estaciones():
    """Devuelve la lista completa de estaciones registradas."""
    return db_estaciones

# Definición del modelo para las lecturas de los sensores
class Lectura(BaseModel):
    estacion_id: int
    valor: float

# Base de datos simulada para almacenar las lecturas
db_lecturas = []

@app.post("/lecturas/", status_code=201)
async def registrar_lectura(lectura: Lectura):
    """
    Recibe una lectura de un sensor (estación_id y valor) 
    y la guarda en la lista db_lecturas.
    """
    db_lecturas.append(lectura)
    return {"status": "Lectura recibida"}
@app.get("/estaciones/{id}/riesgo")
async def obtener_riesgo(id: int):
    # 1. Validar existencia de la estación (Requisito 404)
    # Buscamos si existe alguna estación con el ID proporcionado
    estacion_existe = any(e.id == id for e in db_estaciones)
    
    if not estacion_existe:
        raise HTTPException(status_code=404, detail="Estación no encontrada")
    
    # 2. Filtrar lecturas de la estación
    # Creamos una lista con todas las lecturas que pertenezcan a este ID
    lecturas = [l for l in db_lecturas if l.estacion_id == id]
    
    if not lecturas:
        return {"id": id, "nivel": "SIN DATOS", "valor": 0}
    
    # 3. Evaluar última lectura (Motor de Reglas)
    # Tomamos el último elemento de la lista (el más reciente)
    ultima_lectura = lecturas[-1].valor
    
    if ultima_lectura > 20.0:
        nivel = "PELIGRO"
    elif ultima_lectura > 10.0:
        nivel = "ALERTA"
    else:
        nivel = "NORMAL"
    
    return {
        "id": id, 
        "valor": ultima_lectura, 
        "nivel": nivel
    }

#RETO---------------------------------------------------------------------
@app.get("/estaciones/{id}/historial")
async def obtener_historial(id: int):
    # PASO 1: Verificar si la estación existe en db_estaciones
    estacion_existe = any(e.id == id for e in db_estaciones)
    
    if not estacion_existe:
        raise HTTPException(status_code=404, detail="Estación no encontrada")
    
    # PASO 2: Filtrar las lecturas de db_lecturas que coincidan con el id
    lecturas_filtradas = [l.valor for l in db_lecturas if l.estacion_id == id]

    # PASO 3: Calcular el promedio
    if len(lecturas_filtradas) > 0:
        promedio = sum(lecturas_filtradas) / len(lecturas_filtradas)
    else:
        promedio = 0.0

    # PASO 4: Retornar el JSON (Asegúrate de que este 'return' tenga 4 espacios de sangría)
    return {
        "estacion_id": id,
        "lecturas": lecturas_filtradas,
        "conteo": len(lecturas_filtradas),
        "promedio": round(promedio, 2)
    }