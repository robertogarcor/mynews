# Mi News — AGENTS.md

## Especificación Técnica

Ver [`SPEC.md`](./SPEC.md) para detalles técnicos: arquitectura, stack, modelos, reglas de código.

## Propósito

Sistema multiagente CrewAI que extrae noticias de IA (YouTube + RSS), las procesa y entrega por correo electrónico. Proyecto agente-only, sin frontend.

## Visión del Pipeline

```
Fuentes (YouTube + RSS) → Extractor → Processor → Deliver → Email
```

## Agentes

### CrewAI (pipeline de noticias)

| Agente | Rol |
|--------|-----|
| `extractor` | Busca noticias de IA en YouTube y RSS |
| `processor` | Resume, filtra y agrupa las noticias |
| `deliver` | Envía el resumen por correo electrónico |

Definidos en `config/agents.yaml`, implementados en `crew.py`.

### OpenCode (codificación)

- **Invocación:** `opencode run '...'` para tareas puntuales, o TUI interactiva (`background=true, pty=true`) para trabajo iterativo.
- **Responsable de:** implementar, testear y refinar el código Python.
- **Skills:** `crewai`, `changelog-generator`, `github-committer`, `skill-creator` (en `.agents/skills/`)
- **Acceso a Engram:** Sí — puede consultar memoria persistente para contexto.

### Niobe (validación y orquestación)

- Supervisa el trabajo de OpenCode.
- Valida código, tests y resultados antes de aceptar una tarea.
- Puede spawnear subagentes (`delegate_task`) para investigación paralela o verificación.
- Acceso a Engram, sistema de archivos, terminal, herramientas web y navegador.

### Subagentes

Niobe puede crearlos cuando una tarea lo requiera:
- Investigar APIs/herramientas antes de implementar
- Verificar código en paralelo
- Ejecutar tests aislados
- Documentar cambios

## Protocolo de Tareas

### Flujo obligatorio

```
Definir → OpenCode implementa → Test → Niobe valida → Commit
```

### Reglas

1. Cada tarea debe tener tests
2. No se commitea hasta verificar que:
   - Tests pasan (`python -m pytest tests/ -q`)
   - La app ejecuta correctamente (`python main.py`)
3. Commits atómicos — uno por tarea completada y verificada
4. Código validado por Niobe antes de aceptar
5. Si falta contexto, consultar Engram mediante `mem_search` o `mem_context`


## Gestión de Tareas

Las tareas se registran en [`TASKS.md`](./TASKS.md). flujo:

1. Se crea una nueva tarea en `tasks.md` con estado `[ ]`
2. Se asigna y se codifica
3. Se testea — tests pasan
4. Niobe valida el resultado
5. Se commitea
6. Se marca la tarea como `[x]` con fecha de completado

### Formato

```markdown
1. [ ] Implementar extractor agent
2. [x] Inicializar repo — 2026-06-19
```

- `[ ]` = pendiente
- `[x]` = completado (con fecha)

## Changelog

El [`CHANGELOG.md`](./CHANGELOG.md) se genera automáticamente con la skill `changelog-generator`. Ejecutar `python .agents/skills/changelog-generator/scripts/update_changelog.py` después de cada commit.

Formato:
```
## [YYYY-MM-DD]
- Mensaje del commit (hash)
```

## Skills Disponibles

| Skill | Uso |
|-------|-----|
| `crewai` | Referencia para crear agents, tasks, crews, flows |
| `changelog-generator` | Changelogs automatizados |
| `github-committer` | Commits semánticos y Git/GitHub |
| `skill-creator` | Andamiaje de nuevos skills |

## Pendiente de Definir

- [ ] Remoto Git (cuando sea necesario)

