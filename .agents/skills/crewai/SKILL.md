---
name: mynews-crewai
description: "CrewAI multi-agent pipeline for Mi News — AI news extraction, processing, and email delivery"
version: 0.1.0
author: Roberto / Niobe
tags: [crewai, multi-agent, news, ai, pipeline]
---

# Mi News — CrewAI Skill

Sistema multiagente con CrewAI para extraer noticias de IA, procesarlas y entregarlas por correo.

## Objetivo del Proyecto

Pipeline de 3 agentes orquestados por CrewAI:

1. **Extractor** → Extrae noticias de canales de YouTube y RSS sobre IA
2. **Processor** → Filtra, resume y agrupa las noticias extraídas
3. **Deliver** → Envía el resumen procesado por correo electrónico

## Estructura del Proyecto

```
mynews/
├── .agents/
│   └── skills/
│       ├── mynews-crewai/     # Este skill
│       ├── changelog-generator/
│       ├── github-committer/
│       └── skill-creator/
├── src/
│   └── mynews/
│       ├── __init__.py
│       ├── main.py            # Entry point
│       ├── crew.py            # CrewBase class
│       ├── config/
│       │   ├── agents.yaml    # Definiciones de agentes
│       │   └── tasks.yaml     # Definiciones de tareas
│       └── tools/
│           ├── __init__.py
│           ├── youtube_tool.py
│           ├── rss_tool.py
│           └── email_tool.py
├── .env                       # API keys (OPENAI_MODEL_NAME, etc.)
├── pyproject.toml
└── AGENTS.md
```

## Framework: CrewAI

- **Versión:** v1.14.7+
- **Python:** >=3.10, <3.14
- **Package manager:** `uv`
- **Instalación:** `uv tool install crewai`

## Patrón de Uso

### Crear proyecto CrewAI

```bash
crewai create crew mynews
cd mynews
```

### Definir Agentes (YAML)

```yaml
# src/mynews/config/agents.yaml
extractor:
  role: >
    AI News Extractor Specialist
  goal: >
    Extract the latest AI news from YouTube channels and RSS feeds
  backstory: >
    You are an expert at finding and extracting AI-related news content
    from various online sources. You know how to query YouTube for recent
    video content and parse RSS feeds for breaking news.

processor:
  role: >
    AI News Analyst and Summarizer
  goal: >
    Process extracted AI news into a concise, well-organized summary
  backstory: >
    You are a skilled analyst who takes raw news data and produces
    clear, informative summaries. You filter out noise, group related
    stories, and highlight the most important developments.

deliver:
  role: >
    Email Newsletter Delivery Agent
  goal: >
    Send the processed AI news summary via email
  backstory: >
    You handle the final delivery of news summaries via email,
    ensuring proper formatting and timely delivery.
```

### Definir Tareas (YAML)

```yaml
# src/mynews/config/tasks.yaml
extract_task:
  description: >
    Search YouTube channels and RSS feeds for the latest AI news
    from the past 24 hours. Focus on major AI developments,
    product launches, research papers, and industry news.
  expected_output: >
    A structured list of news items with title, source, URL,
    date, and brief description.
  agent: extractor
  output_file: output/raw_news.json

process_task:
  description: >
    Take the extracted news data and create a concise summary.
    Group related stories, remove duplicates, and highlight
    the top 5 most important AI news items.
  expected_output: >
    A markdown-formatted AI news newsletter with clear sections,
    headlines, and brief summaries for each story.
  agent: processor
  output_file: output/news_summary.md

deliver_task:
  description: >
    Send the AI news summary via email to the configured recipient.
    Format the email with a proper subject line and clean HTML.
  expected_output: >
    Confirmation that the email was sent successfully.
  agent: deliver
```

### Implementar Crew (Python)

```python
# src/mynews/crew.py
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

@CrewBase
class MiNewsCrew:
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def extractor(self) -> Agent:
        return Agent(
            config=self.agents_config["extractor"],
            verbose=True,
        )

    @agent
    def processor(self) -> Agent:
        return Agent(
            config=self.agents_config["processor"],
            verbose=True,
        )

    @agent
    def deliver(self) -> Agent:
        return Agent(
            config=self.agents_config["deliver"],
            verbose=True,
        )

    @task
    def extract_task(self) -> Task:
        return Task(config=self.tasks_config["extract_task"])

    @task
    def process_task(self) -> Task:
        return Task(config=self.tasks_config["process_task"])

    @task
    def deliver_task(self) -> Task:
        return Task(config=self.tasks_config["deliver_task"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
```

### Entry Point

```python
# src/mynews/main.py
from mynews.crew import MiNewsCrew

def main():
    crew = MiNewsCrew().crew()
    result = crew.kickoff()
    print(result.raw)

if __name__ == "__main__":
    main"
```

### Ejecutar

```bash
cd src/mynews
crewai install
crewai run
```

## Herramientas Recomendadas (crewai_tools)

```python
from crewai_tools import (
    SerperDevTool,          # Búsqueda web
    WebsiteSearchTool,      # Scraping de sitios
    YoutubeVideoSearchTool, # Búsqueda en YouTube
)
```

## Configuración (pyproject.toml)

```toml
[project]
name = "mynews"
version = "0.1.0"
requires-python = ">=3.10,<3.14"
dependencies = [
    "crewai>=0.102.0",
    "crewai-tools>=0.1.0",
]

[tool.crewai]
type = "crew"
```

## Variables de Entorno (.env)

```
OPENAI_MODEL_NAME=gpt-4
# Para búsqueda web:
SERPER_API_KEY=tu_api_key
# Para email:
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=tu@email.com
EMAIL_PASS=tu_app_password
RECIPIENT_EMAIL=destino@email.com
```

## Reglas del Proyecto

1. Los agentes se definen en YAML, no en código
2. El proceso es secuencial: extraer → procesar → entregar
3. Cada agente tiene un `output_file` para guardar su resultado
4. El proyecto usa `uv` como package manager
5. Python >=3.10, <3.14
6. Toda la configuración de IA va en `.env`

## Pitfalls

- CrewAI requiere Python >=3.10
- `uv tool update-shell` después de instalar crewai
- Los agentes YAML soportan interpolación con `{variable}`
- Usar `Process.sequential` para pipelines lineales
- `Process.hierarchical` solo cuando un manager necesita delegar
