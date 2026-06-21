# Changelog

## [Unreleased]

### Changed
- Refactor tools: funciones con @tool en el mismo archivo que auxiliares (sin wrappers separados) (06f8d5c)
- Eliminadas funciones `fetch_all_channels` y `fetch_all_feeds` (no funcionaban con @tool) (06f8d5c)
- Eliminado `email_tool_crew.py` (función movida a `email_tool.py`) (06f8d5c)
- Tests recortados de 40 a 18 (eliminados tests de funciones eliminadas y redundantes) (06f8d5c)
- `sources.yaml` mantiene las fuentes (usuario edita ahí) (06f8d5c)
- Añadido `requirements.txt` para instalación con pip (06f8d5c)
- Añadido `uv.lock` a `.gitignore` (06f8d5c)
- README.md reescrito como guía de puesta en marcha (06f8d5c)
- `.env.example` con sección OpenAI añadida (06f8d5c)
