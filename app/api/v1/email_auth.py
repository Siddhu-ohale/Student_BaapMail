from fastapi import APIRouter, Form, File, UploadFile, Depends
from fastapi.responses import JSONResponse
import smtplib, os, imaplib, email
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from sqlalchemy.orm import Session

from app.db.session import get_email_db
from app.models.email import Email

IMAP_SERVER = "imap.gmail.com"  # Example, change as needed
EMAIL_ADDRESS = "borudekrishna9@gmail.com"  # Change to your email
EMAIL_PASSWORD = "hjznwjjffdsjzeuk"  # Change to your password

router = APIRouter()

@router.post("/email/send", tags=["email"])
async def send_email(
    to: str = Form(...),
    cc: str = Form("") ,
    bcc: str = Form("") ,
    subject: str = Form(...),
    body: str = Form(...),
    attachment: UploadFile = File(None),
    db: Session = Depends(get_email_db)
):
    msg = MIMEMultipart()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to
    msg["Cc"] = cc
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    recipients = [email.strip() for email in (to + "," + cc + "," + bcc).split(",") if email.strip()]

    attachment_filename = None
    attachment_size = None
    if attachment:
        file_data = await attachment.read()
        part = MIMEApplication(file_data, Name=attachment.filename)
        part['Content-Disposition'] = f'attachment; filename="{attachment.filename}"'
        msg.attach(part)
        attachment_filename = attachment.filename
        attachment_size = len(file_data)

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, recipients, msg.as_string())
        # Save email info in DB
        email_obj = Email(
            sender=EMAIL_ADDRESS,
            recipient=to,
            cc=cc,
            bcc=bcc,
            subject=subject,
            body=body,
            attachment_filename=attachment_filename,
            attachment_size=attachment_size
        )
        db.add(email_obj)
        db.commit()
        db.refresh(email_obj)
        return {"status": "success", "message": "Email sent and saved in DB"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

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
                "body": body[:100]  # Show only first 100 characters
            })

        mail.logout()
        return {"status": "success", "emails": emails_list}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})
