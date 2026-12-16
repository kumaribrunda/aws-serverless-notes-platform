import boto3
import os

dynamodb = boto3.resource(
         "dynamodb",
        region_name = os.getenv("AWS_REGION", "ap-south-1")
    )

table_name = os.getenv("DYNAMODB_TABLE","notes")
table = dynamodb.Table(table_name)




def create_note(note):

    table.put_item(
        Item={
            "id": note["id"],
            "title": note["title"],
            "content": note["content"]
        }
    )

def get_note(note_id):


    response = table.get_item(
        Key= {"id" :note_id}
    )

    return response.get("Item")

def get_all_notes():
    response = table.scan()
    return response["Items"]

def update_note(note_id, title, content):
    response = table.update_item(
        Key={"id": note_id},
        UpdateExpression="SET title = :title, content = :content",
        ExpressionAttributeValues={
            ":title": title,
            ":content": content
        },
        ReturnValues="ALL_NEW"
    )

    print("UPDATE RESPONSE:", response)

    return response.get("Attributes")

def delete_note(note_id):
    table.delete_item(
        Key={"id": note_id}
    )