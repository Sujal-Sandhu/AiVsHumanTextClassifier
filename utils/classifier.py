"""
AI vs Human Text Classifier
Weighted heuristic classifier based on linguistic fingerprint features.

Feature weights derived from linguistic research:
- Burstiness: humans write with more sentence-length variation
- Transition phrase density: AI overuses academic connectors
- Hedge word ratio: AI hedges excessively for "balance"
- Paragraph uniformity: AI produces suspiciously even paragraphs
- Personal pronoun ratio: humans write in first-person more
- Type-token ratio: humans use more varied vocabulary
- Perplexity proxy: humans make more surprising word choices
- Punctuation density: humans use richer punctuation
"""

from typing import Dict, Any


# Feature weights: positive = human signal, negative = AI signal
# Each weight represents the direction and strength of the signal
FEATURE_CONFIG = {
    'burstiness': {
        'weight': 2.5,
        'direction': 'human',  # high = human
        'threshold_ai': 0.25,
        'threshold_human': 0.50,
        'label': 'Sentence Length Variation',
        'ai_desc': 'Very uniform sentence lengths — a hallmark of AI generation',
        'human_desc': 'Natural variation in sentence lengths — suggests human writing'
    },
    'transition_phrase_density': {
        'weight': -2.8,
        'direction': 'ai',  # high = AI
        'threshold_ai': 0.15,
        'threshold_human': 0.05,
        'label': 'AI Transition Phrases',
        'ai_desc': 'Heavy use of "Furthermore", "Moreover", "In conclusion" — classic AI patterns',
        'human_desc': 'Low use of formal transition phrases'
    },
    'hedge_word_ratio': {
        'weight': -1.8,
        'direction': 'ai',  # high = AI
        'threshold_ai': 0.12,
        'threshold_human': 0.04,
        'label': 'Hedge Word Frequency',
        'ai_desc': 'Excessive hedging ("generally", "typically", "arguably") — AI balancing tactic',
        'human_desc': 'Natural use of qualifiers'
    },
    'paragraph_uniformity': {
        'weight': -1.5,
        'direction': 'ai',  # low = AI (uniform = bad)
        'threshold_ai': 0.20,
        'threshold_human': 0.50,
        'label': 'Paragraph Length Uniformity',
        'ai_desc': 'Suspiciously uniform paragraph lengths — structural AI signature',
        'human_desc': 'Natural variation in paragraph structure'
    },
    'personal_pronoun_ratio': {
        'weight': 1.8,
        'direction': 'human',  # high = human
        'threshold_ai': 0.02,
        'threshold_human': 0.06,
        'label': 'Personal Voice (I/We/My)',
        'ai_desc': 'Avoids first-person — AI tends to write impersonally',
        'human_desc': 'Uses first-person voice — indicates personal authorship'
    },
    'type_token_ratio': {
        'weight': 1.5,
        'direction': 'human',  # high = human
        'threshold_ai': 0.30,
        'threshold_human': 0.55,
        'label': 'Vocabulary Richness',
        'ai_desc': 'Repetitive vocabulary — limited lexical diversity',
        'human_desc': 'Rich, varied vocabulary — suggests authentic authorship'
    },
    'perplexity_proxy': {
        'weight': 1.2,
        'direction': 'human',  # high = human (surprising words)
        'threshold_ai': 0.35,
        'threshold_human': 0.55,
        'label': 'Word Predictability',
        'ai_desc': 'Highly predictable word choices — low perplexity score',
        'human_desc': 'Unpredictable, diverse word usage — high perplexity'
    },
    'punctuation_density': {
        'weight': 1.0,
        'direction': 'human',  # high = human
        'threshold_ai': 0.02,
        'threshold_human': 0.06,
        'label': 'Punctuation Variety',
        'ai_desc': 'Sparse punctuation — AI avoids em-dashes, ellipses, parentheses',
        'human_desc': 'Rich punctuation — natural human stylistic flourishes'
    },
}


