# Mi News — AI News Pipeline

Sistema multiagente que extrae noticias de IA de YouTube y RSS, las procesa y envía por email.

> **Personalizable:** Aunque está configurado para noticias de IA, el pipeline 
> puede adaptarse a cualquier temática. Solo necesitas:
> - Cambiar canales/feeds en `sources.yaml`
> - Actualizar las referencias según las preferencias en `agents.yaml` y `tasks.yaml`

## 🚀 Puesta en marcha

### 1. Clonar el proyecto

```bash
cd <tu_directorio_de_trabajo>
git clone <URL_DEL_REPO> mynews    # o descomprime el zip
cd mynews
```

### 2. Crear entorno virtual

Con `uv` (recomendado):
```bash
uv sync
```

Con `pip` (alternativa):
```bash
python -m venv .venv
# Linux/Mac
source .venv/bin/activate
# Windows
.venv\Scripts\activate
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

Copia `sources.yaml.example` a `src/config/sources.yaml` y edita con tus canales:
```bash
cp sources.yaml.example src/config/sources.yaml
```

> **Nota:** Cada canal/feed añadido = una llamada HTTP. Más fuentes = más tiempo de ejecución.

### 5. Ejecutar

```bash
uv run python main.py      # si usas uv
python main.py             # si usas pip
```

## 🔧 Archivos de configuración

| Archivo | ¿Qué es? | ¿Editarlo? |
|---------|-----------|-------------|
| `.env` | Credenciales (API keys, SMTP) | ✅ Sí, obligatorio |
| `src/config/sources.yaml` | Canales YouTube y feeds RSS | ✅ Sí, tus fuentes |
| `src/config/agents.yaml` | Roles de los agentes | ⚠️ Avanzado |
| `src/config/tasks.yaml` | Definiciones de tareas | ⚠️ Avanzado |

## 🧪 Tests

```bash
uv run pytest tests/ -q      # con uv
python -m pytest tests/ -q   # con pip
```

## ⏰ Automatización (Cron)

Para ejecutar el pipeline periódicamente:

### Windows (Task Scheduler)
1. Abrir "Programador de Tareas"
2. Crear tarea básica
3. Acción: `python main.py`
4. Configurar triggers (ej: cada 3 días)

### Linux/Mac (crontab)
```bash
# Ejecutar cada 3 días a las 8:00 AM
0 8 */3 * * cd /ruta/a/mynews && python main.py
```
