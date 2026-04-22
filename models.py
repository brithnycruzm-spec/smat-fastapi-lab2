from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class EstacionDB(Base):
    __tablename__ = "estaciones"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    ubicacion = Column(String)

    # Relación: permite acceder a las lecturas desde el objeto estación
    # Ejemplo: mi_estacion.lecturas te dará una lista de sus mediciones
    lecturas = relationship("LecturaDB", back_populates="estacion")

class LecturaDB(Base):
    __tablename__ = "lecturas"

    id = Column(Integer, primary_key=True, index=True)
    valor = Column(Float)
    estacion_id = Column(Integer, ForeignKey("estaciones.id"))

    # Relación inversa: permite saber a qué estación pertenece una lectura
    # Ejemplo: mi_lectura.estacion.nombre te dará el nombre de la estación
    estacion = relationship("EstacionDB", back_populates="lecturas")