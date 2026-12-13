import pytest
import os

import psycopg

from app import create_app
import sqlite3
from flask import g

@pytest.fixture #fixtureはテスト前の準備、temp_pathは一時フォルダ本番環境を汚さないため
def client():
    assert os.environ["DB_NAME"] == "todo_test"
    app = create_app()
    with psycopg.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    ) as conn:
        conn.execute("TRUNCATE TABLE todos RESTART IDENTITY")
    return app.test_client() #test_clientはサーバーレスでリクエストを送れる道具

def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    
def test_create(client):
    res = client.post("/todos", json={"title": "milk"})
    assert res.status_code == 201
    assert res.get_json()["title"] == "milk"

def test_empty_title(client):
    res = client.post("/todos", json={"title":""})
    assert res.status_code == 400
    
def test_not_found(client):
    res = client.get("/todos/999")
    assert res.status_code == 404
    
def test_delete(client):
    client.post("/todos", json={"title":"1"})
    res = client.delete("/todos/1")
    assert res.status_code == 204
    
    res = client.get("/todos/1")
    assert res.status_code == 404
    
    