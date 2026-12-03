from flask import Flask, render_template, request
import re
from collections import Counter

app = Flask(__name__)


STOP_WORDS = {
    "the", "is", "a", "an", "and", "or", "but", "to", "of",
    "in", "on", "for", "with", "this", "that", "it", "as",
    "at", "by", "from", "be", "are", "was", "were", "has",
    "have", "had", "i", "you", "he", "she", "we", "they",
    "my", "your", "our", "their", "me", "us", "them",
    "about", "can", "will", "would", "should", "do", "does",
    "did", "not", "so", "if", "than", "then", "also"
}


POSITIVE_WORDS = {
    "good", "great", "excellent", "amazing", "happy",
    "successful", "success", "love", "best", "helpful",
    "easy", "positive", "wonderful", "improve", "improved"
}


NEGATIVE_WORDS = {
    "bad", "poor", "terrible", "sad", "failure", "fail",
    "difficult", "problem", "problems", "hate", "negative",
    "worse", "worst", "hard", "error", "errors"
}


def clean_text(text):
    """Clean and tokenize text."""
    words = re.findall(r"\b[a-zA-Z]+\b", text.lower())
    return words


def extract_keywords(text):
    """Return the most common meaningful words."""
    words = clean_text(text)

    meaningful_words = [
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    ]

    frequency = Counter(meaningful_words)

    return frequency.most_common(5)


def analyze_sentiment(text):
    """Perform simple word-based sentiment analysis."""
    words = clean_text(text)

    positive_count = sum(
        1 for word in words if word in POSITIVE_WORDS
    )

    negative_count = sum(
        1 for word in words if word in NEGATIVE_WORDS
    )

    if positive_count > negative_count:
        return "Positive"
    elif negative_count > positive_count:
        return "Negative"
    else:
        return "Neutral"


def create_summary(text):
    """Create a simple extractive summary."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    if len(sentences) <= 2:
        return text.strip()

    keywords = dict(extract_keywords(text))

    scored_sentences = []

    for sentence in sentences:
        words = clean_text(sentence)

        score = sum(
            keywords.get(word, 0)
            for word in words
        )

        scored_sentences.append((score, sentence))

    scored_sentences.sort(reverse=True)

    summary = [sentence for _, sentence in scored_sentences[:2]]

    return " ".join(summary)


@app.route("/", methods=["GET", "POST"])
def index():

    result = None

    if request.method == "POST":

        text = request.form.get("text", "").strip()

        if text:

            words = clean_text(text)

            keywords = extract_keywords(text)

            result = {
                "word_count": len(words),
                "character_count": len(text),
                "sentiment": analyze_sentiment(text),
                "keywords": keywords,
                "summary": create_summary(text)
            }

    return render_template(
        "index.html",
        result=result
    )


if __name__ == "__main__":
    app.run(debug=True)