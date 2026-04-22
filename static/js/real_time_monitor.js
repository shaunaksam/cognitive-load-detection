// Real-time Cognitive Load Monitor JavaScript (FIXED + HARDENED)

let updateInterval = null;
let keyPressStartTimes = {};

// ---------- helpers ----------

function get(id) {
    return document.getElementById(id);
}

function safeSetText(id, value) {
    const el = get(id);
    if (el) el.textContent = value;
}

// ---------- initialize ----------

document.addEventListener('DOMContentLoaded', async function () {
    await initializeMonitor();
    setupEventListeners();
    startPredictionUpdates();
});

async function initializeMonitor() {
    try {
        const response = await fetch('/api/init');
        const data = await response.json();

        if (data.status === 'success') {
            console.log('Monitor initialized successfully');
        } else {
            alert('Failed to initialize monitor. Please train the model first.');
        }
    } catch (error) {
        console.error('Initialization error:', error);
    }
}

// ---------- event listeners ----------

function setupEventListeners() {
    const input = get('monitorInput');

    if (!input) {
        console.error("monitorInput not found");
        return;
    }

    input.addEventListener('keydown', handleKeyDown);
    input.addEventListener('keyup', handleKeyUp);

    const resetBtn = get('resetButton');
    if (resetBtn) {
        resetBtn.addEventListener('click', resetAnalysis);
    }
}

// ---------- keystrokes ----------

function handleKeyDown(event) {
    const timestamp = Date.now();
    const key = event.key;
    const keyCode = event.keyCode;

    keyPressStartTimes[keyCode] = timestamp;

    const isBackspace = key === 'Backspace';
    const isSpecial =
        event.ctrlKey ||
        event.altKey ||
        event.metaKey ||
        (key.length > 1 && !isBackspace);

    sendKeystroke({
        timestamp,
        key,
        key_code: keyCode,
        event_type: 'keydown',
        is_backspace: isBackspace,
        is_special: isSpecial
    });
}

function handleKeyUp(event) {
    const timestamp = Date.now();
    const keyCode = event.keyCode;

    let dwellTime = 0;
    if (keyPressStartTimes[keyCode]) {
        dwellTime = timestamp - keyPressStartTimes[keyCode];
        delete keyPressStartTimes[keyCode];
    }

    sendKeystroke({
        timestamp,
        key: event.key,
        key_code: keyCode,
        event_type: 'keyup',
        dwell_time: dwellTime,
        is_backspace: event.key === 'Backspace',
        is_special: event.key.length > 1 && event.key !== 'Backspace'
    });
}

async function sendKeystroke(data) {
    try {
        await fetch('/api/keystroke', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
    } catch (error) {
        console.error('Keystroke error:', error);
    }
}

// ---------- predictions ----------

function startPredictionUpdates() {
    updateInterval = setInterval(updatePrediction, 2000);
}

async function updatePrediction() {
    try {
        const response = await fetch('/api/predict');
        const data = await response.json();

        if (data.status === 'waiting') {
            updateStateDisplay('Collecting data...', 0, 'waiting');
            return;
        }

        if (data.status === 'success') {
            const p = data.prediction;

            updateStateDisplay(p.state, p.confidence, p.state);
            updateMetrics(p.features);
            updateProbabilities(p.probabilities);
            updateFeedback(p.feedback);
        }
    } catch (error) {
        console.error('Prediction error:', error);
    }
}

// ---------- UI updates ----------

function updateStateDisplay(state, confidence, className) {
    const indicator = get('stateIndicator');
    const current = get('currentState');
    const confidenceEl = get('confidenceScore');

    if (!indicator || !current || !confidenceEl) return;

    // FIX: match CSS class names
    indicator.classList.remove(
        'state-focused',
        'state-stressed',
        'state-fatigued'
    );

    if (className !== 'waiting') {
        indicator.classList.add(`state-${className}`);
        current.textContent =
            state.charAt(0).toUpperCase() + state.slice(1);
        confidenceEl.textContent =
            `Confidence: ${(confidence * 100).toFixed(1)}%`;
    } else {
        current.textContent = state;
        confidenceEl.textContent = 'Analyzing typing patterns...';
    }
}

function updateMetrics(f) {
    if (!f) return;

    safeSetText('typingSpeed', f.typing_speed.toFixed(2));
    safeSetText('avgPause', Math.round(f.avg_pause_duration));
    safeSetText('backspaceRate', (f.backspace_rate * 100).toFixed(1) + '%');
    safeSetText('errorRate', (f.error_rate * 100).toFixed(1) + '%');
}

function updateProbabilities(p) {
    if (!p) return;

    updateBar('Focused', p.focused);
    updateBar('Stressed', p.stressed);
    updateBar('Fatigued', p.fatigued);
}

function updateBar(name, value = 0) {
    const percent = value * 100;

    const bar = get(`prob${name}`);
    const label = get(`prob${name}Value`);

    if (bar) bar.style.width = percent + '%';
    if (label) label.textContent = Math.round(percent) + '%';
}

function updateFeedback(text) {
    const box = get('feedbackBox');
    const content = get('feedbackText');

    if (!box || !content) return;

    if (text) {
        content.textContent = text;
        box.style.display = 'block';
    } else {
        box.style.display = 'none';
    }
}

// ---------- reset ----------

async function resetAnalysis() {
    try {
        await fetch('/api/reset', { method: 'POST' });

        const input = get('monitorInput');
        if (input) input.value = '';

        updateStateDisplay('Ready to analyze', 0, 'waiting');

        safeSetText('typingSpeed', '--');
        safeSetText('avgPause', '--');
        safeSetText('backspaceRate', '--');
        safeSetText('errorRate', '--');

        ['Focused', 'Stressed', 'Fatigued'].forEach(s => {
            const bar = get(`prob${s}`);
            const label = get(`prob${s}Value`);

            if (bar) bar.style.width = '33.3%';
            if (label) label.textContent = '33%';
        });

    } catch (error) {
        console.error('Reset error:', error);
    }
}
