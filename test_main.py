from fastapi.testclient import TestClient
from main import app

# Creamos el cliente de pruebas usando la instancia de tu aplicación
client = TestClient(app)

def test_crear_estacion():
    # Definimos los datos que vamos a enviar
    payload = {
        "id": 1,
        "nombre": "Estación Rímac",
        "ubicacion": "Chosica"
    }
    
    # Realizamos la petición POST a la ruta correspondiente
    response = client.post("/estaciones/", json=payload)
    
    # Verificaciones (Assertions)
    assert response.status_code == 201
    assert response.json()["data"]["nombre"] == "Estación Rímac"

def test_registrar_lectura():
    # 1. Preparamos el escenario: Simulamos una lectura de sensor para la estación ID 1
    payload = {
        "estacion_id": 1,
        "valor": 12.5
    }
    
    # 2. Ejecutamos la acción: Enviamos una petición POST al endpoint /lecturas/
    response = client.post("/lecturas/", json=payload)
    
    # 3. Verificaciones (Assertions):
    # Comprobamos que el servidor responda que todo se creó correctamente (201 Created)
    assert response.status_code == 201
    
    # Comprobamos que el mensaje de confirmación sea el esperado
    assert response.json()["status"] == "Lectura recibida"

def test_riesgo_peligro():
    # 1. Preparación: Registramos una estación y una lectura crítica (> 20.0)
    # Usamos el volcán Misti como ejemplo de zona de monitoreo
    client.post("/estaciones/", json={"id": 10, "nombre": "Misti", "ubicacion": "Arequipa"})
    client.post("/lecturas/", json={"estacion_id": 10, "valor": 25.5})
    
    # 2. Ejecución: Consultamos el endpoint de riesgo para esa estación
    response = client.get("/estaciones/10/riesgo")
    
    # 3. Verificación: El código debe ser 200 y el nivel "PELIGRO"
    assert response.status_code == 200
    assert response.json()["nivel"] == "PELIGRO"

def test_estacion_no_encontrada():
    # Ejecución: Probamos con un ID que sabemos que no hemos creado (999)
    response = client.get("/estaciones/999/riesgo")
    
    # Verificación: FastAPI debe responder con error 404 (Not Found)
    assert response.status_code == 404
    assert response.json()["detail"] == "Estación no encontrada"

#RETO-------------------------------------------------------------------------------------------

def test_historial_y_promedio():
    # 1. Registro de estación 20
    client.post("/estaciones/", json={
        "id": 20, 
        "nombre": "Río Yauli", 
        "ubicacion": "La Oroya"
    })
    
    # 2. Registro de 3 lecturas: 10.0, 20.0, 30.0 (Promedio esperado = 20.0)
    client.post("/lecturas/", json={"estacion_id": 20, "valor": 10.0})
    client.post("/lecturas/", json={"estacion_id": 20, "valor": 20.0})
    client.post("/lecturas/", json={"estacion_id": 20, "valor": 30.0})
    
    # 3. Petición al nuevo endpoint de historial
    response = client.get("/estaciones/20/historial")
    
    # Verificaciones
    assert response.status_code == 200
    assert response.json()["conteo"] == 3
    assert response.json()["promedio"] == 20.0