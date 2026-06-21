# Changelog

## [Unreleased]

### Changed
- Refactor tools: funciones con @tool en el mismo archivo que auxiliares (sin wrappers separados)
- Eliminadas funciones `fetch_all_channels` y `fetch_all_feeds` (no funcionaban con @tool)
- Eliminado `email_tool_crew.py` (función movida a `email_tool.py`)
- Tests recortados de 40 a 18 (eliminados tests de funciones eliminadas y redundantes)
- `sources.yaml` mantiene las fuentes (usuario edita ahí)
- Añadido `requirements.txt` para instalación con pip
- Añadido `uv.lock` a `.gitignore`
- README.md reescrito como guía de puesta en marcha
- `.env.example` con sección OpenAI añadida
