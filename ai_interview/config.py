import os

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'ai_interview_secret_2024')
    DATABASE = 'ai_interview.db'
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024