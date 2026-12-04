# API Capstone (PostgreSQL)

FastAPI application exposing REST and GraphQL (Strawberry) over SQLAlchemy and
PostgreSQL, with a single-page frontend (`app/static/index.html`) served by the
same app. It is the PostgreSQL version of
[api_capstone](https://github.com/Santhosh-Kumar-Kannan/api_capstone), which uses SQLite.

The app runs in Docker. Its image contains no configuration: the database
address and password are given to the container when it starts.

## Configuration

All configuration is in a `.env` file, which is not committed and not copied
into the image. Create it once and replace `change-me` in both places:

```
cp .env.example .env
```

## Run

This starts PostgreSQL and the app, and seeds the database on first start:

```
docker compose up --build
```

- Web page: http://127.0.0.1:8000/
- REST docs: http://127.0.0.1:8000/docs
- GraphQL: http://127.0.0.1:8000/graphql

Data is kept in a Docker volume, so it survives `docker compose down`; use
`docker compose down -v` to delete it and start fresh.

PostgreSQL sets its password only when the data volume is first created. To
change it later, update `.env` and recreate the volume with
`docker compose down -v`.

### The app container with `docker run`

Compose passes `.env` to the containers with `env_file`. The same file works
with plain `docker run`, on the network Compose created so that the host name
`db` resolves:

```
docker compose build
docker compose up -d db
docker run --rm --env-file .env --network api_capstone_postgres_default -p 8000:8000 api-capstone-postgres
```

## Tests

The tests run on your machine with Python 3.11 or newer:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

They use an in-memory SQLite database, so they need no database server and
never touch your data. To run the same tests against PostgreSQL, start the
database, create a database for the tests and point `TEST_DATABASE_URL` at it:

```
docker compose up -d db
docker compose exec db createdb -U capstone capstone_test
TEST_DATABASE_URL=postgresql+psycopg://capstone:<your password>@127.0.0.1:5432/capstone_test pytest
```
