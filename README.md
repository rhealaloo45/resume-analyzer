# Resume Analyzer

A Flask web application that analyzes resumes (PDF or DOCX) and provides AI-powered feedback using OpenAI's API.

## Features

- Upload PDF or DOCX resume files
- AI-powered resume analysis and feedback
- Modern Bootstrap-styled interface
- Optimized for minimal token usage

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file in the root directory:
```
OPENAI_API_KEY=your_openai_api_key_here
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to `http://localhost:5000`

## Usage

1. Click the upload area or select a file
2. Choose a PDF or DOCX resume file (max 5MB)
3. Click "Analyze Resume"
4. Review the AI-generated feedback

## Requirements

- Python 3.7+
- OpenAI API key
- Flask and dependencies (see requirements.txt)
