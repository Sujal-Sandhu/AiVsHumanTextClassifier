/* LinguaLens — Frontend Analyzer */

const SAMPLE_AI = `Artificial intelligence has fundamentally transformed the landscape of modern education. Furthermore, it is important to note that the integration of AI tools in academic settings presents both significant opportunities and considerable challenges. Moreover, educators must carefully consider the implications of these technological advancements on student learning outcomes.

In this context, the role of critical thinking becomes increasingly significant. It is worth noting that students who develop strong analytical skills are generally better equipped to navigate the complexities of an AI-driven world. Additionally, institutions that embrace technology-enhanced learning environments typically demonstrate higher levels of student engagement and academic achievement.

In conclusion, the relationship between artificial intelligence and education is multifaceted and requires ongoing evaluation. It should be noted that various stakeholders, including educators, administrators, and policymakers, must collaborate to ensure that AI tools are implemented in ways that support rather than undermine the educational mission. Furthermore, continued research in this area is essential for developing evidence-based approaches to AI integration in academic settings.`;

const SAMPLE_HUMAN = `I started thinking about this problem last Tuesday, when my advisor sent back my draft with three pages of red ink. Honestly, I wanted to throw my laptop out the window.

The thing is — AI has crept into everything I do, and I'm not sure I noticed it happening. It started small: fixing typos, then suggesting sentences, then... writing entire paragraphs while I sort of approved them. When did I stop being the author of my own work?

My roommate Priya said something that stuck with me: "It's not about whether the machine can write. It's about whether *you* can." And I think she's right? But also: where's the line? 

I used spell-check for years without feeling like a cheater. Is Grammarly different? Is GPT different? I genuinely don't know. What I do know is that the essay I submitted last semester — the one I'm most proud of — I wrote alone, at 2am, in a panic, with bad coffee. And it shows. And somehow that's the point.`;

const FEATURE_LABELS = {
  burstiness: { name: 'Burstiness', note: 'Sentence length variation', humanGood: true },
  type_token_ratio: { name: 'Vocabulary Richness', note: 'Unique word diversity', humanGood: true },
  perplexity_proxy: { name: 'Word Predictability', note: 'Vocabulary entropy score', humanGood: true },
  punctuation_density: { name: 'Punctuation Variety', note: 'Non-standard punctuation', humanGood: true },
  hedge_word_ratio: { name: 'Hedge Word Use', note: 'Balancing qualifiers', humanGood: false },
  transition_phrase_density: { name: 'AI Transitions', note: 'Furthermore, Moreover...', humanGood: false },
  paragraph_uniformity: { name: 'Paragraph Variation', note: 'Structural diversity', humanGood: true },
  personal_pronoun_ratio: { name: 'Personal Voice', note: 'I/me/my frequency', humanGood: true },
};

// ---- DOM refs ----
const textInput = document.getElementById('textInput');
const charCount = document.getElementById('charCount');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultPlaceholder = document.getElementById('resultPlaceholder');
const resultContent = document.getElementById('resultContent');
const featuresSection = document.getElementById('featuresSection');

// ---- Sample buttons ----
document.querySelectorAll('.sample-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    textInput.value = btn.dataset.type === 'ai' ? SAMPLE_AI : SAMPLE_HUMAN;
    updateCharCount();
    textInput.focus();
  });
});

// ---- Char counter & button state ----
function updateCharCount() {
  const len = textInput.value.length;
  charCount.textContent = len.toLocaleString();
  analyzeBtn.disabled = len < 50 || len > 10000;
}
textInput.addEventListener('input', updateCharCount);

// ---- Analyze ----
analyzeBtn.addEventListener('click', async () => {
  const text = textInput.value.trim();
  if (!text) return;

  setLoading(true);

  try {
    const resp = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
    const data = await resp.json();

    if (!resp.ok) {
      showError(data.error || 'Analysis failed. Please try again.');
      return;
    }

    renderResult(data);
  } catch (err) {
    showError('Network error. Please check your connection and try again.');
  } finally {
    setLoading(false);
  }
});

