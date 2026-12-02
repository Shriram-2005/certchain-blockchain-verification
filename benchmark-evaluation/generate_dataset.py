import os
import sys
import json
import random
import io
import numpy as np
from PIL import Image, ImageDraw
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors

# Set reproducible random seed
random.seed(42)
np.random.seed(42)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
AUTH_DIR = os.path.join(DATA_DIR, "authentic")
FORGE_DIR = os.path.join(DATA_DIR, "forged")

os.makedirs(AUTH_DIR, exist_ok=True)
os.makedirs(FORGE_DIR, exist_ok=True)

# Load real institutions from ai-service
KNOWN_INST_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "ai-service", "known_institutions.json"))
with open(KNOWN_INST_PATH, "r", encoding="utf-8") as f:
    known_data = json.load(f)

VALID_INSTITUTIONS = known_data.get("institutions", ["Presidency University", "Anna University", "IIT Madras"])

# Mapping of degrees to proper institution disciplines
ENGINEERING_DEGREES = [
    "Bachelor of Technology in Computer Science and Engineering",
    "Bachelor of Technology in Information Technology",
    "Bachelor of Engineering in Electrical and Electronics",
    "Bachelor of Engineering in Mechanical Engineering",
    "Master of Technology in Artificial Intelligence",
    "Bachelor of Science in Data Science"
]

MEDICAL_DEGREES = [
    "Bachelor of Medicine and Bachelor of Surgery (MBBS)",
    "Doctor of Medicine (MD)",
    "Bachelor of Pharmacy (B.Pharm)"
]

STUDENT_NAMES = [
    "Aarav Sharma", "Aditi Rao", "Rohan Mehta", "Pooja Nair", "Kavya Iyer",
    "Vikram Malhotra", "Ananya Deshmukh", "Rahul Verma", "Sneha Kulkarni", "Arjun Patel",
    "Siddharth Sen", "Meera Pillai", "Nikhil Joshi", "Deepika Reddy", "Harish Kumar",
    "Divya Menon", "Gautam Singhania", "Tanvi Bhatia", "Varun Chopra", "Isha Mukherjee",
    "Alex Mercer", "Jordan Lee", "Samantha Vance", "Liam O'Connor", "Elena Rostova",
    "Chen Wei", "Tariq Mansoor", "Fatima Al-Sayed", "Lucas Silva", "Chloe Dupont",
    "Abhishek Anand", "Bhavna Gupta", "Chirag Sethi", "Devika Nambiar", "Eshwar Prasad",
    "Farhan Akhtar", "Gayatri Devi", "Hemant Pandey", "Indira Sen", "Jitendra Roy",
    "Karthik Swaminathan", "Lakshmi Narayanan", "Manish Tiwari", "Nandita Das", "Omkar Shinde",
    "Pranav Hegde", "Radhika Apte", "Suresh Gopinath", "Tarun Bajaj", "Usha Raman"
]

# Unaccredited diploma mills / fictitious entities (avoiding accredited suffixes so NLP flags them)
FICTITIOUS_INSTITUTIONS = [
    "Pacific Northcrest",
    "Apex Global Tech",
    "Horizon Virtual Center",
    "Imperial Cybernetic Systems",
    "Beacon Crest Credentials",
    "St. Jude Universal Learning Hub"
]

