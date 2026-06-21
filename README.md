# Mi News — AI News Pipeline

Sistema multiagente que extrae noticias de IA de YouTube y RSS, las procesa y envía por email.

## 🚀 Puesta en marcha

### 1. Clonar el proyecto

```bash
cd /home/hermes/workspace
git clone <URL_DEL_REPO> mynews    # o descomprime el zip
cd mynews
```

### 2. Crear entorno virtual

Con `uv` (recomendado):
```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```

Con `pip` (alternativa):
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configurar credenciales

Copia `.env.example` a `.env` y rellena TODOS los valores:
```bash
cp .env.example .env
```
Abre `.env` con un editor de texto y completa:
- **Proveedor LLM**: API key y modelos (OpenRouter, Gemini, etc.)
- **SMTP**: tu email Gmail y App Password, email del destinatario

Consulta las instrucciones dentro de `.env.example` para cada campo.

### 4. Configurar fuentes de noticias

Edita `src/mynews/config/sources.yaml` con los canales y feeds que quieras monitorizar. El archivo tiene instrucciones dentro.

> **Nota:** Cada canal/feed añadido = una llamada HTTP. Más fuentes = más tiempo de ejecución.

### 5. Ejecutar

```bash
uv run python -m mynews.main    # si usas uv
python -m mynews.main           # si usas pip
```

## 📁 Estructura del proyecto

```
mynews/
├── .env                  # Credenciales (NO compartir)
├── .env.example          # Plantilla de credenciales
├── requirements.txt      # Dependencias Python (para pip)
├── pyproject.toml        # Dependencias y config (para uv)
├── README.md             # Este archivo
├── AGENTS.md             # Protocolo para agentes de código
├── SPEC.md               # Especificación técnica
├── CHANGELOG.md          # Historial de cambios
├── TASKS.md              # Tareas pendientes/completadas
│
├── src/mynews/
│   ├── main.py           # Entry point
│   ├── crew.py           # Agentes CrewAI
│   └── tools/
│       ├── youtube_tool.py
│       ├── rss_tool.py
│       └── email_tool.py
│
├── src/mynews/config/
│   ├── agents.yaml       # Roles y configuración de agentes
│   ├── tasks.yaml        # Definición de tareas
│   └── sources.yaml      # ⭐ CANALES Y FEEDS (editar aquí)
│
└── tests/                # Tests unitarios
```

## 🔧 Archivos de configuración

| Archivo | ¿Qué es? | ¿Editarlo? |
|---------|-----------|-------------|
| `.env` | Credenciales (API keys, SMTP) | ✅ Sí, obligatorio |
| `sources.yaml` | Canales YouTube y feeds RSS | ✅ Sí, tus fuentes |
| `agents.yaml` | Roles de los agentes | ⚠️ Avanzado |
| `tasks.yaml` | Definiciones de tareas | ⚠️ Avanzado |

## 🧪 Tests

```bash
uv run pytest tests/ -q      # con uv
python -m pytest tests/ -q   # con pip
```
