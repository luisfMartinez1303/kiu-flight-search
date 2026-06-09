# prueba-kiu — Servicio de búsqueda de journeys de vuelo

Servicio REST construido con FastAPI que busca journeys de vuelo (1 o 2 segmentos) consumiendo una API upstream de eventos de vuelo.

## Reglas de negocio

- Máximo 2 segmentos por journey.
- Duración total máxima: 24 horas (desde la salida del primer vuelo hasta la llegada del último).
- Tiempo de conexión entre segmentos: entre 0 y 4 horas (inclusive).
- El filtro de fecha aplica sobre la fecha UTC de salida del **primer** vuelo.

---

## Requisitos

- Python 3.11+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (gestor de paquetes)
- Docker y Docker Compose (opcional, para levantar con contenedores)

---

## Instalación local

```bash
  cp .env.example .env        # copiar plantilla de variables de entorno
  uv venv                     # crear entorno virtual
  source .venv/bin/activate
  uv pip install -e ".[dev]"  # instalar dependencias de desarrollo
```

---

## Levantar sin Docker

Primero levantá el servidor mock (simula la API upstream de eventos):

```bash
  uvicorn mock_server:app --port 8001
```

Luego, en otra terminal, levantá el servicio principal:

```bash
  uvicorn app.main:app --reload
```

- API principal: `http://localhost:8000`
- Mock upstream: `http://localhost:8001`

---

## Levantar con Docker

```bash
  docker compose up --build
```

Esto levanta dos contenedores:
- `mock` en el puerto `8001` — simula la API upstream de eventos de vuelo.
- `app` en el puerto `8000` — el servicio de búsqueda de journeys.

Para detenerlos:

```bash
  docker compose down
```

---

## Probar el endpoint

### Documentación interactiva (Swagger UI)

Abrí en el navegador:

```
http://localhost:8000/docs
```

Desde ahí podés ejecutar consultas directamente sin necesidad de `curl`.

### Ejemplos con curl

**Buscar journeys BUE → MAD el 12 de septiembre de 2024:**

```bash
  curl "http://localhost:8000/journeys/search?date=2024-09-12&from=BUE&to=MAD"
```

Respuesta esperada (2 journeys: 1 directo + 1 con escala en SCL):

```json
[
  {
    "connections": 1,
    "path": [
      {
        "flight_number": "IB100",
        "from": "BUE",
        "to": "MAD",
        "departure_time": "2024-09-12 12:00",
        "arrival_time": "2024-09-13 00:00"
      }
    ]
  },
  {
    "connections": 2,
    "path": [
      {
        "flight_number": "IB300",
        "from": "BUE",
        "to": "SCL",
        "departure_time": "2024-09-12 08:00",
        "arrival_time": "2024-09-12 11:00"
      },
      {
        "flight_number": "IB400",
        "from": "SCL",
        "to": "MAD",
        "departure_time": "2024-09-12 13:00",
        "arrival_time": "2024-09-13 02:00"
      }
    ]
  }
]
```

**Sin resultados (ruta inexistente):**

```bash
  curl "http://localhost:8000/journeys/search?date=2024-09-12&from=NYC&to=SYD"
```

```json
[]
```

**Parámetros inválidos (código de ciudad incorrecto):**

```bash
  curl "http://localhost:8000/journeys/search?date=2024-09-12&from=bu&to=MAD"
```

```json
{"detail": [{"type": "string_pattern_mismatch", ...}]}
```
HTTP 422.

**Health check:**

```bash
curl "http://localhost:8000/health"
```

```json
{"status": "ok"}
```

---

## Ejecutar tests

```bash
 pytest
```

Los tests corren sin necesidad de levantar el servidor ni el mock. El cliente HTTP se reemplaza por un mock en memoria.

---

## Variables de entorno

| Variable | Default | Descripción |
|---|---|---|
| `EVENTS_API_URL` | `http://localhost:8001` | URL base de la API upstream de eventos |
| `HTTP_TIMEOUT_SECONDS` | `5.0` | Timeout del cliente HTTP en segundos |
| `CACHE_TTL_SECONDS` | `60` | TTL del caché en memoria (segundos) |
| `LOG_LEVEL` | `INFO` | Nivel de logging (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

---

## Estructura del proyecto

```
app/
  api/          Routers de FastAPI (endpoints)
  schemas/      Modelos Pydantic de entrada/salida
  domain/       Entidades, reglas de negocio, puertos (interfaces)
  services/     Casos de uso y clientes externos
  cache/        Caché en memoria con TTL
  config/       Settings y configuración de logging
  main.py       Entrypoint de la aplicación
mock_server.py  Servidor mock del upstream (puerto 8001)
tests/
  unit/         Tests del algoritmo de búsqueda
  integration/  Tests del endpoint HTTP
```

---

## Decisiones técnicas

- **Separación `candidates` / `index`**: `candidates` filtra los primeros tramos por origen y fecha; `index` indexa todos los eventos por ciudad de salida para buscar conexiones eficientemente sin re-filtrar por fecha (el segundo tramo puede cruzar medianoche).
- **`connections` = cantidad de segmentos**: un vuelo directo tiene `connections=1`, un vuelo con escala tiene `connections=2`. Coincide con el ejemplo del enunciado.
- **Filtro de fecha solo en el primer tramo**: la fecha del segundo vuelo queda acotada implícitamente por las reglas de conexión (espera ≤ 4h, duración total ≤ 24h).
- **Mock independiente**: `mock_server.py` corre en un proceso separado para no contaminar el código de producción. En Docker se levanta como servicio dedicado.
- **Sin base de datos**: los eventos se obtienen en cada request desde el upstream. El campo `CACHE_TTL_SECONDS` está preparado para una capa de caché en memoria.
