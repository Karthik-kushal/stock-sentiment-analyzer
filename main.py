import requests
from bs4 import BeautifulSoup

response = requests.get("https://news.ycombinator.com")

soup = BeautifulSoup(response.text, "html.parser")

headline = soup.find_all("span", class_="titleline")
print(len(headline))

for headline in headline:
    print(headline.text)
newsapi='17d54a9356f44f1dae6d1616fb198ce7'