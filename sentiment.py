from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text):
    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.35:
        sentiment = "Positive"
    elif compound <= -0.35:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    return {
        "sentiment": sentiment,
        "compound": compound,
        "positive": scores["pos"],
        "negative": scores["neg"],
        "neutral": scores["neu"]
    }


reviews = [
    "This product is amazing!",
    "I hate this product.",
    "The product is okay."
]

print("\nCUSTOMER SENTIMENT ANALYSIS")
print("-" * 35)

for review in reviews:
    result = analyze_sentiment(review)
    print(review, "->", result["sentiment"])