def compute_weighted_score(features: Dict[str, Any]) -> float:
    """
    Compute a weighted score from -1 (AI) to +1 (Human).
    """
    total_weight = 0
    weighted_sum = 0

    for feature_name, config in FEATURE_CONFIG.items():
        if feature_name not in features:
            continue

        value = features[feature_name]
        weight = abs(config['weight'])
        direction = config['direction']
        t_ai = config['threshold_ai']
        t_human = config['threshold_human']

        # Normalize feature to [-1, +1] range
        if direction == 'human':
            # Higher value = more human
            if value >= t_human:
                normalized = 1.0
            elif value <= t_ai:
                normalized = -1.0
            else:
                span = t_human - t_ai
                normalized = (value - t_ai) / span * 2 - 1 if span > 0 else 0

        else:  # AI direction
            # Higher value = more AI (flip sign)
            if value >= t_ai:
                normalized = -1.0
            elif value <= t_human:
                normalized = 1.0
            else:
                span = t_ai - t_human
                normalized = -((value - t_human) / span * 2 - 1) if span > 0 else 0

        weighted_sum += normalized * weight
        total_weight += weight

    if total_weight == 0:
        return 0.0

    return weighted_sum / total_weight


def sigmoid(x: float) -> float:
    """Smooth sigmoid to convert score to probability."""
    import math
    return 1 / (1 + math.exp(-x * 4))


def classify_text(text: str, features: Dict[str, Any]) -> Dict[str, Any]:
    """
    Classify text as AI or Human generated.
    Returns prediction, confidence, and probabilities.
    """
    score = compute_weighted_score(features)  # -1 to +1
    human_prob = sigmoid(score)
    ai_prob = 1 - human_prob

    prediction = 'HUMAN' if human_prob >= 0.5 else 'AI'
    confidence = max(human_prob, ai_prob)

    # Determine top signals
    top_signals = get_top_signals(features, prediction)

    return {
        'prediction': prediction,
        'confidence': round(confidence * 100, 1),
        'ai_probability': round(ai_prob * 100, 1),
        'human_probability': round(human_prob * 100, 1),
        'raw_score': round(score, 4),
        'top_signals': top_signals
    }


def get_top_signals(features: Dict[str, Any], prediction: str) -> list:
    """Get the top 3 features driving the prediction."""
    signal_scores = []

    for feature_name, config in FEATURE_CONFIG.items():
        if feature_name not in features:
            continue

        value = features[feature_name]
        direction = config['direction']
        t_ai = config['threshold_ai']
        t_human = config['threshold_human']

        # Calculate how strongly this feature points AI or Human
        if direction == 'human':
            if value >= t_human:
                strength = (value - t_human + 0.1)
                points_to = 'HUMAN'
            elif value <= t_ai:
                strength = (t_ai - value + 0.1)
                points_to = 'AI'
            else:
                strength = 0
                points_to = 'NEUTRAL'
        else:
            if value >= t_ai:
                strength = (value - t_ai + 0.1)
                points_to = 'AI'
            elif value <= t_human:
                strength = (t_human - value + 0.1)
                points_to = 'HUMAN'
            else:
                strength = 0
                points_to = 'NEUTRAL'

        if points_to != 'NEUTRAL':
            signal_scores.append({
                'feature': feature_name,
                'label': config['label'],
                'points_to': points_to,
                'strength': strength,
                'value': value,
                'description': config['ai_desc'] if points_to == 'AI' else config['human_desc']
            })

    # Sort by strength and take top 4
    signal_scores.sort(key=lambda x: x['strength'], reverse=True)
    return signal_scores[:4]


def get_feature_explanation(features: Dict[str, Any], result: Dict[str, Any]) -> str:
    """Generate a natural language explanation of the classification."""
    prediction = result['prediction']
    confidence = result['confidence']
    top_signals = result['top_signals']

    conf_word = "highly" if confidence > 85 else ("moderately" if confidence > 65 else "slightly")

    if prediction == 'AI':
        intro = f"This text appears {conf_word} likely to be AI-generated ({confidence}% confidence)."
    else:
        intro = f"This text appears {conf_word} likely to be human-written ({confidence}% confidence)."

    if top_signals:
        signal_parts = []
        for sig in top_signals[:2]:
            signal_parts.append(sig['description'])
        signals_text = " ".join(signal_parts)
        return f"{intro} {signals_text}"

    return intro
