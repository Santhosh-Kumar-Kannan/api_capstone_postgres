# API Capstone (PostgreSQL)

FastAPI application exposing REST and GraphQL (Strawberry) over SQLAlchemy and
PostgreSQL, with a single-page frontend (`app/static/index.html`) served by the
same app. It is the PostgreSQL version of
[api_capstone](https://github.com/Santhosh-Kumar-Kannan/api_capstone), which uses SQLite.

## Configuration

The database user, password and name come from a `.env` file, which is not
committed. Create it once and set a password of your own:

```
cp .env.example .env
```

## Run with Docker

Needs only Docker. This starts PostgreSQL and the app, and seeds the database
on first start:

```
docker compose up --build
```

- Web page: http://127.0.0.1:8000/
- REST docs: http://127.0.0.1:8000/docs
- GraphQL: http://127.0.0.1:8000/graphql

Data is kept in a Docker volume, so it survives `docker compose down`; use
`docker compose down -v` to delete it and start fresh.

## Run the app locally

Requires Python 3.11 or newer, and Docker for the database.

```
docker compose up -d db
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
fastapi dev app/main.py
```

The app reads `DATABASE_URL` from `.env`, which points at the `db` service
above through `127.0.0.1:5432`.

PostgreSQL sets its password only when the data volume is first created. To
change it later, update `.env` and recreate the volume with
`docker compose down -v` (this deletes the data).

## Tests

```
pytest
```

The tests use an in-memory SQLite database, so they need no database server
and never touch your data. To run the same tests against PostgreSQL, create a
database for them and point `TEST_DATABASE_URL` at it:

```
docker compose exec db createdb -U capstone capstone_test
TEST_DATABASE_URL=postgresql+psycopg://capstone:<your password>@127.0.0.1:5432/capstone_test pytest
```
