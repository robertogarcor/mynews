# Mi News — Especificación Técnica

## Objetivo

Sistema multiagente que extrae noticias de Inteligencia Artificial de canales de YouTube y feeds RSS, las procesa (resume, filtra, agrupa) y entrega un resumen por correo electrónico.

## Arquitectura

- **Tipo:** Agente-only (sin UI web)
- **Lenguaje:** Python >=3.10, <3.14
- **Package Manager:** `uv`
- **Framework multiagente:** CrewAI v1.14.7+

## Pipeline de Agentes

1. **Extractor** → Busca noticias de IA en YouTube y RSS
2. **Processor** → Resume, filtra y agrupa las noticias extraídas
3. **Deliver** → Envía el resumen formateado por correo electrónico

Proceso secuencial: `extractor → processor → deliver`

## Fuentes de Datos

### Canales de YouTube (MVP)
Canales especializados en IA, convertidos a RSS:
- Two Minute Papers
- Matt Wolfe
- AI Explained
- The AI Grid

Formato de feed: `https://www.youtube.com/feeds/videos.xml?channel_id=<CHANNEL_ID>`

### Feeds RSS (MVP)
- **MarkTechPost** — `https://www.marktechpost.com/feed/`
- **Hugging Face Blog** — `https://huggingface.co/blog/feed.xml`

### APIs (fase posterior)
- NewsAPI (si es necesario añadir cobertura)

Añadir nuevas fuentes en `src/config/sources.yaml` (copiar de `sources.yaml.example`).

## Tema Central

**Inteligencia Artificial** con foco en:
- Nuevas herramientas y productos IA (modelos, frameworks, plataformas)
- Herramientas existentes con novedades (actualizaciones, features, cambios)
- Agentes y automatización (lanzamientos, herramientas, patrones, ecosistema agente)

Investigación y opiniones de expertos solo si son relevantes para estas áreas.

## Procesamiento

- Filtrado de ruido y duplicados
- Agrupación de noticias relacionadas
- Resumen ejecutivo (top 5-10 noticias)
- Formato newsletter para entrega

## Salida / Entrega

- **Canal:** Correo electrónico
- **Formato:** Lista de noticias con enlaces
  - Cada item: título + breve descripción + enlace a la fuente
  - Cabecera: fecha y agrupación por tipo (nueva herramienta / actualización / agente)
- **Frecuencia:** (pendiente — diario/semanal/bajo demanda)

## Reglas Técnicas

- Agentes CrewAI se definen en YAML (`agents.yaml`, `tasks.yaml`)
- No hay frontend — todo es CLI/agente-only
- Configuración sensible en `.env` (API keys, credenciales)
- Preferir soluciones simples sobre complejas

## Entorno de Desarrollo

- **Gestor de paquetes:** `uv` (`pyproject.toml` + `uv sync`)
- **Entorno virtual:** creado automáticamente por `uv sync`
- **Python:** `>=3.10, <3.14`
- **Ejecución:** `python main.py` (desde la raíz del proyecto)

## Modelos (LLM)

**Proveedor:** OpenRouter

Cada agente puede usar un modelo diferente según sus necesidades:

| Agente | Modelo sugerido | Razón |
|--------|-----------------|-------|
| `extractor` | Modelo rápido/barato | Búsqueda y extracción, no requiere razonamiento complejo |
| `processor` | Modelo potente | Resume, filtra y agrupa — necesita buen razonamiento |
| `deliver` | Modelo estándar | Formateo y entrega simple |

**Configuración:** Cada agente define su `llm` en `agents.yaml` con el formato de OpenRouter (`provider/model`).

**Variables de entorno:**
```
PROVIDER_API_KEY=sk-or-...
PROVIDER_BASE_URL=https://openrouter.ai/api/v1
PROVIDER_MODEL_EXTRACTOR=openrouter/model-name
PROVIDER_MODEL_PROCESSOR=openrouter/model-name
PROVIDER_MODEL_DELIVER=openrouter/model-name
```

## Logging y Robustez

- **Logging:** timestamps automáticos, configurable con `CREWAI_LOGGING_LEVEL`
- **Retry:** tenacity para YouTube (3 intentos) y email (2 intentos)
- **Timeouts:** configurables via env (`YOUTUBE_TIMEOUT`, `SMTP_TIMEOUT`)
- **Error handling:** excepciones controladas en cada tool, mensajes informativos

## Configuración

- **sources.yaml:** plantilla en `sources.yaml.example`, usuario copia a `src/config/sources.yaml`
- **Múltiples destinatarios:** `RECIPIENT_EMAIL=a@x.com,b@x.com` (separados por comas)
- **.env.example:** incluye todas las variables disponibles con valores por defecto

## Reglas de Codificación Python

- **No hardcodear** — toda configuración sensible va en `.env`
- **Separación de responsabilidades** — cada módulo/clase con un propósito único
- **Principios SOLID:**
  - **S** — Single Responsibility: cada función hace una sola cosa
  - **O** — Open/Closed: extender sin modificar lo existente
  - **L** — Liskov: subtipos sustituibles
  - **I** — Interface Segregation: interfaces pequeñas y específicas
  - **D** — Dependency Inversion: depender de abstracciones, no implementaciones
- **Desacoplar al máximo** — módulos independientes, bajo acoplamiento
- **MVP ahora** — producto mínimo viable; la web (con imágenes, etc.) es fase futura
