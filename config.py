import os

class Settings:
    PROJECT_NAME: str = "Intelligent Multi-Modal Document Classifier"
    DB_FILE: str = "documents.db"
    
    # Defaults to local fallback if remote variable isn't set up yet
    REMOTE_GPU_URL: str = os.getenv("REMOTE_GPU_URL", "http://10.22.39.192:11434/api/chat")

settings = Settings()