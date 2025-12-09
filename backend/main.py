from fastapi import FastAPI, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from datetime import timedelta, datetime
from typing import Optional, Dict, List
from pydantic import BaseModel
import json
import os
import jwt
import random
from passlib.context import CryptContext
import requests
from dotenv import load_dotenv

# Optional Cohere import
try:
    import cohere
    COHERE_AVAILABLE = True
except ImportError:
    COHERE_AVAILABLE = False
    print("Cohere package not installed. Chatbot will use rule-based responses only.")

from auth import (
    User, UserInDB, Token, authenticate_user, create_access_token,
    get_current_active_user, get_password_hash, get_users, save_users,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

# Load environment variables
load_dotenv()

# Debug: Print if API key is loaded
api_key = os.getenv("COHERE_API_KEY")
print("Cohere API Key loaded:", "Yes" if api_key else "No")
if not api_key:
    print("WARNING: COHERE_API_KEY not found in environment variables! Chatbot will use rule-based responses.")

# Initialize Cohere client (optional - only if API key is provided and package is available)
co = None
if api_key and COHERE_AVAILABLE:
    try:
        co = cohere.Client(api_key)
    except Exception as e:
        print(f"Error initializing Cohere client: {e}")
        co = None
elif api_key and not COHERE_AVAILABLE:
    print("Cohere API key provided but package not installed. Install with: pip install cohere")

# Weather API configuration
WEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
WEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

# ============================================================================
# CREATE FASTAPI APPLICATION
# ============================================================================
# This creates the main FastAPI app that will handle all requests
app = FastAPI(
    title="Workout AI API",
    description="Backend API for Workout AI fitness application",
    version="1.0.0"
)

# ============================================================================
# CORS (Cross-Origin Resource Sharing) MIDDLEWARE
# ============================================================================
# This allows the frontend (running on localhost:3000) to communicate
# with the backend (running on localhost:8000)
# Without this, browsers block requests between different origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

# ============================================================================
# DATA MODELS (Pydantic Models)
# ============================================================================
# These models define the structure of data that the API expects/receives
# Pydantic automatically validates the data format

class UserProfile(BaseModel):
    """
    User profile data model.
    This defines what information we store about each user.
    All fields are optional (can be None) to allow partial updates.
    """
    weight: Optional[float] = None        # User's weight in kilograms
    height: Optional[float] = None        # User's height in centimeters
    age: Optional[int] = None             # User's age
    gender: Optional[str] = None          # User's gender (Male/Female/Other)
    goals: Optional[list] = None          # List of fitness goals (e.g., ["Weight Loss"])
    experience: Optional[str] = None      # Experience level (Beginner/Intermediate/Advanced)
    medical_conditions: Optional[str] = None  # Any medical conditions (optional)

# ============================================================================
# EXERCISE DATA
# ============================================================================
# These are the exercises available in the app, grouped by category
# This data is used to generate workout recommendations
EXERCISE_CATEGORIES = {
    "Upper Body": [
        "bench", "ohp", "pushup", "dip", "shoulder_press", "lateral_raise",
        "front_raise", "tricep_extension", "tricep_pushdown", "pull_up",
        "chin_up", "row"
    ],
    "Lower Body": [
        "squat", "deadlift", "romanian_deadlift", "leg_press", "calf_raise",
        "lunges", "leg_extension", "leg_curl"
    ],
    "Core": [
        "plank", "sit_up", "russian_twist", "leg_raise", "bicycle_crunch",
        "hanging_knee_raise", "v_up", "side_plank", "toe_touch"
    ],
    "Full Body": [
        "burpee", "mountain_climber", "jumping_jack"
    ]
}

# ============================================================================
# EXERCISE API ENDPOINTS
# ============================================================================

@app.get("/api/exercises/categories")
async def get_exercise_categories():
    """
    Get all exercise categories.
    
    Returns:
        Dictionary of categories with their exercises
        Example: {"Upper Body": ["bench", "pushup", ...], ...}
    """
    return EXERCISE_CATEGORIES

@app.get("/api/exercises/available")
async def get_available_exercises():
    """
    Get list of all available exercises.
    
    Returns:
        List of exercise names from all categories
    """
    # Collect all exercises from all categories into one list
    all_exercises = []
    for exercises in EXERCISE_CATEGORIES.values():
        all_exercises.extend(exercises)
    return all_exercises

@app.get("/api/exercises/{exercise_name}")
async def get_exercise_data(exercise_name: str):
    """
    Get exercise data for a specific exercise.
    
    Args:
        exercise_name: Name of the exercise (e.g., "bench", "squat")
    
    Returns:
        Dictionary with exercise information and sensor data availability
        Note: Sensor data visualization is not currently implemented,
        but exercise instructions are available in the frontend.
    """
    # Return structured response indicating sensor data is not available
    # but exercise information (instructions, guidelines) is available in frontend
    return {
        "exercise_name": exercise_name,
        "sensor_data_available": False,
        "message": "Exercise information is available. Sensor data visualization is not available for this exercise.",
        "data": []  # Empty array for sensor data
    }

# ============================================================================
# AUTHENTICATION API ENDPOINTS
# ============================================================================

@app.post("/api/signup", response_model=Token)
async def signup(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    User registration endpoint.
    
    Args:
        form_data: Contains username and password from form
    
    Returns:
        Access token for the newly created user
    
    Process:
        1. Check if username already exists
        2. Hash the password (never store plain text!)
        3. Save user to users.json
        4. Create and return JWT token
    """
    users = get_users()
    
    # Check if username is already taken
    if form_data.username in users:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Hash the password for security (never store plain text passwords!)
    hashed_password = get_password_hash(form_data.password)
    
    # Create new user account
    users[form_data.username] = {
        "username": form_data.username,
        "hashed_password": hashed_password,
        "disabled": False  # Account is active
    }
    
    # Save updated users list to file
    save_users(users)
    
    # Create JWT token for the new user
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": form_data.username},  # "sub" = subject (username)
        expires_delta=access_token_expires
    )
    
    # Return token to frontend (user is now logged in)
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    User login endpoint.
    
    Args:
        form_data: Contains username and password from form
    
    Returns:
        Access token if credentials are valid
    
    Process:
        1. Verify username exists
        2. Check if password is correct
        3. Create and return JWT token
    """
    # Authenticate user (check username and password)
    user = authenticate_user(form_data.username, form_data.password)
    
    # If authentication fails, return error
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create JWT token for authenticated user
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},  # Store username in token
        expires_delta=access_token_expires
    )
    
    # Return token to frontend (user is now logged in)
    return {"access_token": access_token, "token_type": "bearer"}

