from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.database import get_connection


app = FastAPI()

class Note(BaseModel):
    title: str
    content: str


@app.get("/")
def home():
    return {"message": "Hello! My Cloud DevOps project is running."}

@app.post("/notes")
def create_note(note: Note):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO notes(title,content) VALUES (?,?)",
        (note.title, note.content)

    )
    connection.commit()

    note_id =cursor.lastrowid
    connection.close()

    return{
        "message" : "note created successfully",
        "id": note_id,
        "note" : note
    }

@app.get("/notes")
def get_notes():
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM notes")

    notes = cursor.fetchall()

    connection.close()

    return{"notes" :[dict(note) for note in notes]}



@app.get("/notes/{note_id}")
def get_note(note_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM notes WHERE id = ?",
        (note_id,)

    )
    note = cursor.fetchone()

    connection.close()

    if note is None:
        raise HTTPException(
            status_code=404,
            detail="note not found"
        )
    return {"note" : dict(note)}


@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM notes WHERE id= ?",
        (note_id,)
    )
    connection.commit()
    rows_deleted = cursor.rowcount
    connection.close()

    if rows_deleted ==0 :
        raise HTTPException(
                status_code=404,
                detail="note not found"
            )
    return{"message" : "note deleted successfully"}

@app.put("/notes/{note_id}")
def update_note(note_id: int, updated_note: Note):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE notes SET title= ?, content=? WHERE id=?",
        (updated_note.title, updated_note.content, note_id)
    )
    connection.commit()
    rows_updated = cursor.rowcount
    connection.close()

    if rows_updated == 0:
        raise HTTPException(
                status_code=404,
                detail="note not found"
            )
    return {
        "message": " note updated successfully",
}