# Documentación del examen: vuelos

## Estructura de Directorios

```text
Gestion_Productos/
├── backend/
│   ├── routes/
│   │   ├── __init__.py
│   │   └── productos.py
│   ├── Dockerfile
│   ├── db.py
│   ├── main.py
│   ├── requirements.txt
│   └── validators.py
├── database/
│   ├── 01_schema.sql
│   └── 02_seed.sql
├── frontend/
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   └── app.js
│   ├── Dockerfile
│   └── index.html
├── postman/
│   └── Gestion_Productos_API.postman_collection.json
├── .env.example
├── docker-compose.yml
└── README.md
```

## Decisiones de Lógica y Estructura

La aplicación se desarrolló con un **Backend en Python (FastAPI)**, una base de datos relacional **MySQL 8.0** y un **Frontend en HTML5, CSS3 y JavaScript nativo**, que se comunican mediante peticiones HTTP con intercambio de datos en formato JSON. Los tres servicios se orquestan con Docker Compose:

- **Arquitectura por capas:** el navegador solo conoce el Frontend (puerto `8080`) y la API (puerto `3000`). Únicamente el Backend se conecta a MySQL, por lo que la base de datos nunca se expone directamente al cliente. Dentro de Docker, el Backend localiza la base por el nombre del servicio (`database`), no por una dirección IP.

### Docker

- Tres servicios definidos en `docker-compose.yml`: `database` (MySQL con `healthcheck`), `backend` (Python 3.12) y `frontend` (Nginx).
- El Backend espera a que MySQL esté saludable antes de iniciar.

## Comandos de Docker

Ejecútalos en la carpeta del proyecto, donde está `docker-compose.yml`:

```bash
# Construir y levantar por primera vez
docker compose up --build -d

# Encender de nuevo
docker compose up -d

# Aplicar cambios del archivo .env
docker compose up -d --force-recreate backend

# Detener (conserva los datos)
docker compose down

# Ver el estado y los registros
docker compose ps
docker compose logs backend

# Para decargar el docker compose
docker compose pull

# links de la imagen del bakend 
https://hub.docker.com/repository/r/lacalderon7/calderonluis-backend/general
# links de la imagen del frontend 
https://hub.docker.com/repository/r/lacalderon7/calderonluis-frontend/general


```

> **Cuidado:** `docker compose down -v` elimina el volumen y **borra todos los productos guardados**. Al volver a levantar el proyecto solo se cargan los 8 productos de ejemplo.

Una vez iniciado, los servicios están disponibles en:

| Servicio | Dirección |
|---|---|
| Aplicación web | http://localhost:8080 |
| API | http://localhost:3000/api/productos |
| Estado de la API | http://localhost:3000/api/health |

Para acceder desde otro dispositivo de la misma red, abre `http://TU_IP:8080` (obtén la IP con `ipconfig`). Si no abre, permite los puertos 8080 y 3000 en el firewall.

