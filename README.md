# uservisits

A small REST API built with Python, Flask and MongoDB, and run as two Docker containers. It counts website visits in a MongoDB collection and also includes basic arithmetic endpoints with input validation and error codes.

Built in July 2020.

## Tech stack

- **Python 3** with **Flask** and **Flask-RESTful**
- **MongoDB 4.2** through **PyMongo**
- **Docker** and **Docker Compose**: one container for the API (`web`) and one for the database (`db`)

## How it works

- **Visit counter:** each `GET` request to `/hello` reads the current visit count from MongoDB, adds one, saves it, and greets the visitor with their visit number (for example, "Hello user5").
- **Arithmetic endpoints:** `/add`, `/subtract`, `/multiply` and `/division` take two numbers, `x` and `y`. Before calculating, the API checks that both values were sent and, for division, that `y` isn't zero.

## Endpoints

| Endpoint | Method | Body | What it does |
|---|---|---|---|
| `/` | `GET` | | Returns "Hello Universe" |
| `/hello` | `GET` | | Counts the visit and returns "Hello user" plus the visit number |
| `/add` | `POST` | `x`, `y` | Returns `x + y` |
| `/subtract` | `POST` | `x`, `y` | Returns `x - y` |
| `/multiply` | `POST` | `x`, `y` | Returns `x * y` |
| `/division` | `POST` | `x`, `y` | Returns `x / y` |

The arithmetic endpoints return a `Status Code` field:

| Status Code | Meaning |
|---|---|
| `200` | Success; the result is in `Message` |
| `301` | `x` or `y` is missing |
| `302` | Division by zero |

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

Note: the project was built in 2020 with PyMongo 3.x, and `web/requirements.txt` doesn't pin versions. PyMongo 4 removed the `insert` and `update` methods the app uses, so to run it today, change the `pymongo` line to `pymongo<4`.

## Project structure

```
uservisits/
├── docker-compose.yml   # runs the web and db services
├── db/
│   └── Dockerfile       # MongoDB 4.2.8
└── web/
    ├── Dockerfile       # Python 3 image for the API
    ├── requirements.txt
    └── app.py           # Flask-RESTful resources: Visit, Add, Subtract, Multiply, Divide
```