# ============================================================================
# PROFILE API ENDPOINTS
# ============================================================================
# These endpoints handle user profile data (weight, height, goals, etc.)

# File where user profiles are stored
PROFILES_FILE = "profiles.json"

def get_profiles():
    """
    Load all user profiles from JSON file.
    
    Returns:
        Dictionary of all user profiles
        Example: {"username1": {...profile data...}, ...}
    """
    if os.path.exists(PROFILES_FILE):
        with open(PROFILES_FILE, "r") as f:
            return json.load(f)
    return {}  # Return empty dict if file doesn't exist yet

def save_profiles(profiles):
    """
    Save all user profiles to JSON file.
    
    Args:
        profiles: Dictionary containing all user profiles
    """
    with open(PROFILES_FILE, "w") as f:
        json.dump(profiles, f, indent=2)  # indent=2 makes file readable

@app.get("/api/profile")
async def get_profile(current_user: User = Depends(get_current_active_user)):
    """
    Get the current user's profile.
    
    Args:
        current_user: Automatically extracted from JWT token
    
    Returns:
        User's profile data (weight, height, goals, etc.)
        Empty dict {} if profile doesn't exist yet
    """
    profiles = get_profiles()
    # Return profile for the logged-in user, or empty dict if not found
    return profiles.get(current_user.username, {})

