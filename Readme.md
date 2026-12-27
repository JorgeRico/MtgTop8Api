# MtgTop8Api

Public API serving Magic: The Gathering tournament, league, deck, card and player stats for the [MTG Stats](https://mtg-stats.vercel.app/) website.

Built with **Python 3.11**, **FastAPI** and **Supabase (PostgreSQL)**; deployed on Vercel.

## Requirements

- Python 3.11+
- A Supabase project with the tournament/league/player/card tables
- Docker (optional)

## Configuration

`db/supabase/db.py` loads `.env` once at import via `python-dotenv`. Create a `.env` file in `api/` (gitignored — never commit real keys):

```dotenv
SUPABASE_URL=https://<project>.supabase.co
SUPABASE_KEY=<your-supabase-key>
```

| Variable | Required | Description |
| --- | --- | --- |
| `SUPABASE_URL` | Yes | Supabase project URL |
| `SUPABASE_KEY` | Yes | Supabase API key |
| `ALLOWED_ORIGINS` | Optional | Documented in `AGENTS.md` (comma-separated CORS origins). Note: `app.py` currently hardcodes `allow_origins=["*"]` with credentials enabled. |

## Local development

From the `api/` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# create .env with SUPABASE_URL and SUPABASE_KEY
uvicorn app:app --reload
```

`--reload` is for development only; production runs `uvicorn app:app --host=0.0.0.0` (no reload).

Check that the service is up:

```bash
curl http://localhost:8000/health
# {"message": "It works !!!!"}
```

Swagger/ReDoc are currently disabled in `app.py` (`docs_url=None`, `redoc_url=None`, `openapi_url=None`), so `/docs` and `/redoc` are not available.

## Docker

```bash
docker-compose build
docker-compose up -d
```

The API listens on `http://localhost:8000` (mapped in `docker-compose.yml`). Note that the current `Dockerfile` / `docker-compose.yml` are outdated relative to the Supabase setup: the Dockerfile uses EOL `python:3.10-slim-buster` with `--reload`, and compose still defines legacy MySQL environment variables and a volume path that does not match `WORKDIR /fastapi`. Local execution with `uvicorn app:app` is the recommended workflow until those files are updated.

## API endpoints

Routes are currently mounted under `/api/...` (see `routers/`). Errors return `422` for invalid path/query parameters and `404` for missing resources.

### Health
| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Health check |

### Tournaments
| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/tournaments/all` | All tournament IDs |
| GET | `/api/tournaments/{id}` | Tournament info |
| GET | `/api/tournaments/{id}/players` | Players and deck names, ordered by position |
| GET | `/api/tournaments/{id}/stats/{options}` | Top card stats (`top`, `mainboard`, `sideboard`) |
| GET | `/api/tournaments/{id}/cards/{cardType}/stats` | Card stats by card type |

### Leagues
| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/leagues/all` | Active league IDs |
| GET | `/api/leagues/home` | Current and past leagues for the home page |
| GET | `/api/leagues/current` | Active current leagues with last tournament date |
| GET | `/api/leagues/current/summary` | Active leagues, distinct decks and total players |
| GET | `/api/leagues/past?page=1&limit=5` | Paginated past leagues (`1 <= limit <= 100`) |
| GET | `/api/leagues/v1/past?page=1&limit=5` | Paginated past leagues with last tournament winner |
| GET | `/api/leagues/{id}` | League info |
| GET | `/api/leagues/{id}/average` | Average number of players per tournament |
| GET | `/api/leagues/{id}/tournaments` | League tournaments ordered by date descending |
| GET | `/api/leagues/{id}/champions` | Tournament winners ordered by date descending |
| GET | `/api/leagues/{id}/stats/players` | Top-8 results grouped by player |
| GET | `/api/leagues/{id}/stats/{options}` | Top card stats (`top`, `mainboard`, `sideboard`) |
| GET | `/api/leagues/{id}/cards/{cardType}/stats` | Card stats by card type |

### Decks & Players
| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/decks/{id}/cards` | Cards in a deck |
| GET | `/api/players/{id}` | Player info |

## Tests

Tests run against an in-memory Supabase fake, so no Supabase credentials or live database are needed. From `api/`:

```bash
pip install -r requirements.txt   # includes httpx, required by FastAPI TestClient
python3 -m unittest discover -s tests -v
```

Optionally, with pytest installed:

```bash
pip install pytest
pytest tests -v
```

`tests/conftest.py` puts the `api/` root on `sys.path` so both runners work. Test files cover all endpoints (`tests/test_*_endpoints.py`, `tests/test_health.py`, `tests/test_league_champions.py`) and query helpers (`tests/test_query_helpers.py`).

## Project layout

```text
api/
  app.py                    # FastAPI app, CORS, routers, /health
  codes/codes.py            # HTTP status and option constants
  errors/errors.py          # 404 exception handler
  routers/                  # One router per resource (tournaments, leagues, decks, players)
  schemas/                  # Pydantic response models
  queries/supabase/         # Supabase data access classes
  db/supabase/db.py         # Supabase client wrapper
  tests/                    # Endpoint and query-helper tests
  requirements.txt
  Dockerfile / docker-compose.yml / vercel.json
```

The legacy `db/mysql/` and `queries/mysql/` modules are not active. `AGENTS.md` contains the coding conventions and PR rules (new branch per change, small PRs against `main`, wait for review).

## MTG Stats ecosystem

| Project | Repository / URL |
| --- | --- |
| API | [MtgTop8Api](https://github.com/JorgeRico/MtgTop8Api) |
| Front (React, legacy) | [MtgTop8React](https://github.com/JorgeRico/MtgTop8React) |
| Front (Next.js, live) | [MtgTop8-Nextjs-Front](https://github.com/JorgeRico/MtgTop8-Nextjs-Front) |
| Database | [MTGTop8Database](https://github.com/JorgeRico/MTGTop8Database) |
| Backoffice API | [MtgTop8-Backoffice-api](https://github.com/JorgeRico/MtgTop8-Backoffice-api) |
| Backoffice Front | [MtgTop8-Backoffice-front](https://github.com/JorgeRico/MtgTop8-Backoffice-front) |
| Scrapper (Supabase) | [MtgTop8Scrapper-Supabase](https://github.com/JorgeRico/MtgTop8Scrapper-Supabase) |
| Scrapper (MySQL, outdated) | [MtgTop8Scrapper](https://github.com/JorgeRico/MtgTop8Scrapper) |
| Access data (MySQL) | [MtgTop8AccessData](https://github.com/JorgeRico/MtgTop8AccessData) |
| Live website | [mtg-stats.vercel.app](https://mtg-stats.vercel.app/) |
| Backoffice website | [mtg-top8-backoffice-front.vercel.app](https://mtg-top8-backoffice-front.vercel.app/) |

## References

- [FastAPI](https://fastapi.tiangolo.com/)
- [Supabase](https://supabase.com/docs)
- [Docker Hub](https://hub.docker.com/)
