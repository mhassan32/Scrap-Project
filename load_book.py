from scraper import scrape_books
from db import cursor, db

books = scrape_books()

for book in books:
    cursor.execute(
        "INSERT INTO books (title, price, rating) VALUES (%s, %s, %s)",
        (book["title"], book["price"], book["rating"])
    )

db.commit()
print("✅ Books inserted successfully")
