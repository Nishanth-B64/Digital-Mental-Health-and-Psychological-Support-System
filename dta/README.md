# Digital Mental Health Support System for Higher Education Students 🌿

A comprehensive web-based platform designed to support the mental well-being of higher education students through accessible digital tools and resources.

## Features

### 🧠 **User Authentication**
- Secure user registration and login system
- Confidential data storage with MongoDB
- Password protection with bcrypt encryption

### 📊 **Self-Assessment Tools**
- Comprehensive mental health questionnaires
- Stress level evaluation
- Personalized recommendations based on results
- Progress tracking over time

### 😊 **Daily Mood Tracking**
- Visual mood selection with emojis
- Optional notes for context
- Historical mood data visualization
- Pattern recognition for better self-awareness

### 🧘‍♀️ **Stress Management Tools**
- Interactive breathing exercises (Box Breathing)
- Progressive Muscle Relaxation guidance
- Mindfulness meditation techniques
- Quick stress relief strategies

### 💬 **AI Chatbot Support**
- 30+ predefined responses for common student concerns
- 24/7 availability for immediate support
- Topics include: stress, anxiety, exams, motivation, and more
- Quick topic buttons for easy access

### 📚 **Educational Resources**
- Comprehensive Stress Management Book
- Mental health tips and best practices
- Relaxation techniques library
- Effective study strategies
- Time management guidance

### 📈 **Progress Dashboard**
- Visual representation of mood trends
- Assessment result summaries
- Wellness statistics
- Quick action buttons for daily activities

### 🚨 **Emergency Support**
- 24/7 crisis hotline information
- Emergency contact resources
- Warning signs recognition
- How to help a friend guidelines

## Technology Stack

### Backend
- **Flask** (Python web framework)
- **MongoDB** (Database)
- **Flask-Login** (User authentication)
- **bcrypt** (Password hashing)

### Frontend
- **HTML5** (Structure)
- **CSS3** (Nature wellness theme design)
- **JavaScript** (Interactive features)
- **Responsive design** (Mobile-friendly)

### Database
- **MongoDB Atlas** (Cloud database)
- **Collections**: users, mood_entries, assessments

## Design Theme: Nature Wellness 🌿

### Color Palette
- **Leaf Green**: #6ABF69 (Primary)
- **Sky Blue**: #A8DADC (Secondary)
- **Light Background**: #F8F9FA (Background)
- **Dark Green**: #4A7C59 (Accent)

### Design Features
- Nature-inspired icons and elements
- Rounded cards with soft shadows
- Calm typography and spacing
- Smooth animations and transitions
- Mobile-responsive layout

## Installation

### Prerequisites
- Python 3.7+
- MongoDB account
- Git

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd digital-mental-health-support
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file:
   ```
   SECRET_KEY=your-secret-key-here
   ```

4. **Configure MongoDB**
   Update the MongoDB connection string in `app.py` if needed:
   ```python
   client = MongoClient('mongodb+srv://Nishanth:Nishi@cluster0.inph6za.mongodb.net/')
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Usage

### For Students
1. **Register** for an account to access all features
2. **Complete self-assessment** to establish baseline
3. **Track daily mood** to monitor emotional patterns
4. **Use stress relief tools** during difficult times
5. **Chat with AI bot** for immediate support
6. **Access resources** for comprehensive guidance
7. **Monitor progress** through the dashboard

### For Administrators
- Monitor user engagement through MongoDB
- Update chatbot responses in `app.py`
- Customize assessment questions as needed
- Add new resources to the resources section

## Database Schema

### Users Collection
```javascript
{
  name: String,
  email: String,
  password: String (hashed),
  created_at: Date
}
```

### Mood Entries Collection
```javascript
{
  user_id: String,
  mood: String,
  notes: String,
  date: Date
}
```

### Assessments Collection
```javascript
{
  user_id: String,
  answers: Object,
  stress_score: Number,
  date: Date,
  recommendation: String
}
```

## AI Chatbot Responses

The chatbot includes 30+ predefined responses for topics such as:
- Academic stress and exam anxiety
- Sleep issues and fatigue
- Social concerns and loneliness
- Motivation and productivity
- Time management and organization
- General wellness and self-care

## Security Features

- Password encryption with bcrypt
- Secure session management with Flask-Login
- Input validation and sanitization
- Confidential data storage
- HTTPS ready for production deployment

## Future Enhancements

- Real-time notifications and reminders
- Integration with university counseling services
- Mobile app development
- Advanced analytics and insights
- Peer support groups
- Video relaxation exercises
- Integration with fitness trackers

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For technical support or questions:
- Check the troubleshooting section
- Review the documentation
- Contact the development team

## License

This project is licensed under the MIT License.

## Acknowledgments

- Designed for higher education student mental health
- Inspired by evidence-based mental health practices
- Created with care for student well-being 🌿

---

**Remember: Your mental health matters. This tool is designed to support, not replace, professional mental health care. In case of emergency, please contact crisis services immediately.**
