"""
Linguistic Feature Extraction
Analyzes text for AI vs Human writing signals:
- Perplexity proxy (vocabulary predictability)
- Burstiness (sentence length variance)
- Type-Token Ratio
- Punctuation density
- Hedge word frequency
- Structural uniformity
- Stopword ratio
- Average word length
- Paragraph coherence
- Transition phrase density
"""

import re
import math
import string
from collections import Counter


# Common AI "filler" and transition phrases
AI_TRANSITION_PHRASES = [
    "furthermore", "moreover", "in addition", "additionally", "consequently",
    "therefore", "thus", "hence", "nevertheless", "nonetheless", "however",
    "on the other hand", "in conclusion", "to summarize", "in summary",
    "it is important to note", "it is worth noting", "it should be noted",
    "in this context", "with that said", "that being said", "first and foremost",
    "last but not least", "all in all", "as a result", "due to the fact",
    "in order to", "it can be seen", "it is clear that", "this demonstrates",
    "this illustrates", "this highlights", "this underscores", "this emphasizes"
]

# Hedge words common in AI text
HEDGE_WORDS = [
    "generally", "typically", "often", "usually", "commonly", "frequently",
    "sometimes", "occasionally", "perhaps", "possibly", "potentially", "likely",
    "arguably", "seemingly", "apparently", "presumably", "relatively", "fairly",
    "quite", "rather", "somewhat", "various", "numerous", "several", "certain",
    "particular", "specific", "significant", "substantial", "considerable"
]

# Common English stopwords
STOPWORDS = set([
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "he", "him", "his", "himself", "she", "her", "hers",
    "herself", "it", "its", "itself", "they", "them", "their", "theirs",
    "themselves", "what", "which", "who", "whom", "this", "that", "these",
    "those", "am", "is", "are", "was", "were", "be", "been", "being", "have",
    "has", "had", "having", "do", "does", "did", "doing", "a", "an", "the",
    "and", "but", "if", "or", "because", "as", "until", "while", "of", "at",
    "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "when", "where", "why", "how", "all", "both",
    "each", "few", "more", "most", "other", "some", "such", "no", "nor", "not",
    "only", "own", "same", "so", "than", "too", "very", "s", "t", "just",
    "don", "should", "now", "will", "can", "could", "would", "may", "might"
])


