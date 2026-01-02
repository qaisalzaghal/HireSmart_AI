# HireSmart - AI-Powered CV Analyzer

## 📋 Overview

**HireSmart** is an intelligent recruitment application that automatically analyzes CVs against job descriptions using AI. It extracts key candidate information, matches qualifications with job requirements, and facilitates communication between recruiters and candidates through automated emails.

## ✨ Key Features

- **AI-Powered CV Analysis**: Uses GPT-4o-mini to analyze CVs against job descriptions
- **Multi-Format Support**: Handles PDF and DOCX file formats
- **Automatic Text Extraction**: Extracts text from PDFs and Word documents
- **Cloud Storage**: Uploads CVs to Google Drive for secure storage and access
- **Email Notifications**: Sends automated emails to both recruiters and candidates
- **Candidate Data Management**: Stores candidate information in Supabase database
- **Web Interface**: User-friendly frontend for submitting CVs and viewing results
- **Google Services Integration**: Seamless integration with Gmail and Google Drive

## 🏗️ Architecture

### Components

1. **Backend**: FastAPI application (`main.py`)
2. **Frontend**: HTML/CSS/JavaScript interface (`index.html`)
3. **Token Generation**: Script to generate Google OAuth2 tokens (`get_new_token.py`)
4. **Configuration**: Environment variables and credentials

### Technologies Stack

- **Framework**: FastAPI
- **AI/LLM**: LangChain, OpenAI (GPT-4o-mini)
- **Database**: Supabase (PostgreSQL)
- **Cloud Storage**: Google Drive API
- **Email**: Gmail API
- **Document Processing**: PyPDF, python-docx
- **Authentication**: Google OAuth 2.0

## 📦 Project Structure

```
11.1/
├── main.py                 # FastAPI backend application
├── get_new_token.py        # Google OAuth token generator
├── index.html              # Web interface
├── requirements.txt        # Python dependencies
├── credentials.json        # Google Cloud credentials (not included in repo)
├── .env                    # Environment variables (not included in repo)
└── str_parser/             # Virtual environment
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.11+
- Google Cloud Console account
- OpenAI API key
- Supabase account
- Gmail account

### Step 1: Clone/Download Project

```bash
cd 11.1
```

### Step 2: Create Virtual Environment

```bash
python -m venv str_parser
# Windows
str_parser\Scripts\activate
# Linux/Mac
source str_parser/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API and Google Drive API
4. Create OAuth 2.0 credentials (Desktop application)
5. Download credentials as `credentials.json`
6. Place in project root directory

### Step 5: Generate Google Token

```bash
python get_new_token.py
```

This will:
- Open a browser for Google authentication
- Display a token string
- Copy the output and add to `.env` file

### Step 6: Configure Environment Variables

Create `.env` file in project root:

```env
# OpenAI API
OPENAI_API_KEY=your_openai_key

# Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key

# Google Gmail Token (from get_new_token.py)
GMAIL_TOKEN_CONTENT='your_token_json_here'
```

### Step 7: Setup Supabase Database

Create a table named `users` with columns:
- `id` (UUID, primary key)
- `Name` (text)
- `CV` (text)
- `Description` (text)
- `LinkedIn` (text, nullable)
- `GitHub` (text, nullable)
- `Phone` (text, nullable)
- `Email` (text, nullable)
- `Rate` (text)
- `CV_Link` (text, nullable)
- `Job_Position` (text)

Create a table named `Job_description` with columns:
- `id` (UUID, primary key)
- `Name` (text)
- `Description` (text)

## 🎯 Usage

### Start the Application

```bash
# Activate virtual environment
str_parser\Scripts\activate

# Run FastAPI server
uvicorn main:app --reload
```

The app will be available at `http://localhost:8000`

### Using the Web Interface

1. Open `http://localhost:8000` in your browser
2. Select a job position from the dropdown
3. Upload a CV (PDF or DOCX)
4. Click "Analyze CV"
5. View results (candidate name, email, phone)

