from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
import bcrypt
import os
import json
from dotenv import load_dotenv
import ollama

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-here')

# MongoDB Connection
client = MongoClient('mongodb+srv://Nishanth:Nishi@cluster0.inph6za.mongodb.net/')
db = client['mental_health_db']

# Chat History JSON file
CHAT_HISTORY_FILE = 'chat_history.json'

def load_chat_history():
    """Load chat history from JSON file"""
    if not os.path.exists(CHAT_HISTORY_FILE):
        return {}
    
    try:
        with open(CHAT_HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}

def save_chat_history(history):
    """Save chat history to JSON file"""
    try:
        with open(CHAT_HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except IOError:
        print("Error saving chat history")

def add_chat_message(user_id, user_message, bot_response):
    """Add a chat message to history"""
    history = load_chat_history()
    user_str = str(user_id)
    
    if user_str not in history:
        history[user_str] = []
    
    history[user_str].append({
        'timestamp': datetime.now().isoformat(),
        'user_message': user_message,
        'bot_response': bot_response
    })
    
    # Keep only last 50 messages per user to prevent file from getting too large
    if len(history[user_str]) > 50:
        history[user_str] = history[user_str][-50:]
    
    save_chat_history(history)

def get_user_chat_history(user_id):
    """Get chat history for a specific user"""
    history = load_chat_history()
    return history.get(str(user_id), [])

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.email = user_data['email']
        self.name = user_data['name']

@login_manager.user_loader
def load_user(user_id):
    user_data = db.users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

# Routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user already exists
        if db.users.find_one({'email': email}):
            flash('Email already registered!')
            return redirect(url_for('register'))
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Create user
        user = {
            'name': name,
            'email': email,
            'password': hashed_password,
            'created_at': datetime.now()
        }
        
        db.users.insert_one(user)
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        print(f"Login attempt - Email: {email}")  # Debug line
        
        user = db.users.find_one({'email': email})
        
        if user:
            print(f"User found: {user['email']}")  # Debug line
            if bcrypt.checkpw(password.encode('utf-8'), user['password']):
                print("Password correct, logging in...")  # Debug line
                user_obj = User(user)
                login_user(user_obj)
                return redirect(url_for('dashboard'))
            else:
                print("Password incorrect")  # Debug line
        else:
            print("User not found")  # Debug line
        
        return render_template('login.html', error='Invalid email or password')
    
    return render_template('login.html')

def calculate_current_status(mood_entries):
    """Calculate current mental health status based on recent mood entries"""
    if not mood_entries:
        return "No Data"
    
    # Get the most recent mood entry
    recent_mood = mood_entries[0].get('mood', '').lower() if mood_entries else ''
    
    # Map moods to status categories
    positive_moods = ['happy', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'good']
    neutral_moods = ['okay', 'fine', 'neutral', 'alright', 'decent', 'average']
    negative_moods = ['sad', 'anxious', 'stressed', 'depressed', 'angry', 'frustrated', 'bad', 'terrible']
    
    if recent_mood in positive_moods:
        return "Good"
    elif recent_mood in neutral_moods:
        return "Fair"
    elif recent_mood in negative_moods:
        return "Needs Attention"
    else:
        # If mood doesn't match known categories, show the actual mood
        return recent_mood.title() if recent_mood else "No Data"

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get user's mood entries
    mood_entries = list(db.mood_entries.find({'user_id': current_user.id}).sort('date', -1).limit(30))
    assessment_results = list(db.assessments.find({'user_id': current_user.id}).sort('date', -1).limit(3))
    
    # Calculate day streak based on consecutive mood entries
    day_streak = calculate_day_streak(mood_entries)
    
    # Calculate current status based on recent mood entries
    current_status = calculate_current_status(mood_entries)
    
    return render_template('dashboard.html', mood_entries=mood_entries, assessment_results=assessment_results, day_streak=day_streak, current_status=current_status)

@app.route('/self_assessment')
@login_required
def self_assessment():
    return render_template('self_assessment.html')

@app.route('/submit_assessment', methods=['POST'])
@login_required
def submit_assessment():
    answers = request.form.to_dict()
    
    # Calculate stress score (simplified)
    stress_score = 0
    for key, value in answers.items():
        if key.startswith('q'):
            stress_score += int(value)
    
    assessment = {
        'user_id': current_user.id,
        'answers': answers,
        'stress_score': stress_score,
        'date': datetime.now(),
        'recommendation': get_stress_recommendation(stress_score)
    }
    
    db.assessments.insert_one(assessment)
    flash('Assessment completed successfully!')
    return redirect(url_for('dashboard'))

@app.route('/mood_tracker')
@login_required
def mood_tracker():
    return render_template('mood_tracker.html')

@app.route('/track_mood', methods=['POST'])
@login_required
def track_mood():
    mood = request.form['mood']
    notes = request.form.get('notes', '')
    
    # Check if user already submitted mood today
    today = datetime.now().date()
    existing_entry = db.mood_entries.find_one({
        'user_id': current_user.id,
        'date': {
            '$gte': datetime(today.year, today.month, today.day),
            '$lt': datetime(today.year, today.month, today.day + 1)
        }
    })
    
    if existing_entry:
        # Update existing entry instead of creating new one
        db.mood_entries.update_one(
            {'_id': existing_entry['_id']},
            {'$set': {'mood': mood, 'notes': notes, 'updated_at': datetime.now()}}
        )
        flash('Mood updated successfully!')
    else:
        # Create new entry
        mood_entry = {
            'user_id': current_user.id,
            'mood': mood,
            'notes': notes,
            'date': datetime.now()
        }
        db.mood_entries.insert_one(mood_entry)
        flash('Mood tracked successfully!')
    
    return redirect(url_for('dashboard'))

@app.route('/stress_relief')
@login_required
def stress_relief():
    return render_template('stress_relief.html')

@app.route('/chatbot')
@login_required
def chatbot():
    # Return fresh chat interface - history is available via button
    return render_template('chatbot.html')

@app.route('/get_chat_history')
@login_required
def get_chat_history_route():
    """API endpoint to get chat history"""
    history = get_user_chat_history(current_user.id)
    return jsonify({'history': history})

@app.route('/delete_conversation', methods=['POST'])
@login_required
def delete_conversation():
    """Delete a specific conversation from chat history"""
    data = request.get_json()
    message_index = data.get('index', 0)
    
    # Get user's chat history
    history = get_user_chat_history(current_user.id)
    
    if not history or message_index >= len(history):
        return jsonify({'success': False, 'error': 'Invalid conversation index'})
    
    try:
        # Remove the specific conversation
        del history[message_index]
        
        # Save updated history
        user_history = load_chat_history()
        user_str = str(current_user.id)
        user_history[user_str] = history
        save_chat_history(user_history)
        
        return jsonify({'success': True})
        
    except Exception as e:
        print(f"Error deleting conversation: {e}")
        return jsonify({'success': False, 'error': 'Failed to delete conversation'})

@app.route('/continue_conversation', methods=['POST'])
@login_required
def continue_conversation():
    """Continue conversation with context from previous message"""
    data = request.get_json()
    message_index = data.get('index', 0)
    
    # Get user's chat history
    history = get_user_chat_history(current_user.id)
    
    if not history or message_index >= len(history):
        return jsonify({'error': 'Invalid conversation index'})
    
    # Get the specific conversation context
    context_message = history[message_index]
    
    # Create a context-aware prompt for Ollama
    system_prompt = f"""You are a compassionate mental health support chatbot for students. Your role is to:
    - Listen actively and empathetically
    - Provide supportive and encouraging responses
    - Suggest healthy coping strategies
    - Guide students toward professional help when needed
    - Be warm, caring, and understanding
    - Never give medical advice or diagnoses
    - Keep responses concise and supportive
    - Focus on student mental health concerns like stress, anxiety, academic pressure
    
    CONTEXT: You're continuing a previous conversation. The user previously said: "{context_message['user_message']}"
    Your previous response was: "{context_message['bot_response']}"
    
    Current context: You're continuing this conversation. Acknowledge the previous context naturally and be ready to discuss related topics."""
    
    try:
        # Test different Ollama configurations
        try:
            # Try default port first
            response = ollama.chat(
                model='phi3',
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': "I'm ready to continue our conversation."}
                ]
            )
        except:
            # Try port 11435 if default fails
            response = ollama.chat(
                model='phi3',
                host='http://127.0.0.1:11435',
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': "I'm ready to continue our conversation."}
                ]
            )
        
        bot_response = response['message']['content']
        return jsonify({'response': bot_response})
        
    except Exception as e:
        print(f"Ollama error in continue conversation: {e}")
        fallback_response = "I'm ready to continue our conversation. What would you like to discuss next?"
        return jsonify({'response': fallback_response})

