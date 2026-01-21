from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from db import cursor, db
from auth import hash_password, verify_password, create_token
from roles import admin_only, get_current_user

app = FastAPI()

class User(BaseModel):
    username: str
    password: str
    role: str   

class Book(BaseModel):
    title: str
    price: str
    rating: str

@app.post("/register")
def register(user: User):
    hashed = hash_password(user.password)

    if user.role not in ["admin", "worker", "client"]:
        raise HTTPException(status_code=400, detail="Invalid role")

    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
            (user.username, hashed, user.role)
        )
        db.commit()
        return {"message": f"{user.role} registered successfully"}
    except:
        raise HTTPException(status_code=400, detail="User already exists")


@app.post("/login")
def login(user: User):
    cursor.execute(
        "SELECT password_hash, role FROM users WHERE username=%s",
        (user.username,)
    )
    result = cursor.fetchone()

    if not result or not verify_password(user.password, result[0]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({
        "username": user.username,
        "role": result[1]
    })

    return {"access_token": token}

@app.get("/books")
def get_books(user=Depends(get_current_user)):

    
    if user["role"] == "admin":
        cursor.execute("SELECT title, price, rating FROM books")

    elif user["role"] == "worker":
        cursor.execute(
            """
            SELECT title, price, rating 
            FROM books 
            WHERE CAST(REPLACE(price, '£', '') AS DECIMAL(10,2)) <= 50
            """
        )
    elif user["role"] == "client":
        cursor.execute("SELECT title, rating FROM books")

    else:
        raise HTTPException(status_code=403, detail="Unauthorized role")

    return cursor.fetchall()


@app.delete("/books/{book_id}")
def delete_book(book_id: int, admin=Depends(admin_only)):
    cursor.execute("DELETE FROM books WHERE id=%s", (book_id,))
    db.commit()
    return {"message": "Book deleted"}
