# AI Workout Recommender - Fitness Web Application

A modern, interactive fitness web application that provides personalized workout and nutrition recommendations, an exercise library, AI chatbot, weather widget, and more. Built with FastAPI backend and React frontend.

**Repository:** [https://github.com/PranjalNG/AI-Workout-Recommender.git](https://github.com/PranjalNG/AI-Workout-Recommender.git)


## Features

- **Authentication**: Secure login/signup with JWT (FastAPI backend, React frontend)
- **User Profile**: Enter your weight, height, age, gender, goals, experience, and medical conditions
- **Personalized Recommendations**: Get a one-week plan with daily exercises and Indian meal suggestions, tailored to your profile and goals
- **Exercise Library**: Browse exercises by category and view detailed instructions
- **AI Chatbot**: Floating chatbot for fitness Q&A (rule-based responses, optional Cohere API integration)
- **Weather Widget**: See real-time weather and time in the app (requires OpenWeather API key)
- **Modern UI/UX**: Beautiful, responsive design with Material-UI
- **ML/AI Integration**: Workout recommender using MetaMotion sensor data (accelerometer and gyroscope)
- **Local Profile Storage**: Your profile is saved for seamless experience

## Project Structure

```
Workout AI/
├── backend/                # FastAPI backend (authentication, recommendations API)
│   ├── main.py            # Main FastAPI application
│   ├── auth.py            # Authentication utilities
│   └── requirements.txt   # Python dependencies
├── frontend/               # React frontend (user interface)
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── data/          # Exercise and meal data
│   │   └── ...
│   └── package.json       # Node dependencies
├── src/                    # ML/AI modules
│   ├── recommender.py     # Workout recommendation engine
│   ├── data_processor.py  # Data processing utilities
│   └── api.py             # Alternative API implementation
├── data/                   # Data for ML/AI
│   ├── raw/               # Raw MetaMotion sensor data
│   └── processed/         # Processed data
├── notebooks/              # Jupyter notebooks for data analysis
├── synopsis/               # Project documentation
└── README.md               # This file
```

## ⚡ Quick Start

**Easiest Way:**
1. Double-click `activate_venv.bat` (first time only)
2. Double-click `start_backend.bat`
3. Double-click `start_frontend.bat`
4. Open http://localhost:3000 in browser

**For detailed instructions, see:** `explanation/04_HOW_TO_RUN.txt`

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Node.js 14 or higher
- npm or yarn

> **📚 Don't know these technologies?** Check `explanation/02_TECHNOLOGIES_USED.txt`

### Backend Setup (FastAPI)

1. Navigate to the project root directory:
   ```bash
   cd "Workout AI"
   ```

2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install Python dependencies:
   ```bash
   pip install -r backend/requirements.txt
   # Or install from root requirements.txt:
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root (optional, for API keys):
   ```env
   COHERE_API_KEY=your_cohere_api_key_here
   OPENWEATHER_API_KEY=your_openweather_api_key_here
   SECRET_KEY=your-secret-key-change-in-production
   ```
   Note: The app works without API keys (uses rule-based responses for chatbot and weather is optional).

5. Run the FastAPI server:
   ```bash
   # Option 1: Using run_server.py
   python run_server.py
   
   # Option 2: Direct uvicorn command
   cd backend
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

   The backend will be available at `http://localhost:8000`

### Frontend Setup (React)

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the React development server:
   ```bash
   npm start
   ```

4. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Usage

1. **Sign Up/Login**: Create an account or log in with existing credentials
2. **Complete Profile**: Enter your weight, height, age, gender, goals, experience level, and any medical conditions
3. **Get Recommendations**: View your personalized weekly workout and meal plan
4. **Explore Exercises**: Browse the exercise library by category
5. **Chat with AI**: Ask fitness-related questions using the chatbot
6. **Check Weather**: View real-time weather information (requires API key)

## API Endpoints

### Authentication
- `POST /api/signup` - User registration
- `POST /api/login` - User login
- `GET /api/profile` - Get user profile (requires authentication)
- `POST /api/profile` - Update user profile (requires authentication)

### Recommendations
- `GET /api/recommendations` - Get personalized weekly plan (requires authentication)
- `POST /api/recommendations` - Get recommendations from profile data (no authentication required)

### Exercises
- `GET /api/exercises/categories` - Get exercise categories
- `GET /api/exercises/available` - Get available exercises
- `GET /api/exercises/{exercise_name}` - Get exercise data

### Other
- `POST /api/chat` - Chat with AI assistant
- `GET /api/weather` - Get weather information (requires API key)

## Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Optional: Cohere API for enhanced chatbot (uses rule-based if not provided)
COHERE_API_KEY=your_cohere_api_key_here

# Optional: OpenWeather API for weather widget
OPENWEATHER_API_KEY=your_openweather_api_key_here

# Required for production: JWT secret key
SECRET_KEY=your-secret-key-change-in-production
```

## Data

The project includes MetaMotion sensor data (accelerometer and gyroscope) for various exercises:
- Bench press
- Squats
- Deadlifts
- Overhead press (OHP)
- Rows
- Rest positions

This data can be used for ML/AI model training and exercise form analysis.

## Development

### Running Tests
```bash
# Backend tests
pytest

# Frontend tests
cd frontend
npm test
```

### Code Formatting
```bash
# Backend
black backend/

# Frontend
cd frontend
npm run format
```

## Troubleshooting

1. **Backend won't start**: Make sure all dependencies are installed and the virtual environment is activated
2. **Frontend won't connect to backend**: Check that the backend is running on port 8000 and CORS is enabled
3. **Authentication errors**: Verify that SECRET_KEY is set in environment variables
4. **Weather widget not working**: Check that OPENWEATHER_API_KEY is set in .env file

## Documentation

Project documentation is available in the `explanation/` folder.

## 👥 Team Members

This project was developed by:

| Name | Role |
|------|------|
| **Pranjal Nath Goswami** | Project Leader |
| **Manas Bhaisora** | Team Member |
| **Abhishek Bhatt** | Team Member |
| **Deepak Balodi** | Team Member |

### Project Leader
- **Pranjal Nath Goswami** - Led the project development, architecture design, and integration

### Contributors
- **Manas Bhaisora** - Contributed to project development
- **Abhishek Bhatt** - Contributed to project development
- **Deepak Balodi** - Contributed to project development

> This project is part of a PBL (Project-Based Learning) assignment.

For detailed contributor information, see [CONTRIBUTORS.md](CONTRIBUTORS.md)

## Contributing

Pull requests and suggestions are welcome! Please make sure to:
1. Follow the existing code style
2. Add tests for new features
3. Update documentation as needed

## License

This project is part of a PBL (Project-Based Learning) assignment.

## Acknowledgments

- MetaMotion sensor data for exercise analysis
- FastAPI for the backend framework
- React and Material-UI for the frontend
- OpenWeather API for weather data
- Cohere for AI chatbot capabilities (optional)
