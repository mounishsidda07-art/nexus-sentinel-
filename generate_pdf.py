import sys
import subprocess
import os

# Ensure reportlab is installed
try:
    import reportlab
except ImportError:
    print("Installing reportlab...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
    import reportlab

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to add headers, footers, and accurate 'Page X of Y' numbering.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#5A5D63"))
        
        # Draw header on pages 2 and later
        if self._pageNumber > 1:
            self.setStrokeColor(colors.HexColor("#2A2D33"))
            self.setLineWidth(0.5)
            self.line(40, 11 * 72 - 35, 8.5 * 72 - 40, 11 * 72 - 35)
            self.drawString(40, 11 * 72 - 28, "SENTINEL-AI — TECHNICAL SPECIFICATION & ARCHITECTURE")
            self.drawRightString(8.5 * 72 - 40, 11 * 72 - 28, "CONFIDENTIAL & PROPRIETARY")

        # Draw footer on all pages
        self.setStrokeColor(colors.HexColor("#2A2D33"))
        self.setLineWidth(0.5)
        self.line(40, 45, 8.5 * 72 - 40, 45)
        self.drawString(40, 32, "SentinelAI Intelligent Border Surveillance Platform — System Architecture & Specification")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * 72 - 40, 32, page_text)
        self.restoreState()

