from fastapi.testclient import TestClient
from app.main import app, get_db
import pytest
import sqlite3

@pytest.fixture
def test_db(tmp_path):
    db_path = tmp_path / "test_notes.db"

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    connection.execute("""
    CREATE TABLE notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL
    )
    """)
    connection.commit()
    connection.close()

    return db_path # this db_path is given as path to the function we cannot give connection as we closed it 

@pytest.fixture
def client(test_db):
    def override_get_db():
        connection = sqlite3.connect(test_db)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
        finally:
            connection.close()
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message" : "Hello! My Cloud DevOps project is running."
    }

def test_get_notes(client):
    client.post(
        "/notes",
        json = {
            "title": "Learn FastAPI",
            "content": "Understanding GET requests"
        }
    )

    response = client.get("/notes")
    assert response.status_code == 200

    assert response.json() == {
        "notes": [
            {
                "id": 1,
                "title": "Learn FastAPI",
                "content": "Understanding GET requests"
            }
        ]
    }



def test_create_note(client,test_db ):
    response = client.post(
        "/notes",
        json={
            "title": "Learn Python",
            "content": "Understanding automated testing"
        }
    )

    assert response.status_code == 200

    assert response.json() =={
        "message": "note created successfully",
        "id": 1
    }
    connection = sqlite3.connect(test_db)
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM notes")
    note = cursor.fetchone()

    assert note[1] == "Learn Python"
    assert note[2] == "Understanding automated testing"

    connection.close()

def test_get_note(client):
    client.post(
        "/notes",
        json={
            "title": "Learn SQLite",
            "content": "Understanding database queries"
        }
    )

    response = client.get("/notes/1")
    assert response.status_code == 200
    assert response.json() =={
        "note": {
            "id": 1,
            "title": "Learn SQLite",
            "content": "Understanding database queries"
        }
    }


def test_update_note(client):
    client.post(
        "/notes",
        json={
             "title": "Learn Python",
            "content": "Basic concepts"
        }
    )

    response = client.put(
        "/notes/1",
        json ={
            "title": "Learn FastAPI",
            "content": "Understanding PUT requests"
        }
    )

    assert response.status_code == 200

    get_response = client.get("/notes/1")

    assert get_response.json() == {
        "note": {
            "id": 1,
            "title": "Learn FastAPI",
            "content": "Understanding PUT requests"
        }
    }

def test_delete_note(client):
    # First, create a note
    client.post(
        "/notes",
        json={
            "title": "Temporary Note",
            "content": "This note will be deleted"
        }
    )

    # Delete the note
    response = client.delete("/notes/1")

    assert response.status_code == 200

    assert response.json() == {
        "message": "note deleted successfully"
    }

    # Verify that the note no longer exists
    get_response = client.get("/notes/1")

    assert get_response.status_code == 404

def test_get_nonexistent_note(client):
    response = client.get("/notes/999")

    assert response.status_code == 404

    assert response.json() =={
        "detail" : "note not found"
    }

def test_delete_nonexistent_note(client):
    response = client.delete("/notes/999")

    assert response.status_code == 404

    assert response.json() == {
        "detail": "note not found"
    }

def test_update_nonexistent_note(client):
    response = client.put(
        "/notes/999",
        json={
            "title": "Updated title",
            "content": "Updated content"
        }
    )

    assert response.status_code == 404

    assert response.json() == {
        "detail": "note not found"
    }