import requests
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/"

def scrape_books():
    res = requests.get(URL)
    soup = BeautifulSoup(res.text, "html.parser")

    books = []
    articles = soup.find_all("article", class_="product_pod")

    for book in articles:
        title = book.h3.a["title"]
        price = book.find("p", class_="price_color").text
        rating = book.p["class"][1]

        books.append({
            "title": title,
            "price": price,
            "rating": rating
        })

    return books

print(scrape_books())