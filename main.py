
from fastapi import FastAPI

app = FastAPI(
    title="Authentic Cosmetic AI",
    description="Authentic Cosmetic AI Backend API",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to Authentic Cosmetic AI!",
        "status": "Backend is running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
  
