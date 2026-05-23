# eventhub

Django + DRF backend for managing events and reservations.

## Requirements

- Python 3.13+
- [uv - Package Manager](https://docs.astral.sh/uv/)

## Setup

```bash
# 1. Install dependencies (creates .venv, installs the project + entry points)
uv sync

# 2. Apply migrations
uv run migrate

# 3. Start the dev server
uv run start
```

The server runs at <http://127.0.0.1:8000/>.

## Scripts

Defined under `[project.scripts]` in `pyproject.toml` and installed as console
entry points by `uv sync`:

| Command                  | Equivalent                          |
| ------------------------ | ----------------------------------- |
| `uv run start`           | `python src/manage.py runserver`    |
| `uv run migrate`         | `python src/manage.py migrate`      |
| `uv run makemigrations`  | `python src/manage.py makemigrations` |
| `uv run shell`           | `python src/manage.py shell`        |
| `uv run test`            | `python src/manage.py test`         |

Extra arguments pass through, e.g. `uv run start 0.0.0.0:8080` or
`uv run makemigrations events`. For any command without a dedicated script,
fall back to `uv run python src/manage.py <command>`.

## API

- `GET /api/v1/events/` — events resource
- `GET /api/v1/reservations/` — reservations resource
- `GET /api/docs/` — Swagger UI
- `GET /api/redoc/` — ReDoc
- `GET /api/schema/openapi.json` — raw OpenAPI schema
- `GET /admin/` — Django admin

## Project layout

```
src/
  manage.py            # Django entry point + script wrappers
  eventhub/            # project settings, urls, asgi/wsgi
  events/              # events app (models, views, serializers)
```

# Screenshots

## Creating a reservation
![](./assets/create-1.png)
![](./assets/create-2.png)
![](./assets/create-3.png)

## Overbooking failure
![](./assets/overbooking.png)

## Cancelling a reservation
![](./assets/cancel.png)
