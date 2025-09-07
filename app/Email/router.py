from fastapi import APIRouter, Form, File, UploadFile
from fastapi.responses import JSONResponse
import smtplib, os, imaplib, email
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
# Add your EMAIL_ADDRESS, EMAIL_PASSWORD, SMTP_SERVER, SMTP_PORT, IMAP_SERVER, UPLOAD_DIR, and save_email function as needed

router = APIRouter()

@router.post("/email/send", tags=["email"])
async def send_email(
    to: str = Form(...),
    cc: str = Form(""),
    bcc: str = Form(""),
    subject: str = Form(...),
    body: str = Form(...),
    attachment: UploadFile = File(None)
):
    # ...existing code for sending email and saving to DB...
    return {"status": "success", "message": "Email sent and saved in DB"}


# ----------------- READ EMAILS -----------------
@router.get("/email/read", tags=["email"])
async def read_emails():
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        mail.select("inbox")

        result, data = mail.search(None, "ALL")
        mail_ids = data[0].split()

        emails_list = []
        for i in mail_ids[-5:]:  # Last 5 mails
            result, msg_data = mail.fetch(i, "(RFC822)")
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            sender = msg["From"]
            subject = msg["Subject"]

            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode(errors="ignore")
                        break
            else:
                body = msg.get_payload(decode=True).decode(errors="ignore")

            emails_list.append({
                "from": sender,
                "subject": subject,
                "body": body
            })

        mail.logout()
        return {"status": "success", "emails": emails_list}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})



# Removed FastAPI app event from router. If you need DB table creation, do it in main.py or Email/database.py