def build_pdf(filename="SentinelAI_Technical_Specification.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=50,
        bottomMargin=55
    )

    styles = getSampleStyleSheet()
    
    # Define Enterprise SaaS Dark/Tactical theme colors
    c_primary = colors.HexColor("#0D0F12")      # Charcoal dark
    c_accent = colors.HexColor("#008080")       # Teal accent (darker print friendly teal)
    c_secondary = colors.HexColor("#C0392B")    # Crimson / critical alert
    c_text = colors.HexColor("#1A1D22")         # Dark gray body text
    c_bg_light = colors.HexColor("#F4F6F9")     # Light panel background
    c_border = colors.HexColor("#D1D5DB")       # Border color
    
    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=c_primary,
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=c_primary,
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=c_accent,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=c_text,
        spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    callout_style = ParagraphStyle(
        'CalloutText',
        parent=body_style,
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#2D3748")
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=c_text
    )
    
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell_style,
        fontName='Helvetica-Bold'
    )

    story = []

    # --- Title Banner ---
    story.append(Paragraph("SentinelAI — Intelligent Border Surveillance", title_style))
    story.append(Paragraph("Consolidated Technical Specification, System Architecture & API Reference", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=c_accent, spaceBefore=0, spaceAfter=15))

    # --- Executive Summary Callout ---
    exec_summary_html = (
        "<b>EXECUTIVE SUMMARY:</b><br/>"
        "SentinelAI is an enterprise-grade, AI-assisted video surveillance and decision-support platform "
        "engineered specifically for border security, critical infrastructure monitoring, and perimeter defense. "
        "Unlike conventional surveillance systems that rely on passive recording or autonomous black-box alerting, "
        "SentinelAI is explicitly designed as a <b>human-in-the-loop decision-support system</b>. It bridges the gap "
        "between raw CCTV video feeds and actionable intelligence by processing multi-camera streams in real time, "
        "classifying objects with high precision, evaluating situational threat levels via configurable rules, "
        "and presenting visual evidence to human operators through a low-latency web interface."
    )
    summary_table = Table(
        [[Paragraph(exec_summary_html, callout_style)]],
        colWidths=[532]
    )
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_bg_light),
        ('BOX', (0,0), (-1,-1), 1, c_accent),
        ('PADDING', (0,0), (-1,-1), 12),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 15))

    # --- 1. System Architecture & Data Flow ---
    story.append(Paragraph("1. System Architecture & Data Flow", h1_style))
    story.append(Paragraph(
        "SentinelAI follows a clean, decoupled three-tier architecture ensuring scalability, fault isolation, "
        "and low-latency state synchronization across all monitoring stations:", body_style
    ))
    story.append(Paragraph("• <b>Presentation Layer (Frontend):</b> Built with React 18 and Vite for ultra-fast bundling and hot module replacement. Employs Zustand (<code>CameraStore</code>) for centralized, low-overhead reactive state synchronization across 9 core command modules. Styled using an Enterprise SaaS Dark-Mode aesthetic with Chart.js telemetry graphs.", bullet_style))
    story.append(Paragraph("• <b>AI Inference & API Layer (Backend):</b> Python FastAPI service with Uvicorn ASGI server providing high-throughput asynchronous request handling. Uses OpenCV and NumPy for frame matrix decoding and bounding box overlay rendering. The detection engine (<code>detector.py</code>) is model-agnostic, supporting drop-in replacements with Ultralytics YOLOv8 or proprietary edge weights.", bullet_style))
    story.append(Paragraph("• <b>Environmental & Context Layer:</b> Integrates OpenWeatherMap hooks to evaluate visibility metrics (fog, precipitation). Environmental degradation dynamically adjusts detection confidence thresholds without artificially inflating security threat tiers.", bullet_style))
    story.append(Spacer(1, 10))

    # --- 2. Core Feature Modules ---
    story.append(Paragraph("2. Core Feature Modules (Built & Verified)", h1_style))
    
    story.append(Paragraph("2.1 Live Video Wall & Multi-Camera Grid", h2_style))
    story.append(Paragraph("Supports 2×2, 3×3, and focused single-camera layouts. Bounding boxes are rendered in real time with dual-encoded visual cues: box outline color encodes object category (Red-orange=Human, Green=Animal, Blue=Vehicle, Purple=Foreign Object), while an inline risk badge displays evaluated threat severity (Low to Critical). Clicking any tile opens a full-screen deep-dive modal with granular detection breakdown.", body_style))

    story.append(Paragraph("2.2 Geospatial Map Module (Live Map)", h2_style))
    story.append(Paragraph("Interactive surveillance map plotting camera locations and active geofence boundaries. High and Critical risk alerts trigger a pulsing radial animation on camera pins. Includes integrated polygon geofence drawing tools to define restricted buffer zones and checkpoint gates. Clicking anomaly pins opens slide-over detail cards inline without leaving the map.", body_style))

    story.append(Paragraph("2.3 Alert & Notification Engine", h2_style))
    story.append(Paragraph("Priority alert queue auto-sorting incidents by severity. Every alert includes Explainable AI reasoning text (e.g., <i>'Multiple persons detected converging inside Restricted Buffer Zone B during night hours'</i>). Features a manual false-alarm feedback loop where operators suppress recurring wildlife or shadow misfires for a configurable cooldown period.", body_style))

    story.append(Paragraph("2.4 Analytics, Heatmaps & Reporting", h2_style))
    story.append(Paragraph("Tracks detection volume across camera locations over time to plot anomaly heatmaps and identify high-activity smuggling corridors. Synthesizes structured detection logs into executive summaries exportable as CSV or PDF.", body_style))
    story.append(Spacer(1, 10))

    # --- 3. Object Classification Taxonomy ---
    story.append(Paragraph("3. Object Classification Taxonomy & Risk Baseline", h1_style))
    story.append(Paragraph("SentinelAI categorizes detected entities into four primary classes, each with specialized sub-classification rules:", body_style))
    
    tax_data = [
        [Paragraph("Category", table_header_style), Paragraph("Subtype", table_header_style), Paragraph("Trigger Condition", table_header_style), Paragraph("Baseline Risk", table_header_style)],
        [Paragraph("<b>Human</b>", table_cell_style), Paragraph("Single Person", table_cell_style), Paragraph("1 person detected in patrol zone", table_cell_style), Paragraph("<font color='#D97706'><b>Medium</b></font>", table_cell_style)],
        [Paragraph("<b>Human</b>", table_cell_style), Paragraph("Group Formation", table_cell_style), Paragraph("2–4 individuals converging in close proximity", table_cell_style), Paragraph("<font color='#EA580C'><b>Med–High</b></font>", table_cell_style)],
        [Paragraph("<b>Human</b>", table_cell_style), Paragraph("Crowd / Large Group", table_cell_style), Paragraph("5+ individuals with coordinated movement", table_cell_style), Paragraph("<font color='#DC2626'><b>Critical</b></font>", table_cell_style)],
        [Paragraph("<b>Human</b>", table_cell_style), Paragraph("Loitering Person", table_cell_style), Paragraph("Persistent tracking ID present >60s", table_cell_style), Paragraph("<font color='#EA580C'><b>High</b></font>", table_cell_style)],
        [Paragraph("<b>Human</b>", table_cell_style), Paragraph("Crawling / Low Profile", table_cell_style), Paragraph("Unusual posture / low aspect ratio near fence", table_cell_style), Paragraph("<font color='#DC2626'><b>Critical</b></font>", table_cell_style)],
        [Paragraph("<b>Animal</b>", table_cell_style), Paragraph("Livestock / Wildlife", table_cell_style), Paragraph("Match: cow, sheep, dog, horse, bear, deer", table_cell_style), Paragraph("<font color='#059669'><b>Low–Med</b></font>", table_cell_style)],
        [Paragraph("<b>Vehicle</b>", table_cell_style), Paragraph("Civilian / Commercial", table_cell_style), Paragraph("Match: car, motorcycle, truck, bus", table_cell_style), Paragraph("<font color='#D97706'><b>Medium</b></font>", table_cell_style)],
        [Paragraph("<b>Vehicle</b>", table_cell_style), Paragraph("Unauthorized Intrusion", table_cell_style), Paragraph("Vehicle inside designated restricted geofence", table_cell_style), Paragraph("<font color='#DC2626'><b>Critical</b></font>", table_cell_style)],
        [Paragraph("<b>Ambiguous</b>", table_cell_style), Paragraph("Foreign Dropped Object", table_cell_style), Paragraph("Static object appears in previously clear zone", table_cell_style), Paragraph("<font color='#EA580C'><b>High</b></font>", table_cell_style)],
        [Paragraph("<b>Ambiguous</b>", table_cell_style), Paragraph("Aerial / Drone", table_cell_style), Paragraph("Small, fast-moving overhead detection", table_cell_style), Paragraph("<font color='#DC2626'><b>Critical</b></font>", table_cell_style)],
    ]
    tax_table = Table(tax_data, colWidths=[70, 110, 260, 92])
    tax_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E293B")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(tax_table)
    story.append(Spacer(1, 15))

    # --- 4. Unified Risk Scoring Logic ---
    story.append(Paragraph("4. Unified Risk Scoring Logic", h1_style))
    story.append(Paragraph(
        "To ensure absolute consistency across Video Walls, Map Pins, and Alert Feeds, threat assessments are computed by a central weighted algorithm: "
        "<b>Risk Score = Base Risk + Geofence Multiplier + Time Weight + Behavioral Weight - Visibility Penalty</b>", body_style
    ))
    
    scoring_data = [
        [Paragraph("<b>Parameter</b>", table_cell_bold), Paragraph("<b>Condition / Rule</b>", table_cell_bold), Paragraph("<b>Score Weight</b>", table_cell_bold)],
        [Paragraph("Geofence Multiplier", table_cell_style), Paragraph("Inside Restricted / No-Entry Zone<br/>Inside Buffer / Warning Zone", table_cell_style), Paragraph("<b>+2.0</b><br/><b>+1.0</b>", table_cell_style)],
        [Paragraph("Time of Day Weight", table_cell_style), Paragraph("Night Operations (22:00 – 05:00 IST)<br/>Day Operations", table_cell_style), Paragraph("<b>+1.0</b><br/><b>0.0</b>", table_cell_style)],
        [Paragraph("Behavioral Modifiers", table_cell_style), Paragraph("Crawling / Tactical Posture<br/>Group Convergence (3+ entities)<br/>Loitering (>60s) or Fast Running", table_cell_style), Paragraph("<b>+2.0</b><br/><b>+1.5</b><br/><b>+1.0</b>", table_cell_style)],
        [Paragraph("Visibility Penalty", table_cell_style), Paragraph("Adverse Weather (Fog / Heavy Rain) — adds confidence caveat", table_cell_style), Paragraph("<b>-0.5</b>", table_cell_style)],
        [Paragraph("<b>Risk Band Mapping</b>", table_cell_bold), Paragraph("<b>0.0–1.9: LOW</b> (Green) | <b>2.0–3.9: MEDIUM</b> (Amber)<br/><b>4.0–5.9: HIGH</b> (Orange) | <b>6.0+: CRITICAL</b> (Red Alarm)", table_cell_style), Paragraph("<b>Action Tiered</b>", table_cell_bold)],
    ]
    scoring_table = Table(scoring_data, colWidths=[130, 310, 92])
    scoring_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#334155")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(scoring_table)
    story.append(Spacer(1, 15))

    # --- 5. REST API Reference ---
    story.append(Paragraph("5. Backend REST API Reference (:8000)", h1_style))
    story.append(Paragraph("The backend service (`object-detection-api`) exposes a clean, model-agnostic FastAPI interface:", body_style))

    api_data = [
        [Paragraph("Method", table_header_style), Paragraph("Endpoint Path", table_header_style), Paragraph("Request Payload", table_header_style), Paragraph("Description", table_header_style)],
        [Paragraph("<b>GET</b>", table_cell_style), Paragraph("<code>/</code>", table_cell_style), Paragraph("None", table_cell_style), Paragraph("Service metadata & supported COCO class list", table_cell_style)],
        [Paragraph("<b>GET</b>", table_cell_style), Paragraph("<code>/health</code>", table_cell_style), Paragraph("None", table_cell_style), Paragraph("Health check returning status ok & timestamp", table_cell_style)],
        [Paragraph("<b>POST</b>", table_cell_style), Paragraph("<code>/detect</code>", table_cell_style), Paragraph("<code>multipart/form-data</code> (file)", table_cell_style), Paragraph("Runs full detection pipeline. Returns boxes, labels, confidence scores, and IDs", table_cell_style)],
        [Paragraph("<b>POST</b>", table_cell_style), Paragraph("<code>/detect/classes</code>", table_cell_style), Paragraph("<code>multipart/form-data</code> (file)", table_cell_style), Paragraph("Returns unique array of detected class names", table_cell_style)],
        [Paragraph("<b>POST</b>", table_cell_style), Paragraph("<code>/detect/summary</code>", table_cell_style), Paragraph("<code>multipart/form-data</code> (file)", table_cell_style), Paragraph("Returns aggregate counts (total, persons, animals, vehicles)", table_cell_style)],
        [Paragraph("<b>POST</b>", table_cell_style), Paragraph("<code>/detect/filter</code>", table_cell_style), Paragraph("file + JSON <code>class_names</code>", table_cell_style), Paragraph("Returns detections matching only requested class array", table_cell_style)],
        [Paragraph("<b>POST</b>", table_cell_style), Paragraph("<code>/detect/image</code>", table_cell_style), Paragraph("<code>multipart/form-data</code> (file)", table_cell_style), Paragraph("Returns binary JPEG image with rendered bounding boxes", table_cell_style)],
    ]
    api_table = Table(api_data, colWidths=[55, 110, 140, 227])
    api_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(api_table)
    story.append(Spacer(1, 15))

    # --- 6. Local Setup & Deployment Guide ---
    story.append(Paragraph("6. Setup & Local Deployment Guide", h1_style))
    setup_text = (
        "<b>1. Backend API Startup (Python 3.10+):</b><br/>"
        "<code>cd object-detection-api</code> &nbsp;→&nbsp; <code>python -m venv .venv</code> &nbsp;→&nbsp; <code>pip install -r requirements.txt</code><br/>"
        "Launch Server: <code>uvicorn app.main:app --reload --host 0.0.0.0 --port 8000</code><br/><br/>"
        "<b>2. Frontend Application Startup (Node.js 18+):</b><br/>"
        "<code>cd sentinel-frontend</code> &nbsp;→&nbsp; <code>npm install</code> &nbsp;→&nbsp; <code>npm run dev</code><br/>"
        "Web application launches at <code>http://localhost:5173</code> with hot module replacement enabled."
    )
    setup_table = Table([[Paragraph(setup_text, table_cell_style)]], colWidths=[532])
    setup_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F1F5F9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#94A3B8")),
        ('PADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(setup_table)
    
    # Build Document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {os.path.abspath(filename)}")

if __name__ == "__main__":
    build_pdf()
