from sqlalchemy import Column, String, Integer, DateTime
from app.db.session import EmailBase
import datetime

class Email(EmailBase):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sender = Column(String)
    recipient = Column(String)
    cc = Column(String)
    bcc = Column(String)
    subject = Column(String)
    body = Column(String)
    attachment_filename = Column(String, nullable=True)
    attachment_size = Column(Integer, nullable=True)
    sent_at = Column(DateTime, default=datetime.datetime.utcnow)