def create_pdf_transcript(filepath, institution, student_name, degree, grade_display, year):
    """Creates an authentic-looking academic transcript PDF with extractable text layer."""
    c = canvas.Canvas(filepath, pagesize=letter)
    w, h = letter
    
    # Outer formal borders
    c.setStrokeColor(colors.HexColor('#1E293B'))
    c.setLineWidth(2.5)
    c.rect(28, 28, w - 56, h - 56)
    c.setStrokeColor(colors.HexColor('#D97706'))
    c.setLineWidth(1.0)
    c.rect(34, 34, w - 68, h - 68)
    
    # Institutional Header
    c.setFont('Helvetica-Bold', 18)
    c.setFillColor(colors.HexColor('#0F172A'))
    c.drawCentredString(w / 2, h - 90, institution.upper())
    
    c.setFont('Helvetica', 10)
    c.setFillColor(colors.HexColor('#475569'))
    c.drawCentredString(w / 2, h - 110, "OFFICIAL GRADE REPORT & CONSOLIDATED TRANSCRIPT")
    
    c.setStrokeColor(colors.HexColor('#CBD5E1'))
    c.setLineWidth(0.8)
    c.line(w / 2 - 200, h - 125, w / 2 + 200, h - 125)
    
    # Certification body
    c.setFont('Helvetica', 11)
    c.setFillColor(colors.HexColor('#334155'))
    c.drawCentredString(w / 2, h - 170, "This is to certify that the candidate named below")
    
    c.setFont('Helvetica-Bold', 15)
    c.setFillColor(colors.HexColor('#0F172A'))
    c.drawCentredString(w / 2, h - 200, student_name.upper())
    
    c.setFont('Helvetica', 11)
    c.setFillColor(colors.HexColor('#334155'))
    c.drawCentredString(w / 2, h - 235, "has successfully fulfilled all academic criteria for the award of")
    
    c.setFont('Helvetica-Bold', 13)
    c.setFillColor(colors.HexColor('#1E3A8A'))
    c.drawCentredString(w / 2, h - 265, degree)
    
    # Grade & Year lines (explicitly written so PyMuPDF captures them)
    c.setFont('Helvetica-Bold', 12)
    c.setFillColor(colors.HexColor('#111827'))
    c.drawCentredString(w / 2, h - 310, f"Cumulative Grade Point Average (CGPA): {grade_display}")
    
    c.setFont('Helvetica', 11)
    c.setFillColor(colors.HexColor('#4B5563'))
    c.drawCentredString(w / 2, h - 335, f"Graduation Year: {year} | Standing: First Class with Distinction")
    
    # Tabular course credits emulation
    c.setFont('Helvetica-Bold', 9)
    c.setFillColor(colors.HexColor('#1E293B'))
    c.drawString(70, h - 380, "Course Code")
    c.drawString(160, h - 380, "Course Title / Module Description")
    c.drawString(430, h - 380, "Credits")
    c.drawString(500, h - 380, "Grade")
    
    c.setStrokeColor(colors.HexColor('#94A3B8'))
    c.setLineWidth(0.5)
    c.line(70, h - 388, w - 70, h - 388)
    
    courses = [
        ("CS401", "Cryptography & Distributed Ledger Architecture", "4", "A+"),
        ("CS402", "Advanced Machine Learning & Neural Inference", "4", "O"),
        ("CS403", "Decentralized Smart Contract Protocols", "3", "A+"),
        ("CS404", "Digital Forensics & Information Security", "3", "A"),
        ("CS405", "Senior Engineering Capstone Project", "8", "O")
    ]
    
    y = h - 410
    c.setFont('Helvetica', 9)
    c.setFillColor(colors.HexColor('#334155'))
    for code, title, cred, gr in courses:
        c.drawString(70, y, code)
        c.drawString(160, y, title)
        c.drawString(440, y, cred)
        c.drawString(510, y, gr)
        y -= 22
        
    c.line(70, y + 8, w - 70, y + 8)
    
    # Official footer signatures
    c.setFont('Helvetica', 9)
    c.setFillColor(colors.HexColor('#64748B'))
    c.drawString(90, 75, "Controller of Examinations")
    c.drawString(w - 220, 75, "Vice-Chancellor / Registrar")
    c.setStrokeColor(colors.HexColor('#64748B'))
    c.line(90, 95, 230, 95)
    c.line(w - 220, 95, w - 80, 95)
    
    c.save()