def tokenize_sentences(text: str) -> list:
    """Split text into sentences."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 5]


def tokenize_words(text: str) -> list:
    """Tokenize text into words."""
    text_lower = text.lower()
    words = re.findall(r'\b[a-z]+\b', text_lower)
    return words


def compute_burstiness(sentence_lengths: list) -> float:
    """
    Burstiness: variance in sentence length.
    AI text tends to be uniform; human text varies more.
    Returns 0-1 where higher = more bursty (more human-like).
    """
    if len(sentence_lengths) < 2:
        return 0.5
    mean = sum(sentence_lengths) / len(sentence_lengths)
    if mean == 0:
        return 0.5
    variance = sum((l - mean) ** 2 for l in sentence_lengths) / len(sentence_lengths)
    std_dev = math.sqrt(variance)
    cv = std_dev / mean  # Coefficient of variation
    # Normalize: human CV typically 0.4-0.8, AI 0.1-0.3
    normalized = min(cv / 0.8, 1.0)
    return round(normalized, 4)


def compute_ttr(words: list) -> float:
    """
    Type-Token Ratio: unique words / total words.
    Lower TTR can indicate repetitive AI text.
    """
    if not words:
        return 0.0
    unique = len(set(words))
    total = len(words)
    # Adjust for text length (longer texts naturally have lower TTR)
    adjusted = unique / math.sqrt(total) if total > 0 else 0
    return round(min(adjusted / 10, 1.0), 4)


def compute_perplexity_proxy(words: list) -> float:
    """
    Proxy for perplexity using word frequency distribution.
    AI tends to use more common/predictable words.
    Higher entropy = more surprising word choices = more human-like.
    """
    if len(words) < 10:
        return 0.5
    freq = Counter(words)
    total = len(words)
    probs = [count / total for count in freq.values()]
    # Shannon entropy
    entropy = -sum(p * math.log2(p) for p in probs if p > 0)
    # Normalize (typical range 4-8 bits)
    normalized = min((entropy - 2) / 6, 1.0)
    return round(max(normalized, 0.0), 4)


def compute_punctuation_density(text: str, word_count: int) -> float:
    """
    Punctuation density: special chars per word.
    Humans use more varied punctuation (em-dashes, ellipses, etc.).
    """
    if word_count == 0:
        return 0.0
    special = len(re.findall(r'[—–…;:()\[\]"\'!?]', text))
    density = special / word_count
    return round(min(density, 1.0), 4)


def compute_hedge_ratio(words: list) -> float:
    """
    Fraction of words that are hedge words.
    AI uses many hedges to appear balanced.
    """
    if not words:
        return 0.0
    hedge_count = sum(1 for w in words if w in HEDGE_WORDS)
    ratio = hedge_count / len(words)
    return round(min(ratio * 10, 1.0), 4)  # Scale for visibility


def compute_transition_density(text: str, sentence_count: int) -> float:
    """
    AI transition phrase density per sentence.
    AI loves "Furthermore", "Moreover", "In conclusion"...
    """
    if sentence_count == 0:
        return 0.0
    text_lower = text.lower()
    count = sum(1 for phrase in AI_TRANSITION_PHRASES if phrase in text_lower)
    density = count / sentence_count
    return round(min(density, 1.0), 4)


def compute_avg_word_length(words: list) -> float:
    """Average word length. AI tends to use longer, formal words."""
    if not words:
        return 0.0
    avg = sum(len(w) for w in words) / len(words)
    return round(avg, 4)


def compute_stopword_ratio(words: list) -> float:
    """
    Ratio of stopwords to total words.
    Humans use more function words naturally.
    """
    if not words:
        return 0.0
    stop_count = sum(1 for w in words if w in STOPWORDS)
    return round(stop_count / len(words), 4)


def compute_paragraph_uniformity(text: str) -> float:
    """
    How uniform are paragraph lengths?
    AI paragraphs tend to be suspiciously equal in length.
    Lower score = more uniform = more AI-like.
    """
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    if len(paragraphs) < 2:
        paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
    if len(paragraphs) < 2:
        return 0.5
    lengths = [len(p) for p in paragraphs]
    mean = sum(lengths) / len(lengths)
    if mean == 0:
        return 0.5
    variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
    cv = math.sqrt(variance) / mean
    return round(min(cv, 1.0), 4)


def compute_personal_pronoun_ratio(words: list) -> float:
    """
    First-person pronoun usage.
    Humans use more "I", "my", "me" in essays.
    """
    first_person = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours"}
    if not words:
        return 0.0
    count = sum(1 for w in words if w in first_person)
    ratio = count / len(words)
    return round(min(ratio * 20, 1.0), 4)


def extract_features(text: str) -> dict:
    """
    Extract all linguistic features from text.
    Returns a dictionary of feature scores.
    """
    sentences = tokenize_sentences(text)
    words = tokenize_words(text)
    sentence_lengths = [len(tokenize_words(s)) for s in sentences]

    features = {
        # Core signals
        'burstiness': compute_burstiness(sentence_lengths),
        'type_token_ratio': compute_ttr(words),
        'perplexity_proxy': compute_perplexity_proxy(words),
        'punctuation_density': compute_punctuation_density(text, len(words)),
        'hedge_word_ratio': compute_hedge_ratio(words),
        'transition_phrase_density': compute_transition_density(text, len(sentences)),
        'paragraph_uniformity': compute_paragraph_uniformity(text),
        'personal_pronoun_ratio': compute_personal_pronoun_ratio(words),

        # Metadata
        'avg_word_length': compute_avg_word_length(words),
        'stopword_ratio': compute_stopword_ratio(words),
        'word_count': len(words),
        'sentence_count': len(sentences),
        'avg_sentence_length': round(sum(sentence_lengths) / len(sentence_lengths), 2) if sentence_lengths else 0,
    }

    return features
