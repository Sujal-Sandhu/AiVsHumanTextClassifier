"""
AI vs Human Text Classifier
Main Flask Application
"""

import os
import json
from flask import Flask, render_template, request, jsonify
from utils.linguistic_features import extract_features
from utils.classifier import classify_text, get_feature_explanation

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024  # 1MB max


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'No text provided'}), 400

    text = data['text'].strip()
    if len(text) < 50:
        return jsonify({'error': 'Text too short. Please provide at least 50 characters.'}), 400
    if len(text) > 10000:
        return jsonify({'error': 'Text too long. Please limit to 10,000 characters.'}), 400

    try:
        features = extract_features(text)
        result = classify_text(text, features)
        explanation = get_feature_explanation(features, result)

        return jsonify({
            'prediction': result['prediction'],
            'confidence': result['confidence'],
            'ai_probability': result['ai_probability'],
            'human_probability': result['human_probability'],
            'features': features,
            'explanation': explanation,
            'top_signals': result['top_signals']
        })
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'version': '1.0.0'})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
