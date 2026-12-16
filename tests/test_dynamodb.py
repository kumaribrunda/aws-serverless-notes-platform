import boto3
from moto import mock_aws
import os
import app.dynamodb as dynamodb_module


@mock_aws
def test_create_dynamodb_table():
    dynamodb = boto3.resource(
        "dynamodb",
        region_name = "ap-south-1"
    )

    table = dynamodb.create_table(
        TableName = "notes",
        KeySchema =[
            {
                "AttributeName" : "id",
                "KeyType" : "HASH"
            }
        ],
        AttributeDefinitions= [
            {
                "AttributeName" :"id",
                "AttributeType": "S"
            }
        ],
        BillingMode ="PAY_PER_REQUEST"
    )

    assert table.table_status =="ACTIVE"
    assert table.name == "notes"


    table.put_item(
        Item = {
            "id" : "1",
            "title" : "learning AWS",
            "content": "understanding dynamodb"
        }
    )

    response = table.get_item(
        Key= {"id":"1"}
    )

@mock_aws
def test_dynamodb_module(monkeypatch):
    monkeypatch.setenv("AWS_REGION","ap-south-1")
    monkeypatch.setenv("DYNAMODB_TABLE","notes")

    from app.dynamodb import (
    create_note,
    get_note,
    get_all_notes,
    update_note,
    delete_note
)
    dynamodb = boto3.resource(
        "dynamodb",
        region_name ="ap-south-1"
    )

    dynamodb.create_table(
        TableName="notes",
        KeySchema=[
            {"AttributeName": "id", "KeyType": "HASH"}
        ],
        AttributeDefinitions=[
            {"AttributeName": "id", "AttributeType": "S"}
        ],
        BillingMode="PAY_PER_REQUEST"
    )

   
    note = {
        "id": "1",
        "title": "Learning DynamoDB",
        "content": "Testing our database module"
    }
    test_table = dynamodb.Table("notes")
    
    monkeypatch.setattr(
            dynamodb_module,
            "table",
            test_table
        )

    create_note(note)

    retrieved_note = get_note("1")
    assert retrieved_note == note

    all_notes = get_all_notes()

    assert len(all_notes) ==1
    assert all_notes[0]["title"] == "Learning DynamoDB"

    updated_note = update_note(
        "1",
        "AWS Learning",
        "Understanding DynamoDB CRUD"
    )

    assert updated_note["title"] == "AWS Learning"
    assert updated_note["content"] == "Understanding DynamoDB CRUD"

    # Delete the note
    delete_note("1")

    # Verify deletion
    assert get_note("1") is None
