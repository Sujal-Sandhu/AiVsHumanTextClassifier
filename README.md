# LinguaLens — AI vs Human Text Classifier

A production-ready web application that analyzes 8 linguistic dimensions to classify text as AI-generated or human-written.

## Features

- **8 Linguistic Signals**: Burstiness, Perplexity Proxy, Type-Token Ratio, Transition Phrase Density, Hedge Word Ratio, Paragraph Uniformity, Personal Pronoun Ratio, Punctuation Density
- **Confidence Scores**: Probability bars for AI vs Human
- **Top Signal Explanations**: Which features drove the prediction
- **REST API**: POST `/analyze` endpoint for programmatic use
- **Dark Editorial UI**: Beautiful, professional interface

---

## Quickstart (Local)

### 1. Clone / unzip the project

```bash
cd ai_text_classifier
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the development server

```bash
python app.py
```

Visit: http://localhost:5000

---

## Deploy to Render (Free Hosting)

1. Push this folder to a GitHub repo
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. Set:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Environment**: Python 3
5. Deploy — your app will be live in ~2 minutes

---

## Deploy to Railway

```bash
npm install -g @railway/cli
railway login
railway init
railway up
```

---

## Deploy to Heroku

```bash
heroku create your-app-name
git push heroku main
```

The `Procfile` is already included.

---

## Deploy to PythonAnywhere

1. Upload the zip to PythonAnywhere Files
2. Unzip: `unzip ai_text_classifier.zip`
3. In the Web tab → Add new web app → Flask
4. Set source directory to `/home/yourusername/ai_text_classifier`
5. Set WSGI file to point to `app:app`

---

## API Usage

### POST /analyze

```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text to analyze here..."}'
```

**Response:**
```json
{
  "prediction": "AI",
  "confidence": 87.3,
  "ai_probability": 87.3,
  "human_probability": 12.7,
  "explanation": "This text appears highly likely to be AI-generated...",
  "top_signals": [...],
  "features": {
    "burstiness": 0.18,
    "type_token_ratio": 0.41,
    "perplexity_proxy": 0.38,
    "transition_phrase_density": 0.42,
    ...
  }
}
```

---

## Linguistic Signals Explained

| Signal | What it measures | AI pattern |
|--------|-----------------|------------|
| **Burstiness** | Sentence length variance | Low — AI writes uniformly |
| **Perplexity Proxy** | Word choice entropy | Low — AI picks predictable words |
| **Type-Token Ratio** | Vocabulary diversity | Low — AI repeats vocabulary |
| **Transition Phrase Density** | "Furthermore", "Moreover" etc. | High — AI over-structures |
| **Hedge Word Ratio** | "Generally", "typically" etc. | High — AI balances excessively |
| **Paragraph Uniformity** | Paragraph length variance | Low — AI makes equal paragraphs |
| **Personal Pronoun Ratio** | I/me/my frequency | Low — AI avoids first-person |
| **Punctuation Density** | Em-dashes, ellipses, parens | Low — AI uses sparse punctuation |

---

## Project Structure

```
ai_text_classifier/
├── app.py                     # Flask application entry point
├── requirements.txt           # Python dependencies
├── Procfile                   # For Heroku / Render deployment
├── utils/
│   ├── __init__.py
│   ├── linguistic_features.py # Feature extraction engine
│   └── classifier.py          # Weighted classifier logic
├── templates/
│   ├── index.html             # Main analyzer page
│   └── about.html             # About / methodology page
└── static/
    ├── css/style.css          # Stylesheet
    └── js/app.js              # Frontend logic
```

---

## Extending with a Transformer Model

To upgrade from heuristic to ML-based classification:

```python
# Install: pip install transformers torch
from transformers import pipeline

classifier = pipeline(
    "text-classification",
    model="roberta-base-openai-detector"  # or fine-tune your own
)

result = classifier("Your text here")
# Returns: [{'label': 'Fake', 'score': 0.95}]
```

Fine-tune on a labeled dataset using HuggingFace Trainer API for best results.

---

## License

MIT — free to use, modify, and deploy.
