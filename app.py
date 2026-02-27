from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import requests
import json
import uuid
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

app = Flask(__name__)
CORS(app)

# In-memory store for generated curriculums mapping an ID to the JSON payload
GENERATED_CURRICULUMS = {}
PDF_EXPORTS_DIR = "pdf_exports"

if not os.path.exists(PDF_EXPORTS_DIR):
    os.makedirs(PDF_EXPORTS_DIR)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "granite3.2:2b"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "running",
        "model": MODEL_NAME
    })

@app.route("/api/generate-curriculum", methods=["POST"])
def generate_curriculum():
    data = request.json
    skill = data.get("skill", "")
    level = data.get("level", "")
    semesters = data.get("semesters", "")
    weekly_hours = data.get("weekly_hours", "")
    industry_focus = data.get("industry_focus", "")

    if not all([skill, level, semesters, weekly_hours, industry_focus]):
        return jsonify({"error": "Missing required fields"}), 400

    prompt = f"""
You are a Senior Academic Curriculum Architect. Generate a completely structured, professional semester-wise curriculum based on the provided inputs.
Inputs:
- Skill/Topic: {skill}
- Education Level: {level}
- Number of Semesters: {semesters}
- Weekly Hours: {weekly_hours}
- Industry Focus: {industry_focus}

Requirements:
- Ensure academic progression from Beginner to Intermediate to Advanced.
- Strict default of 4 credits per course.
- Each course must have exactly 5 to 7 topics.
- Strong emphasis on {industry_focus} industry relevance.
- Clear and actionable learning outcomes.
- Include a capstone project in the final semester.

You MUST output ONLY a valid, strict JSON string. Do not use Markdown formatting like ```json or ``` blocks. Just return the raw JSON object.

The strict JSON structure MUST exactly match this format:
{{
  "program_title": "Title String",
  "total_semesters": {semesters},
  "curriculum": [
    {{
      "semester": 1,
      "courses": [
        {{
          "course_name": "Course String",
          "credits": 4,
          "description": "Description String",
          "topics": ["topic1", "topic2", "topic3", "topic4", "topic5"],
          "learning_outcomes": ["outcome1", "outcome2"]
        }}
      ]
    }}
  ],
  "capstone": "Capstone Description String"
}}
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "format": "json",
        "stream": True
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, stream=True, timeout=120)
        response.raise_for_status()
        
        response_text = ""
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                response_text += chunk.get("response", "")
                
        response_text = response_text.strip()
        
        # fallback to strip markdown block if generated
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
            
        curriculum_json = json.loads(response_text)
        
        # Save to memory for PDF generation
        gen_id = str(uuid.uuid4())
        GENERATED_CURRICULUMS[gen_id] = curriculum_json
        
        # Decorate response with ID
        curriculum_json["_id"] = gen_id
        
        return jsonify(curriculum_json)
    except requests.exceptions.Timeout:
        return jsonify({"error": "Generation timed out. The model took more than 60s."}), 504
    except Exception as e:
        print("Error:", str(e))
        return jsonify({"error": "Failed to generate curriculum. The model might not be running or returned invalid JSON structure."}), 500

@app.route("/api/download-pdf", methods=["GET", "POST"])
def download_pdf():
    if request.method == "POST":
        data = request.json
    else:
        gen_id = request.args.get("id")
        if not gen_id or gen_id not in GENERATED_CURRICULUMS:
            return jsonify({"error": "Curriculum not found or invalid ID"}), 404
        data = GENERATED_CURRICULUMS[gen_id]

    filename = f"curriculum_{uuid.uuid4().hex[:8]}.pdf"
    filepath = os.path.join(PDF_EXPORTS_DIR, filename)
    
    # Generate PDF
    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'MainTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#6C63FF'),
        spaceAfter=20,
        alignment=1
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=14,
        textColor=colors.HexColor('#4A47A3'),
        spaceAfter=30,
        alignment=1
    )
    
    heading_style = ParagraphStyle(
        'SemesterHeading',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=colors.HexColor('#4A47A3'),
        spaceBefore=20,
        spaceAfter=10
    )

    normal_style = styles['Normal']
    
    elements = []
    
    program_title = data.get("program_title", "Custom Curriculum Program")
    elements.append(Paragraph(program_title, title_style))
    
    elements.append(Paragraph(f"Level: {data.get('level', 'Not specified')} | Weekly Hours: {data.get('weekly_hours', 'Not specified')} | Industry: {data.get('industry_focus', 'Not specified')}", subtitle_style))
    elements.append(Spacer(1, 20))
    
    curriculum = data.get("curriculum", [])
    for sem in curriculum:
        sem_num = sem.get("semester", "")
        elements.append(Paragraph(f"Semester {sem_num}", heading_style))
        
        table_data = [["Course Name", "Credits", "Topics"]]
        for course in sem.get("courses", []):
            course_name = Paragraph(course.get("course_name", ""), normal_style)
            credits = str(course.get("credits", ""))
            topics_text = ", ".join(course.get("topics", []))
            topics = Paragraph(topics_text, normal_style)
            
            table_data.append([course_name, credits, topics])
            
        if len(table_data) > 1:
            t = Table(table_data, colWidths=[200, 60, 270])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#6C63FF')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 12),
                ('BOTTOMPADDING', (0,0), (-1,0), 10),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f3f4f6')),
                ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#d1d5db')),
                ('VALIGN', (0,0), (-1,-1), 'TOP')
            ]))
            elements.append(t)
            elements.append(Spacer(1, 15))

    capstone = data.get("capstone", "")
    if capstone:
        elements.append(Paragraph("Capstone Project", heading_style))
        elements.append(Paragraph(capstone, normal_style))
        
    doc.build(elements)
    
    return send_file(filepath, as_attachment=True)

if __name__ == "__main__":
    app.run(port=5000, debug=True)
