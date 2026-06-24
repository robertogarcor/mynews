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

Definidos en `src/config/agents.yaml`, implementados en `crew.py`.

### Agente (codificación, validación y orquestación)

- **Responsable de:** implementar, testear y refinar el código Python.
- **Skills:** `crewai`, `changelog-generator`, `github-committer`, `skill-creator` (en `.agents/skills/`)
- Valida código, tests y resultados antes de aceptar una tarea.
- Puede spawnear subagentes (`delegate_task`) para investigación paralela o verificación.

### Subagentes

El agente puede crear subagentes para tareas que requieran:
- Investigación paralela
- Verificación de código
- Ejecución de tests aislados
- Documentación de cambios

Referencias:
- [Agents — OpenCode Docs](https://opencode.ai/docs/es/agents/)
- [Skills — OpenCode Docs](https://opencode.ai/docs/skills/)

## Protocolo de Tareas

### Flujo obligatorio

```
Definir → Agente implementa → Test → Agente valida → Commit
```

### Reglas

1. Cada tarea debe tener tests
2. No se commitea hasta verificar que:
   - Tests pasan (`python -m pytest tests/ -q`)
   - La app ejecuta correctamente (`python main.py`)
3. Commits atómicos — uno por tarea completada y verificada
4. Código validado por el agente antes de aceptar
5. Si falta contexto, consultar Engram mediante `mem_search` o `mem_context`


## Gestión de Tareas

Las tareas se registran en [`TASKS.md`](./TASKS.md). flujo:

1. Se crea una nueva tarea en `TASKS.md` con estado `[ ]`
2. Se asigna y se codifica
3. Se testea — tests pasan
4. El agente valida el resultado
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

