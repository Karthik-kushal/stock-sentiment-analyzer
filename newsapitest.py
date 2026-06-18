import os
import requests
from groq import Groq
from dotenv import load_dotenv

# -----------------------------
# Load Environment Variables
# -----------------------------
load_dotenv()

NEWS_API_KEY = os.getenv("API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not NEWS_API_KEY:
    print("ERROR: NEWSAPI_KEY not found in .env")
    exit()

if not GROQ_API_KEY:
    print("ERROR: GROQ_API_KEY not found in .env")
    exit()

# -----------------------------
# Initialize Groq Client
# -----------------------------
client = Groq(api_key=GROQ_API_KEY)

# -----------------------------
# User Input
# -----------------------------
company = input("Enter Company Name: ")

# -----------------------------
# Fetch News
# -----------------------------
url = (
    f"https://newsapi.org/v2/everything?"
    f"q={company}&"
    f"sortBy=publishedAt&"
    f"language=en&"
    f"apiKey={NEWS_API_KEY}"
)

response = requests.get(url)
data = response.json()

# Check for NewsAPI errors
if data.get("status") != "ok":
    print("News API Error:")
    print(data)
    exit()

articles = data.get("articles", [])

if not articles:
    print("No news articles found.")
    exit()

# -----------------------------
# Sentiment Analysis Function
# -----------------------------
def analyze_sentiment(headline):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a financial sentiment analyzer."
                },
                {
                    "role": "user",
                    "content": f"""
Analyze the sentiment of this stock market news headline.

Headline:
{headline}

Respond with ONLY one word:
Positive
Negative
Neutral
"""
                }
            ]
        )

        sentiment = response.choices[0].message.content.strip()

        # Cleanup just in case
        sentiment = sentiment.replace(".", "").capitalize()

        if sentiment not in ["Positive", "Negative", "Neutral"]:
            sentiment = "Neutral"

        return sentiment

    except Exception as e:
        print("Groq API Error:", e)
        return "Neutral"

# -----------------------------
# Sentiment Scores
# -----------------------------
score_map = {
    "Positive": 1,
    "Negative": -1,
    "Neutral": 0
}

total_score = 0
positive_count = 0
negative_count = 0
neutral_count = 0

print("\n" + "=" * 80)
print(f"LATEST NEWS FOR {company.upper()}")
print("=" * 80)

# Analyze first 10 headlines
for article in articles[:1]:

    headline = article.get("title", "No Title")

    sentiment = analyze_sentiment(headline)

    score = score_map[sentiment]

    total_score += score

    if sentiment == "Positive":
        positive_count += 1
    elif sentiment == "Negative":
        negative_count += 1
    else:
        neutral_count += 1

    print(f"\nHeadline : {headline}")
    print(f"Sentiment: {sentiment}")
    print(f"Score    : {score}")
    print("-" * 80)

# -----------------------------
# Final Analysis
# -----------------------------
max_score = len(articles[:1])

sentiment_percentage = ((total_score + max_score) / (2 * max_score)) * 100

print("\n" + "=" * 80)
print("FINAL SENTIMENT ANALYSIS")
print("=" * 80)

print(f"Positive News : {positive_count}")
print(f"Negative News : {negative_count}")
print(f"Neutral News  : {neutral_count}")

print(f"\nTotal Score   : {total_score}")
print(f"Sentiment %   : {sentiment_percentage:.2f}%")

if sentiment_percentage >= 70:
    verdict = "Bullish 🟢"
elif sentiment_percentage >= 40:
    verdict = "Neutral 🟡"
else:
    verdict = "Bearish 🔴"

print(f"Market View   : {verdict}")

print("=" * 80)