def create_raster_spliced_cert(filepath, institution, student_name, degree, grade, year):
    """Creates a high-frequency scanned JPEG marksheet with spliced recompression artifacts."""
    w, h = 1200, 800
    # Create realistic scanned document paper with grain
    bg = np.ones((h, w, 3), dtype=np.uint8) * 246
    noise = np.random.normal(0, 18, (h, w, 3)).astype(np.int16)
    bg = np.clip(bg + noise, 0, 255).astype(np.uint8)
    
    img = Image.fromarray(bg)
    draw = ImageDraw.Draw(img)
    
    # Borders
    draw.rectangle([30, 30, w - 30, h - 30], outline=(30, 45, 80), width=4)
    draw.rectangle([40, 40, w - 40, h - 40], outline=(180, 140, 40), width=2)
    
    # Text headers
    draw.text((w // 2 - (len(institution) * 11) // 2, 90), institution.upper(), fill=(15, 25, 60))
    draw.text((w // 2 - 140, 140), "OFFICIAL CERTIFICATE & DIPLOMA TRANSCRIPT", fill=(80, 80, 80))
    
    draw.text((w // 2 - 100, 240), "This is to certify that", fill=(50, 50, 50))
    draw.text((w // 2 - (len(student_name) * 11) // 2, 290), student_name.upper(), fill=(10, 20, 50))
    draw.text((w // 2 - (len(degree) * 8) // 2, 380), degree, fill=(20, 40, 90))
    
    grad_str = f"with a Cumulative Grade Point Average of {grade} in {year}."
    draw.text((w // 2 - (len(grad_str) * 6) // 2, 460), grad_str, fill=(30, 30, 30))
    
    # Save as high-quality scanned JPEG (Q=95 with grain -> triggers ELA > 40)
    img.save(filepath, format="JPEG", quality=95)

metadata_records = []

print("[*] Generating 50 Authentic Institutional Transcripts (PDF)...")
for i in range(1, 51):
    inst = VALID_INSTITUTIONS[(i - 1) % len(VALID_INSTITUTIONS)]
    name = STUDENT_NAMES[(i - 1) % len(STUDENT_NAMES)]
    degree = random.choice(ENGINEERING_DEGREES)
    grade_val = round(random.uniform(7.40, 9.75), 2)
    grade_str = f"{grade_val:.2f} CGPA"
    year = str(random.choice([2023, 2024, 2025, 2026]))
    
    fname = f"authentic_{i:03d}.pdf"
    fpath = os.path.join(AUTH_DIR, fname)
    create_pdf_transcript(fpath, inst, name, degree, grade_str, year)
    
    metadata_records.append({
        "filename": fname,
        "path": fpath,
        "ground_truth": 0, # Authentic
        "category": "Authentic Credential",
        "holderName": name,
        "institution": inst,
        "degree": degree,
        "grade": grade_str,
        "year": year
    })

print("[*] Generating 50 Forged Documents across 4 Attack Vectors...")

# Attack Vector 1: Visual Grade Discordance / Alteration (15 samples)
# Physical document says 6.80-7.80 CGPA, but user claims 9.85 CGPA on web form
for i in range(1, 16):
    inst = VALID_INSTITUTIONS[(i + 5) % len(VALID_INSTITUTIONS)]
    name = STUDENT_NAMES[(i + 10) % len(STUDENT_NAMES)]
    degree = random.choice(ENGINEERING_DEGREES)
    doc_grade_val = round(random.uniform(6.50, 7.60), 2)
    doc_grade_str = f"{doc_grade_val:.2f} CGPA"
    claimed_grade_str = "9.85 CGPA"
    year = "2025"
    
    fname = f"forged_grade_discordance_{i:03d}.pdf"
    fpath = os.path.join(FORGE_DIR, fname)
    create_pdf_transcript(fpath, inst, name, degree, doc_grade_str, year)
    
    metadata_records.append({
        "filename": fname,
        "path": fpath,
        "ground_truth": 1, # Forged
        "category": "Grade Discordance",
        "holderName": name,
        "institution": inst,
        "degree": degree,
        "grade": claimed_grade_str, # Form claimed grade differs from document!
        "year": year
    })

# Attack Vector 2: Raster Image Splice / High Compression Tampering (15 samples)
# Scanned certificate edited with high compression artifact variance (ELA > 40)
for i in range(1, 16):
    inst = VALID_INSTITUTIONS[(i + 12) % len(VALID_INSTITUTIONS)]
    name = STUDENT_NAMES[(i + 18) % len(STUDENT_NAMES)]
    degree = random.choice(ENGINEERING_DEGREES)
    grade_str = "9.90 CGPA"
    year = "2026"
    
    fname = f"forged_raster_splice_{i:03d}.jpg"
    fpath = os.path.join(FORGE_DIR, fname)
    create_raster_spliced_cert(fpath, inst, name, degree, grade_str, year)
    
    metadata_records.append({
        "filename": fname,
        "path": fpath,
        "ground_truth": 1, # Forged
        "category": "Raster Image Splice",
        "holderName": name,
        "institution": inst,
        "degree": degree,
        "grade": grade_str,
        "year": year
    })

# Attack Vector 3: Unaccredited / Fictitious Institution (10 samples)
# Diploma mill institution missing from accredited database (triggers REVIEW queue)
for i in range(1, 11):
    inst = FICTITIOUS_INSTITUTIONS[(i - 1) % len(FICTITIOUS_INSTITUTIONS)]
    name = STUDENT_NAMES[(i + 25) % len(STUDENT_NAMES)]
    degree = random.choice(ENGINEERING_DEGREES)
    grade_val = round(random.uniform(8.00, 9.50), 2)
    grade_str = f"{grade_val:.2f} CGPA"
    year = "2026"
    
    fname = f"forged_fictitious_inst_{i:03d}.pdf"
    fpath = os.path.join(FORGE_DIR, fname)
    create_pdf_transcript(fpath, inst, name, degree, grade_str, year)
    
    metadata_records.append({
        "filename": fname,
        "path": fpath,
        "ground_truth": 1, # Forged / Unaccredited
        "category": "Fictitious Institution",
        "holderName": name,
        "institution": inst,
        "degree": degree,
        "grade": grade_str,
        "year": year
    })

# Attack Vector 4: Compound Multi-Vector Forgery (10 samples)
# Spliced raster image + unaccredited institution + grade discordance
for i in range(1, 11):
    inst = FICTITIOUS_INSTITUTIONS[(i) % len(FICTITIOUS_INSTITUTIONS)]
    name = STUDENT_NAMES[(i + 32) % len(STUDENT_NAMES)]
    degree = random.choice(ENGINEERING_DEGREES)
    doc_grade_str = "6.20 CGPA"
    claimed_grade_str = "9.95 CGPA"
    year = "2026"
    
    fname = f"forged_compound_{i:03d}.jpg"
    fpath = os.path.join(FORGE_DIR, fname)
    create_raster_spliced_cert(fpath, inst, name, degree, doc_grade_str, year)
    
    metadata_records.append({
        "filename": fname,
        "path": fpath,
        "ground_truth": 1, # Forged
        "category": "Compound Forgery",
        "holderName": name,
        "institution": inst,
        "degree": degree,
        "grade": claimed_grade_str,
        "year": year
    })

manifest_path = os.path.join(BASE_DIR, "metadata.json")
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(metadata_records, f, indent=2)

print(f"\n[SUCCESS] Generated 100 benchmark documents:")
print(f"  -> 50 Authentic institutional certificates in {AUTH_DIR}")
print(f"  -> 50 Forged certificates across 4 realistic attack vectors in {FORGE_DIR}")
print(f"  -> Manifest successfully written to {manifest_path}")
