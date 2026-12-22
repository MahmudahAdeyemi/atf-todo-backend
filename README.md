# ATF To-Do API (backend)

![CI](https://github.com/MahmudahAdeyemi/atf-todo-backend/actions/workflows/ci.yml/badge.svg)

The backend for our team's ATF AI Challenge warmup: a to-do list web app with user accounts.
Users sign up, log in, create lists, and add, edit, tick and delete items.
Each user can only ever see and change their own data.

- **Live API:** `https://<your-render-url>` (interactive docs at `/docs`)
- **Frontend:** `https://<frontend-url>` (separate repo / folder)

## Stack

| Part | Choice |
|---|---|
| Language / framework | Python 3.12+, FastAPI |
| Database | PostgreSQL in production, SQLite locally (SQLAlchemy 2 ORM) |
| Migrations | Alembic |
| Auth | Email + password; passwords hashed with bcrypt; JWT bearer tokens (1 day) |
| Hosting | Render (web service + managed Postgres), HTTPS by default |
| Quality | pytest (17 tests), ruff lint + format, GitHub Actions CI on every push |

## Project structure

```
app/
  main.py              App factory: CORS, error handlers, routers
  core/
    config.py          Settings from environment variables / .env
    security.py        bcrypt password hashing, JWT create/verify
    exceptions.py      Domain errors (NotFound, Conflict, Authentication)
    error_handlers.py  Turns every error into {"detail": "..."}
  db/
    base.py            SQLAlchemy declarative Base
    session.py         Engine and per-request session
  models/              Database tables: user.py, todo_list.py, item.py
  schemas/             Request/response shapes: auth.py, todo_list.py, item.py
  services/            Business logic: auth_service, list_service, item_service
  api/
    deps.py            Injected dependencies: DB session, current user
    routes/            HTTP layer only: auth.py, lists.py, items.py
alembic/               Database migrations
scripts/               seed_test_account.py (judges' account)
tests/                 API, security and migration tests
.github/workflows/     CI: lint + tests on every push
```

**Layers:** routes (HTTP) → services (rules) → models (database). Routes never query the database
directly and services never deal with HTTP; they raise domain errors that `error_handlers.py`
maps to status codes.

## API

All list and item routes need the header `Authorization: Bearer <token>`.
Errors always look like `{"detail": "Message to show the user"}`.

| Method | Path | Body | Returns |
|---|---|---|---|
| POST | `/auth/signup` | `{email, password}` (password ≥ 8 chars) | 201 `{access_token, token_type, user}` · 409 email taken · 422 invalid/empty |
| POST | `/auth/login` | `{email, password}` | 200 `{access_token, token_type, user}` · 401 wrong email/password |
| POST | `/auth/logout` | – | 204 (frontend then deletes its token) |
| GET | `/auth/me` | – | 200 user · 401 if token missing/expired |
| GET | `/lists` | – | `[{id, name, open_count, total_count, created_at}]` |
| POST | `/lists` | `{name}` | 201 list with `items` |
| GET | `/lists/{list_id}` | – | list with `items` (open first, done last) |
| PATCH | `/lists/{list_id}` | `{name}` | renamed list |
| DELETE | `/lists/{list_id}` | – | 204 (also deletes its items) |
| POST | `/lists/{list_id}/items` | `{text}` | 201 item `{id, list_id, text, done, created_at}` |
| PATCH | `/items/{item_id}` | `{text}` and/or `{done}` | updated item |
| DELETE | `/items/{item_id}` | – | 204 |
| GET | `/health` | – | `{"status": "ok"}` |

**Data isolation:** every list/item query is filtered by the logged-in user's id. Asking for
someone else's list or item returns **404**, exactly as if it didn't exist, so ids can't be probed.
This is covered by `test_users_cannot_touch_each_others_data`.

## Run locally

```bash
git clone <repo-url> && cd todo-backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # then set JWT_SECRET to a random string
alembic upgrade head               # create the database tables
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs to try every endpoint in the browser.

Checks (the same ones CI runs):

```bash
ruff check . && ruff format --check .
pytest
```

Changing a model? Create a migration and apply it:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

## Deploy (Render)

1. Push this repo to GitHub.
2. On Render: **New → Blueprint**, pick the repo. `render.yaml` creates the API and a Postgres
   database and generates `JWT_SECRET` for you. Migrations run automatically on every start.
3. In the service's **Environment** tab set `CORS_ORIGINS` to the frontend's URL
   (e.g. `https://our-todo.vercel.app`, no trailing slash).
4. Create the judges' test account (Render **Shell** tab):
   ```bash
   python -m scripts.seed_test_account <email> "<password>"
   ```
   This makes one list with 2 done and 2 open items.

## Security notes

- Passwords are hashed with bcrypt; plain passwords are never stored or logged.
- Secrets (`JWT_SECRET`, database URL) come from environment variables; `.env` is git-ignored.
- The app refuses to start against a production database with the placeholder secret.
- Login gives the same error for unknown email and wrong password.
- ruff's security rules (`S`) run in CI.
- HTTPS is provided by the host.

## Known issues / limits

- Logout is client-side: the token is deleted in the browser. A copied token stays valid until it
  expires (1 day). A server-side token blocklist would fix this.
- Render's free tier sleeps after 15 minutes idle, so the first request after a pause can take
  ~30–50 seconds.
- Render's free Postgres expires 30 days after creation; upgrade or move it if judging runs longer.
- No password reset or rate limiting on login yet.
