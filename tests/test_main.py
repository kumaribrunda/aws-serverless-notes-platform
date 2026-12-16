
import boto3
import pytest

from moto import mock_aws
from fastapi.testclient import TestClient
from app.main import app
import app.dynamodb as dynamodb_module


@pytest.fixture
def client(monkeypatch):
    with mock_aws():

        dynamodb = boto3.resource(
            "dynamodb",
            region_name="ap-south-1"
        )

        test_table = dynamodb.create_table(
            TableName="notes",
            KeySchema=[
                {"AttributeName": "id", "KeyType": "HASH"}
            ],
            AttributeDefinitions=[
                {"AttributeName": "id", "AttributeType": "S"}
            ],
            BillingMode="PAY_PER_REQUEST"
        )

        # Connect the application to the mocked DynamoDB table
        monkeypatch.setattr(
            dynamodb_module,
            "table",
            test_table
        )

        with TestClient(app) as test_client:
            yield test_client


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Hello! My Cloud DevOps project is running."
    }


def test_create_note(client):
    response = client.post(
        "/notes",
        json={
            "title": "Learn Python",
            "content": "Understanding automated testing"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "note created successfully"
    assert isinstance(data["id"], str)

    get_response = client.get(f"/notes/{data['id']}")

    assert get_response.status_code == 200
    assert get_response.json()["note"]["title"] == "Learn Python"


def test_get_notes(client):
    created = client.post(
        "/notes",
        json={
            "title": "Learn FastAPI",
            "content": "Understanding GET requests"
        }
    ).json()

    response = client.get("/notes")

    assert response.status_code == 200
    assert len(response.json()["notes"]) == 1
    assert response.json()["notes"][0]["id"] == created["id"]
    assert response.json()["notes"][0]["title"] == "Learn FastAPI"


def test_get_note(client):
    created = client.post(
        "/notes",
        json={
            "title": "Learn DynamoDB",
            "content": "Understanding database queries"
        }
    ).json()

    response = client.get(f"/notes/{created['id']}")

    assert response.status_code == 200
    assert response.json()["note"]["title"] == "Learn DynamoDB"


def test_update_note(client):
    created = client.post(
        "/notes",
        json={
            "title": "Learn Python",
            "content": "Basic concepts"
        }
    ).json()

    note_id = created["id"]

    response = client.put(
        f"/notes/{note_id}",
        json={
            "title": "Learn FastAPI",
            "content": "Understanding PUT requests"
        }
    )

    assert response.status_code == 200

    get_response = client.get(f"/notes/{note_id}")

    assert get_response.json()["note"]["title"] == "Learn FastAPI"
    assert get_response.json()["note"]["content"] == "Understanding PUT requests"




def test_get_nonexistent_note(client):
    response = client.get("/notes/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "note not found"
    }


def test_delete_nonexistent_note(client):
    response = client.delete("/notes/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "note not found"
    }


def test_update_nonexistent_note(client):
    response = client.put(
        "/notes/does-not-exist",
        json={
            "title": "Updated title",
            "content": "Updated content"
        }
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "note not found"
    }
