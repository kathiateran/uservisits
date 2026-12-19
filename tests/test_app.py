"""Tests for the uservisits endpoints, run against an in-memory MongoDB (mongomock)."""
import importlib
import os
import sys

import mongomock
import pymongo
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))


@pytest.fixture
def app_module(monkeypatch):
    shared = mongomock.MongoClient()
    monkeypatch.setattr(pymongo, "MongoClient", lambda *args, **kwargs: shared)
    import app as module
    return importlib.reload(module)


@pytest.fixture
def client(app_module):
    return app_module.app.test_client()


def calc(client, path, body):
    return client.post(path, json=body).get_json()


def test_visits_are_counted(client):
    assert client.get("/hello").get_json() == "Hello user 1"
    assert client.get("/hello").get_json() == "Hello user 2"


def test_restart_keeps_the_count(app_module):
    app_module.app.test_client().get("/hello")
    reloaded = importlib.reload(app_module)  # same database, like restarting the container
    assert reloaded.app.test_client().get("/hello").get_json() == "Hello user 2"
    assert reloaded.UserNum.count_documents({}) == 1


def test_arithmetic(client):
    assert calc(client, "/add", {"x": 2, "y": 3}) == {"Message": 5, "Status Code": 200}
    assert calc(client, "/subtract", {"x": 2, "y": 3})["Message"] == -1
    assert calc(client, "/multiply", {"x": 4, "y": 2.5})["Message"] == 10
    assert calc(client, "/division", {"x": 10, "y": 4})["Message"] == 2.5


def test_errors(client):
    assert calc(client, "/add", {"x": 2})["Status Code"] == 301
    assert calc(client, "/division", {"x": 2, "y": 0})["Status Code"] == 302
    assert calc(client, "/multiply", {"x": "two", "y": 3})["Status Code"] == 303
    assert client.post("/add", data="not json").get_json()["Status Code"] == 301
