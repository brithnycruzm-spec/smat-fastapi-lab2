from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Definimos la URL de la base de datos. SQLite creará el archivo smat.db automáticamente.
SQLALCHEMY_DATABASE_URL = "sqlite:///./smat.db"

# 2. Creamos el motor de conexión
# "check_same_thread": False es necesario solo para SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 3. Creamos la fábrica de sesiones (SessionLocal)
# Se encarga de gestionar las transacciones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Clase base para que nuestros modelos hereden de ella
Base = declarative_base()

# 5. Dependencia para obtener la base de datos en cada petición
# Esto asegura que la conexión se cierre siempre al terminar la consulta
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()