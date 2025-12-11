from dotenv import load_dotenv
import os

load_dotenv()
# Security
SECRET_KEY = os.getenv("SECRET_KEY")
SECRET_KEY = "supersecret123"
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable must be set")

ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

# Database
# DATABASE_URL = os.getenv("DATABASE_URL")
# if not DATABASE_URL:
#     raise ValueError("DATABASE_URL environment variable must be set")

# CORS
# CORS
ALLOWED_ORIGINS = [
    origin.strip() for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]


# Frontend URL for emails
FRONTEND_URL = [
    url.strip() for url in os.getenv("FRONTEND_URL", "http://localhost:3000").split(",")
    if url.strip()
]