"""
User visits REST API.

- GET /hello counts each visit in MongoDB and greets the visitor with their number.
- POST /add, /subtract, /multiply and /division do basic arithmetic on two numbers, x and y,
  with input validation and error codes.
"""
import os

from flask import Flask, jsonify, request
from flask_restful import Api, Resource
from pymongo import MongoClient, ReturnDocument

app = Flask(__name__)
api = Api(app)

client = MongoClient(os.environ.get("MONGO_URI", "mongodb://db:27017"))
db = client.aNewDB
UserNum = db["UserNum"]

COUNTER_ID = "visits"

# Create the visit counter once. Restarting the app keeps the existing count.
UserNum.update_one(
    {"_id": COUNTER_ID},
    {"$setOnInsert": {"num_of_users": 0}},
    upsert=True,
)


class Visit(Resource):
    def get(self):
        # Increment in a single atomic operation, so simultaneous visits aren't lost
        counter = UserNum.find_one_and_update(
            {"_id": COUNTER_ID},
            {"$inc": {"num_of_users": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return "Hello user " + str(counter["num_of_users"])


def parse_numbers(posted_data):
    """Read x and y from the request body. Returns (x, y, status_code)."""
    if "x" not in posted_data or "y" not in posted_data:
        return None, None, 301  # missing parameter

    try:
        x = float(posted_data["x"])
        y = float(posted_data["y"])
    except (TypeError, ValueError):
        return None, None, 303  # not a number

    return x, y, 200


def calculate(operation):
    posted_data = request.get_json(silent=True) or {}

    x, y, status_code = parse_numbers(posted_data)

    if status_code == 200 and operation == "division" and y == 0:
        status_code = 302  # division by zero

    if status_code != 200:
        return jsonify({
            "Message": "An error happened",
            "Status Code": status_code,
        })

    if operation == "add":
        result = x + y
    elif operation == "subtract":
        result = x - y
    elif operation == "multiply":
        result = x * y
    else:
        result = x / y

    # Show whole numbers without a trailing .0
    if result.is_integer():
        result = int(result)

    return jsonify({
        "Message": result,
        "Status Code": 200,
    })


class Add(Resource):
    def post(self):
        return calculate("add")


class Subtract(Resource):
    def post(self):
        return calculate("subtract")


class Multiply(Resource):
    def post(self):
        return calculate("multiply")


class Divide(Resource):
    def post(self):
        return calculate("division")


api.add_resource(Add, "/add")
api.add_resource(Subtract, "/subtract")
api.add_resource(Multiply, "/multiply")
api.add_resource(Divide, "/division")
api.add_resource(Visit, "/hello")


@app.route("/")
def hello_world():
    return "Hello Universe"


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=os.environ.get("FLASK_DEBUG") == "1", use_reloader=False)
