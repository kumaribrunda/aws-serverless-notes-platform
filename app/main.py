from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from uuid import uuid4

from app.dynamodb import (
    create_note as db_create_note,
    get_note as db_get_note,
    get_all_notes,
    update_note as db_update_note,
    delete_note as db_delete_note
)

app = FastAPI()

class Note(BaseModel):
    title: str
    content: str

@app.get("/")
def home():
    return {"message": "Hello! My Cloud DevOps project is running."}

@app.post("/notes")
def create_note(note: Note):
    note_id = str(uuid4())

    new_note = {
        "id": note_id,
        "title": note.title,
        "content": note.content
    }
    db_create_note(new_note)

    return{
        "message": "note created successfully",
        "id": note_id
    }

@app.get("/notes")
def get_notes():
    notes = get_all_notes()
    return {"notes": notes}

@app.get("/notes/{note_id}")
def get_note(note_id: str):
    note = db_get_note(note_id)

    if note is None:
        raise HTTPException(status_code=404, detail="note not found")
    return {"note": note}

@app.put("/notes/{note_id}")
def update_note(note_id: str, updated_note: Note):
    existing_note = db_get_note(note_id)

    if existing_note is None:
        raise HTTPException(status_code=404, detail="note not found")

    updated = db_update_note(
        note_id,
        updated_note.title,
        updated_note.content
    )

    return {
        "message": "note updated successfully",
        "note": updated
    }


@app.delete("/notes/{note_id}")
def delete_note(note_id: str):
    existing_note = db_get_note(note_id)

    if existing_note is None:
        raise HTTPException(status_code=404, detail="note not found")

    db_delete_note(note_id)

    return {"message": "note deleted successfully"}


from mangum import Mangum

handler = Mangum(app)
