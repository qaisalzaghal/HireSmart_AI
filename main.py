import os
import json
import base64
import io
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from supabase import create_client, Client

from fastapi.responses import FileResponse 

from pypdf import PdfReader
import docx

# LangChain
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

# Google Services
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from email.mime.text import MIMEText

load_dotenv()
app = FastAPI()

@app.get("/")
async def read_index():
    return FileResponse("index.html")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
CV_FOLDER_ID = "1PQtUaoAE8QfxXt-RE4E3e8n7u10putqG"

SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/drive.file'
]

def get_google_creds():
    token_content = os.getenv("GMAIL_TOKEN_CONTENT")
    if not token_content:
        return None
    try:
        creds_data = json.loads(token_content)
        creds = Credentials.from_authorized_user_info(creds_data, SCOPES)
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
        return creds
    except Exception as e:
        print(f"❌ Auth Error: {e}")
        return None

def upload_to_drive(file_content: bytes, filename: str, mime_type: str):
    creds = get_google_creds()
    if not creds:
        return None
    
    try:
        service = build('drive', 'v3', credentials=creds)
        file_metadata = {
            'name': filename,
            'parents': [CV_FOLDER_ID] 
        }
        media = MediaIoBaseUpload(io.BytesIO(file_content), mimetype=mime_type, resumable=True)
        file = service.files().create(
            body=file_metadata, 
            media_body=media, 
            fields='id, webViewLink'
        ).execute()
        print(f"✅ File uploaded to Drive. ID: {file.get('id')}")
        return file.get('webViewLink')
    except Exception as e:
        print(f"❌ Drive Upload Error: {e}")
        return None

def send_email(to_email, subject, body_text):
    creds = get_google_creds()
    if not creds:
        print("❌ Cannot send email: Auth failed.")
        return False

    try:
        service = build('gmail', 'v1', credentials=creds)
        message = MIMEText(body_text)
        message['to'] = to_email
        message['subject'] = subject
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        body = {'raw': raw_message}
        
        service.users().messages().send(userId='me', body=body).execute()
        print(f"📧 Email sent successfully to: {to_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")
        return False

async def extract_text_from_upload(file: UploadFile):
    content = await file.read()
    text = ""
    try:
        if file.filename.endswith(".pdf"):
            pdf_stream = io.BytesIO(content)
            reader = PdfReader(pdf_stream)
            for page in reader.pages:
                text += page.extract_text() + "\n"
                
        elif file.filename.endswith(".docx"):
            doc_stream = io.BytesIO(content)
            doc = docx.Document(doc_stream)
            text = "\n".join([para.text for para in doc.paragraphs])
            
        return text, content
    except Exception as e:
        return "", content

class CVOutput(BaseModel):
    name: str = Field(description="Candidate's full name")
    cv: str = Field(description="Job title found in CV")
    description: str = Field(description="Analysis of the match")
    LinkedIn: Optional[str] = Field(description="LinkedIn URL")
    GitHub: Optional[str] = Field(description="GitHub URL")
    phone: Optional[str] = Field(description="Phone number")
    email: Optional[str] = Field(description="Email address")
    rate: str = Field(description="Rating 0-10")

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
structured_llm = llm.with_structured_output(CVOutput)
prompt = ChatPromptTemplate.from_template(
    "Analyze CV against Job Description: {job_description}. CV: {cv_text}"
)
chain = prompt | structured_llm

# --- API Endpoint ---
@app.post("/analyze_cv")
async def analyze_cv_endpoint(
    job_name: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        job_res = supabase.table("Job_description").select("Description").eq("Name", job_name).execute()
        if not job_res.data:
            raise HTTPException(status_code=404, detail="Job not found")
        job_desc = job_res.data[0]['Description']
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB Error: {str(e)}")

    cv_text, file_bytes = await extract_text_from_upload(file)
    if len(cv_text) < 50:
        raise HTTPException(status_code=400, detail="Could not extract text or file is empty.")

    drive_link = upload_to_drive(file_bytes, file.filename, file.content_type)

    try:
        result: CVOutput = chain.invoke({"job_description": job_desc, "cv_text": cv_text})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Error: {str(e)}")

    try:
        user_data = {
            "Name": result.name, "CV": result.cv, "Description": result.description,
            "LinkedIn": result.LinkedIn, "GitHub": result.GitHub,
            "Phone": result.phone, "Email": result.email, "Rate": result.rate, 
            "CV_Link": drive_link, "Job_Position": job_name 
        }
        supabase.table("users").insert(user_data).execute()
    except Exception as e:
        print(f"⚠️ DB Save Error: {e}")

    
    company_email = "qaiszaghal@gmail.com" 
    company_subject = f"New Application: {result.name} - {job_name}"
    company_body = f"""
    Hello Recruiter,

    A new candidate has applied for the {job_name} position.

    Candidate Details:
    ------------------
    Name: {result.name}
    Match Rate: {result.rate}/10
    Email: {result.email}
    Phone: {result.phone}

    AI Summary:
    {result.description}

    📄 View CV File on Drive:
    {drive_link}

    Best regards,
    HireSmart AI System
    """
    send_email(company_email, company_subject, company_body)

    if result.email and "@" in result.email:
        candidate_subject = f"Application Received - {job_name}"
        candidate_body = f"""
        Dear {result.name},

        Thank you for applying for the {job_name} position.

        We have successfully received your CV and application details. Our team is currently reviewing your profile, and we will get back to you as soon as possible.

        Thank you for your interest in working with us.

        Best regards,
        HR Team
        """
        send_email(result.email, candidate_subject, candidate_body)
    else:
        print("⚠️ No valid candidate email found, skipping candidate email.")

    return {"analysis": result, "drive_link": drive_link}