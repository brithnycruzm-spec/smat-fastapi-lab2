from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
import models
from database import engine, get_db

# Crear tablas en smat.db
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="SMAT API Persistente")

# --- ESQUEMAS (Pydantic) ---
class EstacionCreate(BaseModel):
    id: int
    nombre: str
    ubicacion: str

class LecturaCreate(BaseModel):
    estacion_id: int
    valor: float

# --- ENDPOINTS ---

@app.post("/estaciones/", status_code=201)
def crear_estacion(estacion: EstacionCreate, db: Session = Depends(get_db)):
    nueva_estacion = models.EstacionDB(id=estacion.id, nombre=estacion.nombre, ubicacion=estacion.ubicacion)
    db.add(nueva_estacion)
    db.commit()
    db.refresh(nueva_estacion)
    return {"msj": "Estación guardada en DB", "data": nueva_estacion}

@app.get("/estaciones/")
def listar_estaciones(db: Session = Depends(get_db)):
    return db.query(models.EstacionDB).all()

@app.post("/lecturas/", status_code=201)
def registrar_lectura(lectura: LecturaCreate, db: Session = Depends(get_db)):
    estacion = db.query(models.EstacionDB).filter(models.EstacionDB.id == lectura.estacion_id).first()
    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no existe")
    
    nueva_lectura = models.LecturaDB(valor=lectura.valor, estacion_id=lectura.estacion_id)
    db.add(nueva_lectura)
    db.commit()
    return {"status": "Lectura registrada", "valor": lectura.valor}

@app.get("/estaciones/{id}/riesgo")
def obtener_riesgo(id: int, db: Session = Depends(get_db)):
    estacion = db.query(models.EstacionDB).filter(models.EstacionDB.id == id).first()
    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no encontrada")
    
    # Obtenemos la última lectura usando la relación de SQLAlchemy
    # .lecturas viene definido en models.py
    if not estacion.lecturas:
        return {"id": id, "nivel": "SIN DATOS", "valor": 0}
    
    ultima_lectura = estacion.lecturas[-1].valor
    
    if ultima_lectura > 20.0: nivel = "PELIGRO"
    elif ultima_lectura > 10.0: nivel = "ALERTA"
    else: nivel = "NORMAL"
    
    return {"id": id, "valor": ultima_lectura, "nivel": nivel}

#@app.get("/estaciones/{id}/historial")
#def obtener_historial(id: int, db: Session = Depends(get_db)):
   # estacion = db.query(models.EstacionDB).filter(models.EstacionDB.id == id).first()
   # if not estacion:
    #    raise HTTPException(status_code=404, detail="Estación no encontrada")
    
    # Extraemos solo los valores numéricos de las lecturas
   # valores = [l.valor for l in estacion.lecturas]
   # promedio = sum(valores) / len(valores) if valores else 0
    
    #return {
    #    "estacion_id": id,
   #     "lecturas": valores,
   #     "conteo": len(valores),
  #      "promedio": round(promedio, 2)
 #   }

 @app.get("/estaciones/{id}/historial")
def obtener_historial(id: int, db: Session = Depends(get_db)):
    # 1. Verificamos si la estación existe primero
    estacion = db.query(models.EstacionDB).filter(models.EstacionDB.id == id).first()
    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no encontrada")

    # 2. IMPLEMENTACIÓN SQL (Lo que pide tu imagen):
    # Consultamos todas las lecturas filtrando por el ID de la estación
    lecturas_db = db.query(models.LecturaDB).filter(models.LecturaDB.estacion_id == id).all()

    # 3. Procesamos los datos para la respuesta
    valores = [l.valor for l in lecturas_db]
    promedio = sum(valores) / len(valores) if valores else 0

    return {
        "estacion_id": id,
        "nombre": estacion.nombre,
        "lecturas": valores,
        "conteo": len(valores),
        "promedio": round(promedio, 2)
    }