@app.route('/chatbot_response', methods=['POST'])
@login_required
def chatbot_response():
    user_message = request.form['message']
    print(f"User message: {user_message}")  # Debug line
    
    # Create a mental health focused prompt for Ollama phi3
    system_prompt = """You are a compassionate mental health support chatbot for students. Your role is to:
    - Listen actively and empathetically
    - Provide supportive and encouraging responses
    - Suggest healthy coping strategies
    - Guide students toward professional help when needed
    - Be warm, caring, and understanding
    - Never give medical advice or diagnoses
    - Keep responses concise and supportive
    - Focus on student mental health concerns like stress, anxiety, academic pressure
    
    Current context: You're chatting with a student who may be experiencing stress, anxiety, or other mental health concerns."""
    
    try:
        print("Attempting Ollama connection...")  # Debug line
        
        # Test different Ollama configurations
        try:
            # Try default port first
            response = ollama.chat(
                model='phi3',
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_message}
                ]
            )
        except:
            # Try port 11435 if default fails
            response = ollama.chat(
                model='phi3',
                host='http://127.0.0.1:11435',
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_message}
                ]
            )
        
        bot_response = response['message']['content']
        print(f"Ollama response: {bot_response}")  # Debug line
        
        # Save chat to history
        add_chat_message(current_user.id, user_message, bot_response)
        
    except Exception as e:
        # Show the actual error to help debug
        print(f"Ollama error details: {e}")
        print("Make sure Ollama is running with: ollama serve")
        print("And phi3 model is installed with: ollama pull phi3")
        
        # Return error message that shows what's wrong
        bot_response = f"I'm having trouble connecting to my AI brain right now. Please make sure Ollama is running with 'ollama serve' and the phi3 model is installed. Error: {str(e)[:100]}"
        
        # Save error message to history as well
        add_chat_message(current_user.id, user_message, bot_response)
    
    return jsonify({'response': bot_response})

