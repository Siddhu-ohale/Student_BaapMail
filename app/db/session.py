import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import get_settings, email_settings

settings = get_settings()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Login DB (main_db)
try:
    login_engine = create_engine(settings.LOGIN_DATABASE_URL)
    logger.info(f"Connected to login DB: {settings.LOGIN_DATABASE_URL}")
except Exception as e:
    logger.error(f"Failed to connect to login DB: {e}")
    raise

LoginSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=login_engine)
LoginBase = declarative_base()
Base = LoginBase  # For login models

def get_login_db():
    db = LoginSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Email DB (mainset_db)
try:
    email_engine = create_engine(email_settings.EMAIL_DATABASE_URL)
    logger.info(f"Connected to email DB: {email_settings.EMAIL_DATABASE_URL}")
except Exception as e:
    logger.error(f"Failed to connect to email DB: {e}")
    raise

EmailSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=email_engine)
EmailBase = declarative_base()

# Export EmailBase for email models

def get_email_db():
    db = EmailSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Auto-create tables for both DBs

def create_tables_if_not_exist():
    # Import your models here
    from app.models.user import User
    from app.models.email import Email
    LoginBase.metadata.create_all(bind=login_engine)
    EmailBase.metadata.create_all(bind=email_engine)

def get_db():
    yield from get_login_db()
    
