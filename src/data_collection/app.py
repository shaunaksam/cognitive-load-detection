"""
Data Collection Web Application
Collects keystroke data for training the cognitive load detection model
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import (
    DATA_COLLECTION, RAW_DATA_DIR, COGNITIVE_STATES,
    TYPING_TASKS, LOGGING_CONFIG
)
import logging.config

# Configure logging
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

app = Flask(__name__, 
            template_folder='../../templates',
            static_folder='../../static')
CORS(app)

# Session storage
active_sessions = {}


@app.route('/')
def index():
    """Main data collection interface"""
    return render_template('data_collection.html', 
                         cognitive_states=COGNITIVE_STATES,
                         typing_tasks=TYPING_TASKS)


@app.route('/api/start_session', methods=['POST'])
def start_session():
    """Start a new data collection session"""
    try:
        data = request.json
        session_id = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        
        active_sessions[session_id] = {
            'session_id': session_id,
            'user_id': data.get('user_id', 'anonymous'),
            'cognitive_state': data.get('cognitive_state', 'focused'),
            'task_text': data.get('task_text', ''),
            'start_time': datetime.now().isoformat(),
            'keystrokes': [],
            'metadata': data.get('metadata', {})
        }
        
        logger.info(f"Started session {session_id} for state: {data.get('cognitive_state')}")
        
        return jsonify({
            'status': 'success',
            'session_id': session_id
        })
    
    except Exception as e:
        logger.error(f"Error starting session: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/record_keystroke', methods=['POST'])
def record_keystroke():
    """Record a single keystroke event"""
    try:
        data = request.json
        session_id = data.get('session_id')
        
        if session_id not in active_sessions:
            return jsonify({'status': 'error', 'message': 'Invalid session'}), 400
        
        keystroke = {
            'timestamp': data.get('timestamp'),
            'key': data.get('key'),
            'key_code': data.get('key_code'),
            'event_type': data.get('event_type'),  # 'keydown' or 'keyup'
            'is_backspace': data.get('is_backspace', False),
            'is_special': data.get('is_special', False),
        }
        
        active_sessions[session_id]['keystrokes'].append(keystroke)
        
        return jsonify({'status': 'success'})
    
    except Exception as e:
        logger.error(f"Error recording keystroke: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/end_session', methods=['POST'])
def end_session():
    """End session and save data"""
    try:
        data = request.json
        session_id = data.get('session_id')
        
        if session_id not in active_sessions:
            return jsonify({'status': 'error', 'message': 'Invalid session'}), 400
        
        session_data = active_sessions[session_id]
        session_data['end_time'] = datetime.now().isoformat()
        session_data['typed_text'] = data.get('typed_text', '')
        session_data['user_feedback'] = data.get('user_feedback', {})
        
        # Calculate basic statistics
        keystrokes = session_data['keystrokes']
        session_data['statistics'] = {
            'total_keystrokes': len(keystrokes),
            'backspace_count': sum(1 for k in keystrokes if k.get('is_backspace')),
            'duration_seconds': data.get('duration_seconds', 0),
        }
        
        # Save to file
        filename = f"session_{session_id}.json"
        filepath = RAW_DATA_DIR / filename
        
        with open(filepath, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        logger.info(f"Saved session {session_id} with {len(keystrokes)} keystrokes")
        
        # Remove from active sessions
        del active_sessions[session_id]
        
        return jsonify({
            'status': 'success',
            'message': f'Session saved successfully',
            'keystroke_count': len(keystrokes),
            'filepath': str(filepath)
        })
    
    except Exception as e:
        logger.error(f"Error ending session: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/sessions/count', methods=['GET'])
def get_session_count():
    """Get count of saved sessions by cognitive state"""
    try:
        session_files = list(RAW_DATA_DIR.glob('session_*.json'))
        
        counts = {state: 0 for state in COGNITIVE_STATES}
        
        for filepath in session_files:
            with open(filepath, 'r') as f:
                data = json.load(f)
                state = data.get('cognitive_state', 'unknown')
                if state in counts:
                    counts[state] += 1
        
        return jsonify({
            'status': 'success',
            'total_sessions': len(session_files),
            'by_state': counts
        })
    
    except Exception as e:
        logger.error(f"Error getting session count: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


if __name__ == '__main__':
    logger.info("Starting Data Collection Server")
    app.run(
        host=DATA_COLLECTION['host'],
        port=DATA_COLLECTION['port'],
        debug=DATA_COLLECTION['debug']
    )
