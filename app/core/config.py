import os
from pydantic import BaseModel
from functools import lru_cache

class Settings(BaseModel):
	PROJECT_NAME: str = "Authentication API"
	VERSION: str = "1.0.0"
	API_V1_STR: str = "/api/v1"
	# Login DB config
	LOGIN_DATABASE_URL: str = os.getenv("LOGIN_DATABASE_URL", "postgresql://postgres:6666@localhost:5432/main_db")
	SECRET_KEY: str = os.getenv("SECRET_KEY")
	ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
	ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
	class Config:
		case_sensitive = True

@lru_cache() 
def get_settings():
	return Settings()

# Email DB config (separate)
class EmailSettings:
	EMAIL_DATABASE_URL = os.getenv("EMAIL_DATABASE_URL", "postgresql://postgres:6666@localhost:5432/MainSet_db")

email_settings = EmailSettings()