function setLoading(loading) {
  if (loading) {
    analyzeBtn.innerHTML = `<div class="loading-spinner"></div><span class="btn-text">Analyzing…</span>`;
    analyzeBtn.disabled = true;
  } else {
    analyzeBtn.innerHTML = `<span class="btn-text">Analyze Text</span><span class="btn-arrow">→</span>`;
    analyzeBtn.disabled = textInput.value.length < 50;
  }
}

function showError(msg) {
  resultPlaceholder.classList.add('hidden');
  resultContent.classList.add('hidden');
  const existing = document.querySelector('.error-banner');
  if (existing) existing.remove();
  const banner = document.createElement('div');
  banner.className = 'error-banner';
  banner.textContent = msg;
  document.getElementById('resultPanel').prepend(banner);
}

function renderResult(data) {
  // Remove errors
  document.querySelectorAll('.error-banner').forEach(e => e.remove());

  // Show content
  resultPlaceholder.classList.add('hidden');
  resultContent.classList.remove('hidden');
  resultContent.classList.add('fade-in-up');

  const isAI = data.prediction === 'AI';

  // Verdict
  document.getElementById('verdictLabel').textContent = 'VERDICT';
  const badge = document.getElementById('verdictBadge');
  badge.textContent = isAI ? 'AI Generated' : 'Human Written';
  badge.className = 'verdict-badge ' + (isAI ? 'ai' : 'human');
  document.getElementById('verdictConfidence').textContent =
    `${data.confidence}% confidence`;

  // Probability bar
  const humanPct = data.human_probability;
  const aiPct = data.ai_probability;
  document.getElementById('probBarHuman').style.width = humanPct + '%';
  document.getElementById('probBarAI').style.width = aiPct + '%';
  document.getElementById('humanProb').textContent = humanPct;
  document.getElementById('aiProb').textContent = aiPct;

  // Explanation
  document.getElementById('resultExplanation').textContent = data.explanation;

  // Signals
  renderSignals(data.top_signals);

  // Features grid
  renderFeatures(data.features);
}

function renderSignals(signals) {
  const container = document.getElementById('signalsList');
  container.innerHTML = '';
  signals.forEach(sig => {
    const isAI = sig.points_to === 'AI';
    const div = document.createElement('div');
    div.className = 'signal-item ' + (isAI ? 'ai-signal' : 'human-signal');
    div.innerHTML = `
      <span class="signal-icon">${isAI ? '⚠' : '✓'}</span>
      <div class="signal-text">
        <strong>${sig.label}</strong>
        ${sig.description}
      </div>
    `;
    container.appendChild(div);
  });
}

function renderFeatures(features) {
  featuresSection.style.display = 'block';
  featuresSection.classList.add('fade-in-up');
  const grid = document.getElementById('featuresGrid');
  grid.innerHTML = '';

  const displayFeatures = [
    'burstiness', 'type_token_ratio', 'perplexity_proxy',
    'punctuation_density', 'hedge_word_ratio', 'transition_phrase_density',
    'paragraph_uniformity', 'personal_pronoun_ratio'
  ];

  displayFeatures.forEach(key => {
    const val = features[key];
    if (val === undefined) return;
    const meta = FEATURE_LABELS[key] || { name: key, note: '', humanGood: true };
    const pct = Math.round(Math.min(val * 100, 100));
    const isHumanSignal = meta.humanGood ? val > 0.4 : val < 0.08;
    const color = isHumanSignal ? 'var(--accent-green)' : 'var(--accent-red)';
    const displayVal = val < 1 ? (val * 100).toFixed(1) + '%' : val.toFixed(2);

    const card = document.createElement('div');
    card.className = 'feature-card';
    card.innerHTML = `
      <div class="feature-card-name">${meta.name}</div>
      <div class="feature-card-value" style="color:${color}">${displayVal}</div>
      <div class="feature-card-bar">
        <div class="feature-card-fill" style="width:${pct}%; background:${color}"></div>
      </div>
      <div class="feature-card-note">${meta.note}</div>
    `;
    grid.appendChild(card);
  });
}