@app.route('/resources')
@login_required
def resources():
    return render_template('resources.html')

@app.route('/emergency')
@login_required
def emergency():
    return render_template('emergency.html')

def calculate_day_streak(mood_entries):
    """Calculate consecutive day streak based on mood entries"""
    if not mood_entries:
        return 0
    
    from datetime import datetime, timedelta
    
    streak = 0
    current_date = datetime.now().date()
    
    # Sort entries by date (newest first)
    sorted_entries = sorted(mood_entries, key=lambda x: x.get('date', datetime.now()), reverse=True)
    
    for entry in sorted_entries:
        entry_date = entry.get('date')
        if isinstance(entry_date, str):
            # Convert string date to datetime object
            try:
                entry_date = datetime.strptime(entry_date, '%Y-%m-%d').date()
            except:
                continue
        elif hasattr(entry_date, 'date'):
            # Convert datetime to date
            entry_date = entry_date.date()
        elif not isinstance(entry_date, datetime):
            continue
        
        # Check if this entry is from today or a consecutive day
        if entry_date == current_date:
            streak += 1
            current_date = current_date - timedelta(days=1)
        elif entry_date == current_date:
            # Same day, continue (shouldn't happen with sorted entries)
            continue
        else:
            # Break the streak if there's a gap
            break
    
    return streak

def get_stress_recommendation(score):
    if score <= 10:
        return "Your stress levels are low. Keep maintaining your current healthy habits!"
    elif score <= 20:
        return "You have moderate stress levels. Consider trying relaxation techniques."
    else:
        return "Your stress levels are high. It's recommended to seek support from a counselor."

if __name__ == '__main__':
    print("=== Testing Ollama Connection ===")
    
    # Test Ollama connection at startup
    try:
        test_response = ollama.chat(
            model='phi3',
            messages=[{'role': 'user', 'content': 'Hello, just testing connection'}]
        )
        print("Ollama phi3 is working!")
        print(f"Test response: {test_response['message']['content']}")
    except Exception as e:
        print(f"Ollama connection failed: {e}")
        print("Please run: ollama serve")
        print("And install model: ollama pull phi3")
    
    print("=== Starting Flask App ===")
    app.run(debug=True)
