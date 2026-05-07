"""
AI Evaluation Engine
TF-IDF + Cosine Similarity (sklearn preferred, pure-Python fallback).
"""
import re
import math

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

STOP_WORDS = {
    "a","an","the","is","are","was","were","be","been","being","have","has",
    "had","do","does","did","will","would","could","should","may","might",
    "shall","can","need","dare","ought","used","to","of","in","for","on",
    "with","at","by","from","as","into","through","during","before","after",
    "above","below","between","out","off","over","under","then","once","and",
    "but","or","nor","so","yet","both","either","neither","not","only","own",
    "same","than","too","very","just","because","if","while","although",
    "though","since","unless","until","whenever","wherever","it","its","this",
    "that","these","those","i","me","my","myself","we","our","you","your",
    "he","him","his","she","her","they","them","their","what","which","who",
}


def _preprocess(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = [w for w in text.split() if w not in STOP_WORDS and len(w) > 1]
    return " ".join(tokens)


def _tf(text: str) -> dict:
    words = text.split()
    freq: dict = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    total = len(words) or 1
    return {w: c / total for w, c in freq.items()}


def _idf(docs: list) -> dict:
    N = len(docs)
    all_words = set(w for d in docs for w in d.split())
    idf = {}
    for w in all_words:
        df = sum(1 for d in docs if w in d.split())
        idf[w] = math.log((N + 1) / (df + 1)) + 1
    return idf


def _tfidf_vector(text: str, idf: dict) -> dict:
    tf = _tf(text)
    return {w: tf[w] * idf.get(w, 1) for w in tf}


def _cosine(v1: dict, v2: dict) -> float:
    common = set(v1) & set(v2)
    if not common:
        return 0.0
    dot = sum(v1[w] * v2[w] for w in common)
    mag1 = math.sqrt(sum(x ** 2 for x in v1.values()))
    mag2 = math.sqrt(sum(x ** 2 for x in v2.values()))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)


def _fallback_similarity(answer: str, model: str) -> float:
    a_proc = _preprocess(answer)
    m_proc = _preprocess(model)
    idf = _idf([a_proc, m_proc])
    v1 = _tfidf_vector(a_proc, idf)
    v2 = _tfidf_vector(m_proc, idf)
    return _cosine(v1, v2)


def evaluate_answer(candidate_answer: str, model_answer: str):
    """Returns (score_out_of_10, cosine_similarity_0_to_1)."""
    if not candidate_answer or len(candidate_answer.strip()) < 5:
        return 0.0, 0.0

    a_proc = _preprocess(candidate_answer)
    m_proc = _preprocess(model_answer)

    if SKLEARN_AVAILABLE:
        try:
            vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
            matrix = vectorizer.fit_transform([a_proc, m_proc])
            similarity = float(cosine_similarity(matrix[0], matrix[1])[0][0])
        except Exception:
            similarity = _fallback_similarity(candidate_answer, model_answer)
    else:
        similarity = _fallback_similarity(candidate_answer, model_answer)

    model_keywords = set(_preprocess(model_answer).split())
    answer_words = set(_preprocess(candidate_answer).split())
    keyword_coverage = (
        len(model_keywords & answer_words) / len(model_keywords)
        if model_keywords else 0.0
    )

    combined = (0.7 * similarity) + (0.3 * keyword_coverage)
    score_10 = round(min(combined * 10, 10.0), 2)
    return score_10, round(similarity, 4)


def calculate_score(answers) -> tuple:
    """Returns (total_score, percentage)."""
    if not answers:
        return 0.0, 0.0
    total = sum(a.score for a in answers)
    max_score = len(answers) * 10
    percentage = round((total / max_score) * 100, 1)
    return round(total, 2), percentage


def generate_feedback(percentage: float, answers) -> str:
    weak = [a for a in answers if a.score < 4]
    medium = [a for a in answers if 4 <= a.score < 7]
    strong = [a for a in answers if a.score >= 7]

    lines = []
    if percentage >= 80:
        lines.append("🌟 Excellent performance! You demonstrated strong knowledge across most topics.")
    elif percentage >= 60:
        lines.append("👍 Good performance! You have a solid foundation with room for improvement.")
    elif percentage >= 40:
        lines.append("📚 Average performance. Focus on strengthening your conceptual understanding.")
    else:
        lines.append("⚠️ Below average. Significant improvement needed across core areas.")

    lines.append(
        f"\nScore Summary: {percentage}% — {len(strong)} strong, {len(medium)} average, {len(weak)} weak answers"
    )
    if strong:
        lines.append(f"\n✅ Strong answers ({len(strong)}): You answered these questions well.")
    if weak:
        lines.append(
            f"\n❌ Areas needing improvement ({len(weak)} questions): Review these topics thoroughly."
        )
    if percentage < 60:
        lines.append(
            "\n📌 Recommendation: Study core concepts, practice articulating ideas clearly, and use real-world examples in your answers."
        )
    else:
        lines.append(
            "\n📌 Recommendation: Keep practicing — add specific technical details and concrete examples to reach your full potential."
        )

    return "\n".join(lines)
