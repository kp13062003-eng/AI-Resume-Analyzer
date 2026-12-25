# AI Resume Analyzer

AI Resume Analyzer is a Flask-based web application that analyzes resumes using Google's Gemini AI API.

The application helps users identify relevant skills, missing skills, learning roadmaps, and interview preparation questions based on their desired job role.

## Features

- User Registration and Login
- Secure Password Hashing
- Forgot Password with Email Reset Link
- PDF and DOCX Resume Upload
- Resume Text Extraction
- AI-Powered Resume Analysis
- Relevant Skills Identification
- Missing Skills Detection
- Personalized Learning Roadmap
- Interview Preparation Questions
- Resume Analysis History
- MySQL Database Integration
- Logout Functionality

## Technologies Used
- Python
- Flask
- HTML
- CSS
- JavaScript
- MySQL
- PyMySQL
- Google Gemini API
- VS Code, Git, GitHub

## Project Structure

```text
Ai Resume Analyzer/
│
├── app.py
├── ai.py
├── db.py
├── script.sql
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── templates/
│   ├── base.html
│   ├── signup.html
│   ├── login.html
│   ├── dashboard.html
│   ├── history.html
│   ├── forgot_password.html
│   └── reset_password.html
│
└── static/
    └── style.css
```

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/kp13062003-eng/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```


### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Configure:

- Flask Secret Key
- MySQL Password
- Gemini API Key
- Gmail SMTP Credentials

### 6. Setup MySQL Database

Import the database schema from:

```text
script.sql
```

Update database connection settings in `db.py` if required.

### 7. Run Application

```bash
python app.py
```

Open:

http://127.0.0.1:5000

## Future Improvements

- Improved Resume Scoring
- Job Description Matching
- Resume Improvement Suggestions
- Downloadable Analysis Reports
- Cloud Deployment

## Author

Kavita Rajendra Patil