### API Endpoint

**POST** `/analyze_cv`

**Parameters:**
- `job_name` (string): Selected job position
- `file` (file): CV file (PDF or DOCX)

**Response:**
```json
{
  "analysis": {
    "name": "John Doe",
    "cv": "Senior Developer",
    "description": "Strong match...",
    "LinkedIn": "https://linkedin.com/in/johndoe",
    "GitHub": "https://github.com/johndoe",
    "phone": "+1234567890",
    "email": "john@example.com",
    "rate": "8"
  },
  "drive_link": "https://drive.google.com/file/d/..."
}
```

## 🔄 Workflow

1. **CV Upload**: User submits CV through web interface
2. **Text Extraction**: Backend extracts text from PDF/DOCX
3. **AI Analysis**: LangChain + GPT-4o-mini analyzes CV against job description
4. **Data Extraction**: Extracts structured data (name, email, phone, LinkedIn, GitHub)
5. **Drive Upload**: CV file uploaded to Google Drive
6. **Database Save**: Candidate information saved to Supabase
7. **Email Notifications**:
   - Recruiter receives details and CV link
   - Candidate receives confirmation email
8. **Results Display**: User sees candidate information

## 📧 Email Templates

### Recruiter Email
- Subject: `New Application: [Candidate Name] - [Job Position]`
- Content: Includes candidate details, AI summary, and Drive link

### Candidate Email
- Subject: `Application Received - [Job Position]`
- Content: Confirmation message acknowledging application receipt

## 🔐 Security Considerations

- Google credentials stored as environment variables
- OAuth 2.0 for Google API authentication
- Sensitive data (credentials.json, .env) excluded from version control
- API validation with FastAPI

## 📚 Dependencies

See [requirements.txt](requirements.txt) for full list:

- **LangChain**: AI/LLM framework
- **OpenAI**: GPT-4o-mini model
- **FastAPI**: Web framework
- **Supabase**: Database client
- **PyPDF**: PDF text extraction
- **python-docx**: Word document processing
- **Google APIs**: Gmail and Drive integration

## 🐛 Troubleshooting

### Issue: "credentials.json not found"
- Download credentials from Google Cloud Console
- Place in project root directory

### Issue: Gmail token expired
- Run `python get_new_token.py` again
- Update `.env` with new token

### Issue: Empty CV extraction
- Ensure PDF/DOCX is text-based (not scanned image)
- Check file format compatibility

### Issue: Supabase connection error
- Verify `SUPABASE_URL` and `SUPABASE_KEY` in `.env`
- Check internet connection
- Ensure tables exist in database

## 🛠️ Configuration

### Supported Job Positions

Current positions in `index.html`:
- Web Developer
- Automation Engineer
- Mobile Developer
- AI Engineer

Add more by editing the dropdown in `index.html`:
```html
<option value="Your Job Title">Your Job Title</option>
```

### Drive Folder

Default CV folder ID: `1PQtUaoAE8QfxXt-RE4E3e8n7u10putqG`

Change in `main.py`:
```python
CV_FOLDER_ID = "your_folder_id_here"
```

### Recruiter Email

Default recipient: `qaiszaghal@gmail.com`

Change in `main.py`:
```python
company_email = "your_email@example.com"
```

## 📝 Development Notes

- Uses **structured output** from LangChain for reliable data extraction
- **FastAPI** provides automatic API documentation at `/docs`
- **python-dotenv** loads environment variables securely
- Frontend uses vanilla JavaScript (no frameworks)
- Supports both synchronous and asynchronous operations

## 🔄 Future Enhancements

- Dashboard for viewing all submissions
- Advanced filtering and search capabilities
- Customizable AI prompts
- Rate limiting and security features
- Email template customization
- Batch CV processing
- Resume scoring with detailed feedback

## 📄 License

This project is proprietary. All rights reserved.

## 👤 Author

**Qais Alzaghal**

---

**Last Updated**: January 3, 2026
