// Data Collection JavaScript

let sessionId = null;
let sessionStartTime = null;
let timerInterval = null;
let keystrokeCount = 0;
let backspaceCount = 0;
let keyPressStartTimes = {};

const TYPING_TASKS = {
    focused: [
        "The quick brown fox jumps over the lazy dog near the riverbank.",
        "Machine learning enables computers to learn from data without explicit programming.",
        "Artificial intelligence transforms how we interact with technology every day.",
    ],
    stressed: [
        "Type as fast as you can: Innovation drives progress in modern society.",
        "Quick typing test: Technology connects people across the globe instantly.",
        "Speed challenge: Data science reveals patterns hidden in information.",
    ],
    fatigued: [
        "Continue typing this long passage about the importance of rest and recovery in maintaining productivity and mental health over extended periods of work.",
        "Type this extended text discussing how prolonged computer use affects concentration and the value of regular breaks.",
        "Complete this lengthy paragraph about sustainable work practices and managing cognitive resources effectively.",
    ]
};

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    loadSessionStats();
    setupEventListeners();
});

function setupEventListeners() {
    document.getElementById('startButton').addEventListener('click', startSession);
    document.getElementById('finishButton').addEventListener('click', finishSession);
    document.getElementById('newSessionButton').addEventListener('click', resetToSetup);
    
    // Typing input listeners
    const typingInput = document.getElementById('typingInput');
    typingInput.addEventListener('keydown', handleKeyDown);
    typingInput.addEventListener('keyup', handleKeyUp);
}

async function loadSessionStats() {
    try {
        const response = await fetch('/api/sessions/count');
        const data = await response.json();
        
        if (data.status === 'success') {
            document.getElementById('totalSessions').textContent = data.total_sessions;
            document.getElementById('focusedCount').textContent = data.by_state.focused || 0;
            document.getElementById('stressedCount').textContent = data.by_state.stressed || 0;
            document.getElementById('fatiguedCount').textContent = data.by_state.fatigued || 0;
        }
    } catch (error) {
        console.error('Error loading session stats:', error);
    }
}

async function startSession() {
    const userId = document.getElementById('userId').value || 'anonymous';
    const cognitiveState = document.getElementById('cognitiveState').value;
    
    // Get random task for selected state
    const tasks = TYPING_TASKS[cognitiveState];
    const taskText = tasks[Math.floor(Math.random() * tasks.length)];
    
    try {
        const response = await fetch('/api/start_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: userId,
                cognitive_state: cognitiveState,
                task_text: taskText,
                metadata: {
                    browser: navigator.userAgent,
                    screen_size: `${window.screen.width}x${window.screen.height}`
                }
            })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            sessionId = data.session_id;
            sessionStartTime = Date.now();
            keystrokeCount = 0;
            backspaceCount = 0;
            
            // Show typing section
            document.getElementById('setupSection').style.display = 'none';
            document.getElementById('typingSection').style.display = 'block';
            document.getElementById('taskText').textContent = taskText;
            document.getElementById('typingInput').value = '';
            document.getElementById('typingInput').focus();
            
            // Start timer
            startTimer();
        }
    } catch (error) {
        console.error('Error starting session:', error);
        alert('Error starting session. Please try again.');
    }
}

function startTimer() {
    timerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - sessionStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('timer').textContent = 
            `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    }, 1000);
}

function handleKeyDown(event) {
    const timestamp = Date.now();
    const key = event.key;
    const keyCode = event.keyCode;
    
    // Track key press start time for calculating dwell time
    keyPressStartTimes[keyCode] = timestamp;
    
    const isBackspace = key === 'Backspace';
    const isSpecial = event.ctrlKey || event.altKey || event.metaKey || 
                      key.length > 1 && !isBackspace;
    
    if (isBackspace) {
        backspaceCount++;
        document.getElementById('backspaceCount').textContent = backspaceCount;
    }
    
    keystrokeCount++;
    document.getElementById('keystrokeCount').textContent = keystrokeCount;
    
    // Send keystroke data
    recordKeystroke({
        timestamp: timestamp,
        key: key,
        key_code: keyCode,
        event_type: 'keydown',
        is_backspace: isBackspace,
        is_special: isSpecial
    });
}

function handleKeyUp(event) {
    const timestamp = Date.now();
    const keyCode = event.keyCode;
    
    // Calculate dwell time if we have the keydown timestamp
    let dwellTime = 0;
    if (keyPressStartTimes[keyCode]) {
        dwellTime = timestamp - keyPressStartTimes[keyCode];
        delete keyPressStartTimes[keyCode];
    }
    
    recordKeystroke({
        timestamp: timestamp,
        key: event.key,
        key_code: keyCode,
        event_type: 'keyup',
        dwell_time: dwellTime,
        is_backspace: event.key === 'Backspace',
        is_special: event.key.length > 1 && event.key !== 'Backspace'
    });
    
    // Update accuracy (simple calculation)
    updateAccuracy();
}

async function recordKeystroke(keystrokeData) {
    try {
        await fetch('/api/record_keystroke', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: sessionId,
                ...keystrokeData
            })
        });
    } catch (error) {
        console.error('Error recording keystroke:', error);
    }
}

function updateAccuracy() {
    const typedText = document.getElementById('typingInput').value;
    const targetText = document.getElementById('taskText').textContent;
    
    if (typedText.length === 0) {
        document.getElementById('accuracy').textContent = '100%';
        return;
    }
    
    let matches = 0;
    const minLength = Math.min(typedText.length, targetText.length);
    
    for (let i = 0; i < minLength; i++) {
        if (typedText[i] === targetText[i]) {
            matches++;
        }
    }
    
    const accuracy = Math.round((matches / typedText.length) * 100);
    document.getElementById('accuracy').textContent = `${accuracy}%`;
}

async function finishSession() {
    clearInterval(timerInterval);
    
    const durationSeconds = Math.floor((Date.now() - sessionStartTime) / 1000);
    const typedText = document.getElementById('typingInput').value;
    const cognitiveState = document.getElementById('cognitiveState').value;
    
    try {
        const response = await fetch('/api/end_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: sessionId,
                typed_text: typedText,
                duration_seconds: durationSeconds,
                user_feedback: {
                    perceived_difficulty: 'medium',  // Could add UI element for this
                }
            })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            // Show completion section
            document.getElementById('typingSection').style.display = 'none';
            document.getElementById('completionSection').style.display = 'block';
            
            // Update summary
            document.getElementById('finalKeystrokeCount').textContent = keystrokeCount;
            document.getElementById('finalDuration').textContent = 
                `${Math.floor(durationSeconds / 60)}m ${durationSeconds % 60}s`;
            document.getElementById('finalState').textContent = 
                cognitiveState.charAt(0).toUpperCase() + cognitiveState.slice(1);
            
            // Reload stats
            await loadSessionStats();
        }
    } catch (error) {
        console.error('Error finishing session:', error);
        alert('Error saving session. Please try again.');
    }
}

function resetToSetup() {
    document.getElementById('completionSection').style.display = 'none';
    document.getElementById('setupSection').style.display = 'block';
    document.getElementById('typingInput').value = '';
    keystrokeCount = 0;
    backspaceCount = 0;
    document.getElementById('keystrokeCount').textContent = '0';
    document.getElementById('backspaceCount').textContent = '0';
    document.getElementById('accuracy').textContent = '100%';
}
