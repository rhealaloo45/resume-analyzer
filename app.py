import os
import re
from flask import Flask, render_template, request, flash, redirect, url_for
from werkzeug.utils import secure_filename
from openai import OpenAI
from dotenv import load_dotenv
import PyPDF2
from docx import Document

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Configure OpenAI
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
    except Exception as e:
        return None

def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    except Exception as e:
        return None

def markdown_to_html(text):
    """Convert markdown bold (**text**) to HTML bold tags"""
    # Convert **text** to <strong>text</strong>
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    return text

def analyze_resume(resume_text):
    """Analyze resume using OpenAI API with minimal tokens"""
    try:
        prompt = f"Analyze this resume and provide 3-5 concise improvement suggestions:\n\n{resume_text[:2000]}"
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a resume expert. Provide brief, actionable feedback."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        feedback_text = response.choices[0].message.content
        # Convert markdown to HTML
        return markdown_to_html(feedback_text)
    except Exception as e:
        return f"Error analyzing resume: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file selected')
        return redirect(request.url)
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Extract text based on file type
        if filename.endswith('.pdf'):
            resume_text = extract_text_from_pdf(file_path)
        elif filename.endswith('.docx'):
            resume_text = extract_text_from_docx(file_path)
        else:
            flash('Unsupported file type')
            return redirect(url_for('index'))
        
        if not resume_text or len(resume_text.strip()) < 50:
            flash('Could not extract text from file. Please ensure the file is not corrupted.')
            return redirect(url_for('index'))
        
        # Analyze resume
        feedback = analyze_resume(resume_text)
        
        # Clean up uploaded file
        os.remove(file_path)
        
        return render_template('result.html', feedback=feedback)
    else:
        flash('Invalid file type. Please upload a PDF or DOCX file.')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
