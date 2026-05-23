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

Full interactive docs at `/api/docs/` (Swagger) or `/api/redoc/`. Raw schema at
`/api/schema/openapi.json`.

### Events — `/api/v1/events/`

| Method | Path                              | Description                                                                 |
| ------ | --------------------------------- | --------------------------------------------------------------------------- |
| GET    | `/api/v1/events/`                 | List events. Supports `?status=`, `?venue=`, `?date=`, `?search=`, `?ordering=`. |
| POST   | `/api/v1/events/`                 | Create an event.                                                            |
| GET    | `/api/v1/events/{id}/`            | Retrieve a single event with annotated reservation counts.                  |
| PUT    | `/api/v1/events/{id}/`            | Replace an event.                                                           |
| PATCH  | `/api/v1/events/{id}/`            | Partially update an event.                                                  |
| DELETE | `/api/v1/events/{id}/`            | Delete an event.                                                            |
| GET    | `/api/v1/events/{id}/status/`     | Lightweight status check — returns `{id, status}` only.                     |
| POST   | `/api/v1/events/{id}/cancel/`     | Cancel the event and cascade-cancel every active (pending/confirmed) reservation in one atomic transaction. |

### Reservations — `/api/v1/reservations/`

| Method | Path                                  | Description                                                                 |
| ------ | ------------------------------------- | --------------------------------------------------------------------------- |
| GET    | `/api/v1/reservations/`               | List reservations. Supports `?status=`, `?event=`, `?search=` (attendee name/email), `?ordering=created_at`. |
| POST   | `/api/v1/reservations/`               | Create a reservation. Atomically decrements `event.available_seats`; rejects if seats are insufficient or the event is cancelled/completed. |
| GET    | `/api/v1/reservations/{id}/`          | Retrieve a single reservation.                                              |
| PUT    | `/api/v1/reservations/{id}/`          | Replace a reservation.                                                      |
| PATCH  | `/api/v1/reservations/{id}/`          | Partially update a reservation.                                             |
| DELETE | `/api/v1/reservations/{id}/`          | Delete a reservation.                                                       |
| GET    | `/api/v1/reservations/{id}/status/`   | Lightweight status check — returns `{id, status, event}`.                   |
| POST   | `/api/v1/reservations/{id}/cancel/`   | Cancel the reservation and restore its seats back to the parent event atomically. |

### Other

- `GET /admin/` — Django admin
- `GET /api/docs/` — Swagger UI
- `GET /api/redoc/` — ReDoc
- `GET /api/schema/openapi.json` — raw OpenAPI schema

## Design decision: overbooking is prevented at the database, not in Python

The naive approach — "check `available_seats`, then decrement it" — has an
obvious race: two concurrent reservation requests can both read the same
`available_seats`, both pass the check, and both decrement, overselling the
event.

Instead, every seat-mutating path (`POST /reservations/`, `POST
/reservations/{id}/cancel/`, `POST /events/{id}/cancel/`) runs inside a
`transaction.atomic()` block and reloads the `Event` row with
`select_for_update()` before touching `available_seats`. Any concurrent
writer is blocked on the row lock until the first transaction commits, and
the second writer then re-checks availability against the fresh value. The
serializer's `validate()` pre-check is kept for fast, friendly error
messages, but the lock-and-recheck inside `create()` is what actually makes
it safe — validation alone would still race.

The trade-off is a tiny amount of write contention per event, which is fine
here because seat counts are low-throughput; the alternative (optimistic
concurrency with retry loops, or a separate `seats_taken` counter updated
via `F()` expressions) adds complexity without a meaningful win at this
scale.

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
