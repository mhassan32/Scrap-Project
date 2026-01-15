from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from db import cursor, db
from auth import hash_password, verify_password

app = FastAPI()

class User(BaseModel):
    username: str
    password: str

@app.post("/register")
def register(user: User):
    hashed = hash_password(user.password)

    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (user.username, hashed)
        )
        db.commit()
        return {"message": "User registered"}
    except:
        raise HTTPException(status_code=400, detail="User already exists")

@app.post("/login")
def login(user: User):
    cursor.execute(
        "SELECT password_hash FROM users WHERE username=%s",
        (user.username,)
    )
    result = cursor.fetchone()

    if not result or not verify_password(user.password, result[0]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {"message": "Login successful"}

@app.get("/books")
def get_books():
    cursor.execute("SELECT title, price, rating FROM books")
    return cursor.fetchall()