@app.post("/api/profile")
async def update_profile(
    profile: UserProfile,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update or create the current user's profile.
    
    Args:
        profile: User profile data (weight, height, goals, etc.)
        current_user: Automatically extracted from JWT token
    
    Returns:
        Success message
    
    Process:
        1. Load all profiles
        2. Update/create profile for current user
        3. Save all profiles back to file
    """
    profiles = get_profiles()
    
    # Update or create profile for the logged-in user
    # Convert Pydantic model to dictionary for JSON storage
    profiles[current_user.username] = profile.dict()
    
    # Save updated profiles to file
    save_profiles(profiles)
    
    return {"message": "Profile updated successfully"}

# Define chat models
class ChatMessage(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

# Enhanced fitness knowledge base with more natural responses
FITNESS_RESPONSES = {
    "workout": {
        "beginner": "Hey there! As a beginner, let's start with something manageable: \n\n1) Begin with 10-15 minutes of light cardio - walking or jogging is perfect! \n2) Then try these basic exercises: \n   - Push-ups (start with knee push-ups if needed) \n   - Bodyweight squats \n   - Lunges \n3) Do 2-3 sets of 10-12 reps for each exercise \n\nRemember to warm up for 5 minutes before starting and cool down after. How does that sound? 😊",
        "intermediate": "Great! For intermediate level, here's a solid plan: \n\n1) Start with 20-30 minutes of cardio - mix it up with running, cycling, or jumping rope \n2) Your workout should include: \n   - A mix of bodyweight exercises and light weights \n   - 3-4 sets of 12-15 reps \n   - Compound exercises like deadlifts and bench press \n\nWould you like me to break down any of these exercises in detail? 💪",
        "advanced": "Awesome! For advanced training, let's step it up: \n\n1) Begin with 30-45 minutes of varied cardio - try HIIT or circuit training \n2) Focus on: \n   - Heavy compound lifts \n   - 4-5 sets of 8-12 reps \n   - Include supersets and drop sets \n   - Progressive overload \n\nWhat specific areas would you like to focus on? 🏋️‍♂️"
    },
    "nutrition": {
        "weight_loss": "Let's talk about healthy weight loss! Here's a sustainable approach: \n\n1) Create a caloric deficit of 500 calories daily \n2) Focus on protein: aim for 1.6g per kg of bodyweight \n3) Choose complex carbs and healthy fats \n4) Stay hydrated - drink 2-3L of water daily \n\nWould you like some meal plan examples? 🥗",
        "muscle_gain": "Time to build some muscle! Here's what you need: \n\n1) Eat in a caloric surplus of 300-500 calories \n2) Load up on protein: 2g per kg of bodyweight \n3) Include complex carbs for energy \n4) Don't forget healthy fats for hormone production \n\nNeed some meal ideas to hit these targets? 💪",
        "maintenance": "Maintaining your current weight? Here's how to do it right: \n\n1) Calculate your TDEE (Total Daily Energy Expenditure) \n2) Eat at maintenance calories \n3) Balance your macros: \n   - 40% carbs \n   - 30% protein \n   - 30% fat \n4) Focus on whole, nutritious foods \n\nWould you like help calculating your TDEE? 🥑"
    },
    "form": {
        "squat": "Let's perfect your squat form! Here's the step-by-step: \n\n1) Stand with feet shoulder-width apart \n2) Keep your chest up and core tight \n3) Push your knees out in line with your toes \n4) Lower until thighs are parallel to ground \n5) Drive through your heels to stand up \n\nCommon mistakes to avoid: \n- Don't let knees cave in \n- Keep your back straight \n- Don't lift your heels \n\nWould you like me to explain any of these points in more detail? 🏋️‍♀️",
        "deadlift": "Let's master the deadlift! Here's the proper form: \n\n1) Stand with feet hip-width apart \n2) Bend at hips and knees \n3) Keep your back straight and chest up \n4) Pull the bar close to your body \n5) Drive through your heels to stand up \n\nKey tips: \n- Keep the bar close to your shins \n- Don't round your back \n- Engage your core throughout \n\nNeed any clarification on these points? 💪",
        "pushup": "Let's get your push-up form perfect! Here's how: \n\n1) Place hands slightly wider than shoulders \n2) Keep your body in a straight line \n3) Lower your chest to the ground \n4) Push through your palms to return up \n5) Keep your core tight throughout \n\nModifications if needed: \n- Start with knee push-ups \n- Use an elevated surface \n- Focus on form over reps \n\nWould you like to know about push-up variations? 🏋️‍♂️"
    },
    "motivation": [
        "Remember: Every small step you take is progress! You're doing better than you think! 💪",
        "Stay consistent - the results will come! Think about how far you've already come! 🌟",
        "Focus on progress, not perfection. Every workout makes you stronger! 🏋️‍♀️",
        "You're stronger than you think! Push through this moment, and you'll be proud you did! 💫",
        "Every workout is a victory! Keep going, you've got this! 🎯"
    ],
    "general": {
        "hi": "Hey there! 👋 I'm your fitness buddy! I can help with workout plans, nutrition advice, exercise form, and motivation. What would you like to know?",
        "help": "I'm here to help! I can assist with: \n\n1) Workout plans (beginner/intermediate/advanced) \n2) Nutrition advice \n3) Exercise form \n4) Motivation \n\nJust ask about any of these topics, and I'll guide you! 💪",
        "thanks": "You're welcome! Keep up the amazing work on your fitness journey! Remember, I'm here whenever you need help! 🌟",
        "bye": "Take care! Remember to stay active and healthy! Come back anytime you need fitness advice! 👋"
    }
}

def get_fitness_response(message: str) -> str:
    message = message.lower()
    
    # Check for general greetings and help
    if any(word in message for word in ["hi", "hello", "hey"]):
        return FITNESS_RESPONSES["general"]["hi"]
    if "help" in message:
        return FITNESS_RESPONSES["general"]["help"]
    if any(word in message for word in ["thanks", "thank you"]):
        return FITNESS_RESPONSES["general"]["thanks"]
    if any(word in message for word in ["bye", "goodbye"]):
        return FITNESS_RESPONSES["general"]["bye"]
    
    # Check for workout level
    if any(word in message for word in ["beginner", "start", "new", "first time"]):
        return FITNESS_RESPONSES["workout"]["beginner"]
    if "intermediate" in message:
        return FITNESS_RESPONSES["workout"]["intermediate"]
    if "advanced" in message:
        return FITNESS_RESPONSES["workout"]["advanced"]
    
    # Check for nutrition goals
    if any(phrase in message for phrase in ["lose weight", "weight loss", "burn fat", "slim down"]):
        return FITNESS_RESPONSES["nutrition"]["weight_loss"]
    if any(phrase in message for phrase in ["gain muscle", "build muscle", "get stronger", "bulk up"]):
        return FITNESS_RESPONSES["nutrition"]["muscle_gain"]
    if any(word in message for word in ["maintain", "maintenance", "stay same"]):
        return FITNESS_RESPONSES["nutrition"]["maintenance"]
    
    # Check for form questions
    if "squat" in message and any(word in message for word in ["form", "how to", "proper", "correct"]):
        return FITNESS_RESPONSES["form"]["squat"]
    if "deadlift" in message and any(word in message for word in ["form", "how to", "proper", "correct"]):
        return FITNESS_RESPONSES["form"]["deadlift"]
    if any(word in message for word in ["push", "pushup", "push-up"]) and any(word in message for word in ["form", "how to", "proper", "correct"]):
        return FITNESS_RESPONSES["form"]["pushup"]
    
    # Check for motivation
    if any(word in message for word in ["motivation", "tired", "hard", "difficult", "can't", "cannot", "don't want"]):
        import random
        return random.choice(FITNESS_RESPONSES["motivation"])
    
    # If no specific match, provide a helpful default response
    return "I can help you with: 1) Workout plans (beginner/intermediate/advanced) 2) Nutrition advice 3) Exercise form 4) Motivation. Just ask about any of these topics!"

@app.post("/api/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Chat with the AI fitness assistant.
    
    Args:
        message: User's chat message
    
    Returns:
        Chatbot's response based on the message
    
    Process:
        1. Receives user message
        2. Analyzes message content
        3. Matches to appropriate response from knowledge base
        4. Returns helpful fitness advice
    """
    try:
        # Get response from local fitness knowledge base
        # This is a rule-based system that matches keywords in the message
        # to appropriate responses
        response = get_fitness_response(message.message)
        
        return ChatResponse(response=response)

    except Exception as e:
        # If something goes wrong, return a default motivational message
        print("Error generating response:", str(e))
        return ChatResponse(response="I'm here to help with your fitness journey! Try asking about workouts, nutrition, or motivation. 💪")

# ============================================================================
# WEATHER API ENDPOINT
# ============================================================================
# This endpoint provides weather information for the weather widget

class WeatherResponse(BaseModel):
    """Model for weather response data"""
    temperature: float   # Temperature in Celsius
    description: str     # Weather description (e.g., "sunny", "cloudy")
    icon: str           # Weather icon code
    city: str           # City name
    time: str           # Current time

@app.get("/api/weather", response_model=WeatherResponse)
async def get_weather(lat: float, lon: float):
    """
    Get weather information for a location.
    
    Args:
        lat: Latitude (location coordinate)
        lon: Longitude (location coordinate)
    
    Returns:
        Weather data including temperature, description, city, and time
    
    Note:
        Requires OPENWEATHER_API_KEY to be set in .env file
        Without API key, this endpoint will return an error
    """
    try:
        # Get current time in 12-hour format (e.g., "03:45 PM")
        current_time = datetime.now().strftime("%I:%M %p")
        
        # Prepare parameters for OpenWeather API request
        params = {
            "lat": lat,              # Latitude
            "lon": lon,              # Longitude
            "appid": WEATHER_API_KEY,  # API key (from .env file)
            "units": "metric"        # Temperature in Celsius
        }
        
        # Make request to OpenWeather API
        response = requests.get(WEATHER_BASE_URL, params=params)
        data = response.json()
        
        # If request was successful (status 200)
        if response.status_code == 200:
            return WeatherResponse(
                temperature=round(data["main"]["temp"]),        # Round temperature
                description=data["weather"][0]["description"],  # Weather description
                icon=data["weather"][0]["icon"],                # Icon code
                city=data["name"],                              # City name
                time=current_time                               # Current time
            )
        else:
            # API returned an error
            raise HTTPException(status_code=500, detail=f"Weather data not available: {data}")
            
    except Exception as e:
        # Handle any errors (network issues, API problems, etc.)
        print("Weather fetch error:", str(e))
        raise HTTPException(status_code=500, detail=f"Could not fetch weather data: {str(e)}")

# Exercise and meal data for recommendations
EXERCISE_POOL = {
    "beginner": [
        {"name": "Brisk Walking", "sets": 1, "reps": "30 minutes", "rest": "None", "description": "Walk at a pace where you can talk but not sing"},
        {"name": "Bodyweight Squats", "sets": 3, "reps": "12-15", "rest": "60 seconds", "description": "Basic squat with proper form"},
        {"name": "Push-ups (Modified)", "sets": 3, "reps": "8-10", "rest": "60 seconds", "description": "Knee push-ups or wall push-ups"},
        {"name": "Lunges", "sets": 3, "reps": "10 each leg", "rest": "60 seconds", "description": "Alternating forward lunges"},
        {"name": "Plank", "sets": 3, "reps": "20 seconds", "rest": "60 seconds", "description": "Core strengthening exercise"},
        {"name": "Glute Bridges", "sets": 3, "reps": "12-15", "rest": "60 seconds", "description": "Lie on back, lift hips"},
        {"name": "Jumping Jacks", "sets": 3, "reps": "30 seconds", "rest": "30 seconds", "description": "Full body cardio exercise"},
    ],
    "intermediate": [
        {"name": "Running", "sets": 1, "reps": "30 minutes", "rest": "None", "description": "Jogging with intervals"},
        {"name": "Push-ups", "sets": 4, "reps": "12-15", "rest": "60 seconds", "description": "Standard push-ups"},
        {"name": "Pull-ups", "sets": 3, "reps": "8-10", "rest": "90 seconds", "description": "Full range of motion"},
        {"name": "Squats", "sets": 4, "reps": "15-20", "rest": "90 seconds", "description": "With weights"},
        {"name": "Deadlifts", "sets": 3, "reps": "12", "rest": "90 seconds", "description": "Romanian deadlifts"},
        {"name": "HIIT Circuit", "sets": 4, "reps": "30 seconds each", "rest": "30 seconds", "description": "Burpees, Mountain Climbers, Jump Squats"},
        {"name": "Dips", "sets": 3, "reps": "12-15", "rest": "90 seconds", "description": "Triceps and chest focus"},
    ]
}

INDIAN_MEALS = {
    "weightLoss": [
        {"name": "Oats Idli with Sambar", "calories": 250, "protein": 8, "carbs": 45, "fats": 3, "ingredients": ["Oats", "Urad dal", "Idli batter", "Sambar"], "instructions": "Steam oats idli and serve with sambar"},
        {"name": "Brown Rice with Dal", "calories": 350, "protein": 15, "carbs": 60, "fats": 5, "ingredients": ["Brown rice", "Toor dal", "Vegetables"], "instructions": "Cook brown rice and dal separately"},
        {"name": "Moong Dal Chilla", "calories": 200, "protein": 12, "carbs": 30, "fats": 4, "ingredients": ["Moong dal", "Onions", "Spices"], "instructions": "Make thin pancakes with moong dal batter"},
        {"name": "Quinoa Pulao", "calories": 320, "protein": 12, "carbs": 55, "fats": 6, "ingredients": ["Quinoa", "Vegetables", "Spices"], "instructions": "Cook quinoa with vegetables"},
        {"name": "Grilled Fish with Roti", "calories": 300, "protein": 25, "carbs": 30, "fats": 8, "ingredients": ["Fish fillet", "Whole wheat roti", "Spices"], "instructions": "Grill fish with spices"},
    ],
    "muscleGain": [
        {"name": "Poha with Peanuts", "calories": 400, "protein": 15, "carbs": 65, "fats": 12, "ingredients": ["Poha", "Peanuts", "Vegetables"], "instructions": "Cook poha with vegetables and peanuts"},
        {"name": "Chicken Biryani", "calories": 600, "protein": 35, "carbs": 80, "fats": 15, "ingredients": ["Basmati rice", "Chicken", "Spices"], "instructions": "Prepare biryani with chicken and spices"},
        {"name": "Paneer Butter Masala", "calories": 500, "protein": 20, "carbs": 45, "fats": 25, "ingredients": ["Paneer", "Tomato gravy", "Butter"], "instructions": "Prepare paneer in rich tomato gravy"},
        {"name": "Masala Oats with Nuts", "calories": 450, "protein": 18, "carbs": 60, "fats": 15, "ingredients": ["Oats", "Mixed nuts", "Spices"], "instructions": "Cook oats with spices and top with nuts"},
        {"name": "Mutton Curry with Rice", "calories": 650, "protein": 40, "carbs": 70, "fats": 20, "ingredients": ["Mutton", "Rice", "Spices"], "instructions": "Prepare mutton curry and serve with rice"},
    ]
}

def generate_weekly_plan(goal: str, experience: str, weight: float, height: float):
    """
    Generate a personalized 7-day workout and meal plan.
    
    This function creates a complete weekly plan based on:
    - User's fitness goals (weight loss vs muscle gain)
    - Experience level (beginner vs intermediate)
    - Weight and height (used for meal calculations, though not heavily used here)
    
    Args:
        goal: Fitness goal (e.g., "Weight Loss", "Muscle Gain")
        experience: Experience level ("Beginner", "Intermediate", "Advanced")
        weight: User's weight in kg (for future meal calculations)
        height: User's height in cm (for future meal calculations)
    
    Returns:
        Dictionary with 7-day plan:
        {
            "monday": {"exercises": [...], "meals": {...}},
            "tuesday": {...},
            ...
        }
    """
    # Determine meal plan type based on goal
    # Weight loss goals get lower calorie meals
    # Muscle gain goals get higher calorie meals
    meal_key = "weightLoss" if "Weight Loss" in goal or "weight" in goal.lower() else "muscleGain"
    
    # Normalize experience level
    # Convert to lowercase and ensure it's valid
    exp_level = experience.lower() if experience.lower() in ["beginner", "intermediate"] else "intermediate"
    
    # Get appropriate exercises and meals based on user's level and goals
    exercises = EXERCISE_POOL.get(exp_level, EXERCISE_POOL["beginner"])
    meals = INDIAN_MEALS.get(meal_key, INDIAN_MEALS["weightLoss"])
    
    # Create plan for all 7 days of the week
    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    weekly_plan = {}
    
    # For each day, select exercises and meals
    for day in days:
        # Select 3 random exercises for this day
        # random.sample ensures no duplicates
        day_exercises = random.sample(exercises, min(3, len(exercises)))
        
        # Select meals for this day
        # Each meal is randomly chosen from the appropriate meal pool
        breakfast = random.choice(meals)
        lunch = random.choice(meals)
        dinner = random.choice(meals)
        
        # Store the day's plan
        weekly_plan[day] = {
            "exercises": day_exercises,  # 3 exercises for the day
            "meals": {
                "breakfast": breakfast,  # Breakfast meal
                "lunch": lunch,          # Lunch meal
                "dinner": dinner         # Dinner meal
            }
        }
    
    return weekly_plan

@app.get("/api/recommendations")
async def get_recommendations(current_user: User = Depends(get_current_active_user)):
    """Get personalized weekly workout and meal recommendations"""
    profiles = get_profiles()
    profile = profiles.get(current_user.username, {})
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found. Please complete your profile first.")
    
    # Extract profile data
    goals = profile.get('goals', ['General Fitness'])
    experience = profile.get('experience', 'Beginner')
    weight = profile.get('weight', 70.0)
    height = profile.get('height', 170.0)
    
    # Generate weekly plan
    weekly_plan = generate_weekly_plan(goals[0] if goals else "General Fitness", experience, weight, height)
    
    return weekly_plan

@app.post("/api/recommendations")
async def get_recommendations_from_profile(profile: UserProfile):
    """Get recommendations without authentication (for guest users)"""
    goals = profile.goals or ['General Fitness']
    experience = profile.experience or 'Beginner'
    weight = profile.weight or 70.0
    height = profile.height or 170.0
    
    weekly_plan = generate_weekly_plan(goals[0], experience, weight, height)
    return weekly_plan
