import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'fallback-secret-key-change-me')

    # Use /tmp for SQLite on Render (writable directory)
    # Render's free tier has ephemeral disk, so DB resets on redeploy
    if os.getenv('RENDER'):
        SQLALCHEMY_DATABASE_URI = 'sqlite:////tmp/life_advisor.db'
    else:
        SQLALCHEMY_DATABASE_URI = 'sqlite:///life_advisor.db'

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    AI_API_KEY = os.getenv('AI_API_KEY', '')
    AI_API_URL = os.getenv('AI_API_URL', 'https://api.groq.com/openai/v1/chat/completions')
    AI_MODEL_NAME = os.getenv('AI_MODEL_NAME', 'llama-3.1-8b-instant')

    LIFE_EVENTS = {
        'marriage': {
            'name': 'Marriage Planning',
            'icon': 'fa-heart',
            'color': '#e74c3c',
            'description': 'Plan your dream wedding within your budget.',
            'default_target': 500000,
            'typical_timeline': 24
        },
        'home': {
            'name': 'Home Buying',
            'icon': 'fa-home',
            'color': '#2ecc71',
            'description': 'Make your dream home a reality.',
            'default_target': 3000000,
            'typical_timeline': 60
        },
        'child': {
            'name': 'Child Planning',
            'icon': 'fa-baby',
            'color': '#f39c12',
            'description': 'Prepare financially for your family.',
            'default_target': 300000,
            'typical_timeline': 12
        },
        'education': {
            'name': 'Education Planning',
            'icon': 'fa-graduation-cap',
            'color': '#9b59b6',
            'description': 'Invest in education for a brighter future.',
            'default_target': 1000000,
            'typical_timeline': 48
        },
        'emergency': {
            'name': 'Emergency Fund',
            'icon': 'fa-shield-alt',
            'color': '#e67e22',
            'description': 'Build a safety net for emergencies.',
            'default_target': 200000,
            'typical_timeline': 12
        },
        'retirement': {
            'name': 'Retirement Planning',
            'icon': 'fa-umbrella-beach',
            'color': '#1abc9c',
            'description': 'Secure your golden years.',
            'default_target': 10000000,
            'typical_timeline': 240
        }
    }
