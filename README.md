# MiMo Game Design Engine

LLM-powered game design engine using a multi-agent architecture built on FastAPI.
Seven specialized agents collaborate through a central AgentKernel to automate
every aspect of game design — from initial concept to monetization strategy.

## Architecture

```
                          +--------------------------+
                          |     FastAPI  (main.py)   |
                          |   REST + WebSocket API   |
                          +------------+-------------+
                                       |
                          +------------v-------------+
                          |     AgentKernel           |
                          |  - register_agent()       |
                          |  - execute_pipeline()     |
                          |  - get_status()           |
                          |  - event bus (pub/sub)    |
                          +---+----+----+----+----+---+
                              |    |    |    |    |
            +-----------------+    |    |    |    +------------------+
            |         +-----------+    |    +-----------+             |
            v         v              v    v             v             v
    +-----------+ +----------+ +----------+ +----------+ +-----------+
    | Concept   | | Level    | | Character| | Narrative| | Art Prompt|
    | Agent     | | Agent    | | Agent    | | Agent    | | Agent     |
    +-----------+ +----------+ +----------+ +----------+ +-----------+
                                       |
                              +--------+--------+
                              |                 |
                        +----------+     +-------------+
                        | QA Agent |     | Monetization|
                        |          |     | Agent       |
                        +----------+     +-------------+

    +----------------------------------------------------------+
    |                  Dashboard (index.html)                   |
    |  Agent Status | Pipeline Progress | Design Metrics        |
    +----------------------------------------------------------+
```

## File Structure

```
mimo-game-design-engine/
├── README.md
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── config/
│   ├── __init__.py
│   └── settings.py
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── kernel/
│   │   ├── __init__.py
│   │   └── agent_kernel.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── concept_agent.py
│   │   ├── level_agent.py
│   │   ├── character_agent.py
│   │   ├── narrative_agent.py
│   │   ├── art_prompt_agent.py
│   │   ├── qa_agent.py
│   │   └── monetization_agent.py
│   └── routers/
│       ├── __init__.py
│       └── game_design.py
└── dashboard/
    └── index.html
```

## Tech Stack

- **Python 3.11+** — primary language
- **FastAPI** — async REST API framework
- **MiMo LLM** — Nous Research MiMo model for agent intelligence
- **Docker / Docker Compose** — containerization and orchestration
- **Pydantic** — settings management and data validation
- **Uvicorn** — ASGI server

## Agents

| Agent | File | Responsibility |
|---|---|---|
| **Concept Agent** | `concept_agent.py` | Core game mechanics, theme, target audience analysis |
| **Level Agent** | `level_agent.py` | Procedural level generation, difficulty curves, pacing |
| **Character Agent** | `character_agent.py` | Character stats, abilities, balance testing |
| **Narrative Agent** | `narrative_agent.py` | Storyline generation, dialogue trees, branching paths |
| **Art Prompt Agent** | `art_prompt_agent.py` | Art direction briefs, style guides, visual references |
| **QA Agent** | `qa_agent.py` | Bug detection, playtest analysis, crash reproduction |
| **Monetization Agent** | `monetization_agent.py` | IAP strategy, retention mechanics, economy balance |

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/v1/kernel/status` | Kernel and agent status |
| POST | `/api/v1/kernel/pipeline` | Execute full design pipeline |
| POST | `/api/v1/concept` | Generate game concept |
| POST | `/api/v1/level` | Generate level design |
| POST | `/api/v1/character` | Generate character design |
| POST | `/api/v1/narrative` | Generate narrative design |
| POST | `/api/v1/art-prompt` | Generate art direction |
| POST | `/api/v1/qa` | Run QA analysis |
| POST | `/api/v1/monetization` | Generate monetization strategy |
| GET | `/dashboard` | Serve design dashboard |

## How to Run

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or standalone Docker
docker build -t mimo-game-engine .
docker run -p 8000:8000 mimo-game-engine
```

### Access

- API: `http://localhost:8000`
- Dashboard: `http://localhost:8000/dashboard`
- API Docs: `http://localhost:8000/docs`

## Pipeline Execution

The pipeline runs all 7 agents in sequence, passing output from each agent
to the next. Use the pipeline endpoint:

```bash
curl -X POST http://localhost:8000/api/v1/kernel/pipeline \
  -H "Content-Type: application/json" \
  -d '{"theme": "cyberpunk", "genre": "action-rpg", "target_platform": "pc"}'
```

## License

MIT
