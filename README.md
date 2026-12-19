# uservisits

A small REST API built with Python, Flask and MongoDB, and run as two Docker containers. It counts website visits in a MongoDB collection and also includes basic arithmetic endpoints with input validation and error codes.

Built in July 2020 and updated in December 2026 (see [2026 update](#2026-update)).

## Tech stack

- **Python 3.12** with **Flask** and **Flask-RESTful**
- **MongoDB 4.2** through **PyMongo 4**
- **Docker** and **Docker Compose**: one container for the API (`web`) and one for the database (`db`)
- **pytest** and **mongomock** for tests

## How it works

- **Visit counter:** each `GET` request to `/hello` adds one to a visit counter stored in MongoDB, in a single atomic operation so simultaneous visits aren't lost, and greets the visitor with their number ("Hello user 5"). The count survives restarts.
- **Arithmetic endpoints:** `/add`, `/subtract`, `/multiply` and `/division` take two numbers, `x` and `y`. Before calculating, the API checks that both values were sent, that they're numbers and, for division, that `y` isn't zero.

## Endpoints

| Endpoint | Method | Body | What it does |
|---|---|---|---|
| `/` | `GET` | | Returns "Hello Universe" |
| `/hello` | `GET` | | Counts the visit and returns "Hello user N" |
| `/add` | `POST` | `x`, `y` | Returns `x + y` |
| `/subtract` | `POST` | `x`, `y` | Returns `x - y` |
| `/multiply` | `POST` | `x`, `y` | Returns `x * y` |
| `/division` | `POST` | `x`, `y` | Returns `x / y` |

The arithmetic endpoints return a `Status Code` field:

| Status Code | Meaning |
|---|---|
| `200` | Success; the result is in `Message` |
| `301` | `x` or `y` is missing, or the body isn't JSON |
| `302` | Division by zero |
| `303` | `x` or `y` isn't a number |

Example:

```bash
curl http://localhost:5000/hello

curl -X POST http://localhost:5000/division \
  -H "Content-Type: application/json" \
  -d '{"x": 10, "y": 4}'
```

## Run it locally

With Docker installed, from the repository folder:

```bash
docker compose up --build
```

The API then runs at `http://localhost:5000`. You can test it with Postman or `curl`, as in the example above.

## Run the tests

The tests use mongomock, an in-memory MongoDB, so they don't need Docker or a database:

```bash
pip install -r requirements-dev.txt
pytest
```

They cover the visit counter (including a restart), all four operations and every error code.

## 2026 update

- **Fixed:** the app used to add a new counter document every time it started, so extra documents piled up in the collection. It now creates the counter once and keeps it across restarts.
- **Fixed:** visits are counted with MongoDB's atomic `$inc`, so two visits at the same moment can't overwrite each other.
- **Fixed:** values that aren't numbers now return `303` instead of crashing the server, and decimals are accepted.
- **Changed:** the four arithmetic endpoints share one validated calculation function instead of four copies of the same code.
- **Updated:** pinned all library versions and moved to Python 3.12 and PyMongo 4.
- **Changed:** debug mode is off unless `FLASK_DEBUG=1`, and the MongoDB address can be set with `MONGO_URI`.
- **Added:** automated tests.

## Project structure

```
uservisits/
├── docker-compose.yml     # runs the web and db services
├── requirements-dev.txt   # test dependencies
├── db/
│   └── Dockerfile         # MongoDB 4.2.8
├── tests/
│   └── test_app.py
└── web/
    ├── Dockerfile         # Python 3.12 image for the API
    ├── requirements.txt
    └── app.py             # Flask-RESTful resources: Visit, Add, Subtract, Multiply, Divide
```
