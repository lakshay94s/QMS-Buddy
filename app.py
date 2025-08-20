from flask import Flask, render_template, send_from_directory, request, redirect, url_for, session, flash, send_file
from datetime import datetime, timedelta
import io
import os

# PDF generator
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

app = Flask(__name__)

      

app.secret_key = "your_secret_key_here"  # Change this in production
app.permanent_session_lifetime = timedelta(minutes=30)

# Hardcoded account
USER_CREDENTIALS = {"username": "admin", "password": "qms123"}


# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == USER_CREDENTIALS["username"] and password == USER_CREDENTIALS["password"]:
            session.permanent = True
            session["user"] = username
            flash("Login successful!", "success")
            return redirect(url_for("home"))  # Go to index.html
        else:
            flash("Invalid username or password", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out successfully", "info")
    return redirect(url_for("login"))


# ---------------- PROTECT ROUTES ----------------
@app.before_request
def require_login():
    allowed_routes = ["login", "static"]
    if request.endpoint not in allowed_routes and "user" not in session:
        return redirect(url_for("login"))


# ---------------- AUDITS ----------------
@app.route("/audits")
def audits():
    return render_template("audits.html")


@app.route("/audit_years")
def audit_years():
    years = [2025, 2024, 2023, 2022, 2021]
    return render_template("audit_years.html", years=years)


@app.route("/audits/<int:year>")
def audit_categories(year):
    categories = ["CMMI", "ISO", "Internal Audits"]
    return render_template("audit_categories.html", year=year, categories=categories)


@app.route("/audits/<int:year>/<category>")
def audit_table(year, category):
    audit_data = [
        {"name": f"{category} Audit Report 1", "date": f"{year}-01-12", "status": "Scheduled", "auditor": "John Smith"},
        {"name": f"{category} Audit Report 2", "date": f"{year}-03-21", "status": "Completed", "auditor": "Emily Johnson"},
        {"name": f"{category} Audit Report 3", "date": f"{year}-06-15", "status": "Completed", "auditor": "Michael Brown"}
    ]
    return render_template("audit_table.html", year=year, category=category, audits=audit_data)


@app.route("/planner", methods=["GET", "POST"])
def planner():
    planner_data = [
        {"name": "ISO 9001 Internal Audit", "date": "2025-08-15", "status": "Scheduled", "auditor": "Sarah Lee"},
        {"name": "CMMI Process Review", "date": "2025-09-10", "status": "Planned", "auditor": "John Smith"}
    ]

    if request.method == "POST":
        new_audit = {
            "name": request.form["name"],
            "date": request.form["date"],
            "status": request.form["status"],
            "auditor": request.form["auditor"]
        }
        planner_data.append(new_audit)

    return render_template("planner.html", audits=planner_data)

@app.route("/audit_logs/<int:audit_id>")
def audit_logs(audit_id):
    logs = [
        {"date": "2025-07-21", "action": "Audit created"},
        {"date": "2025-07-22", "action": "Initial review done"},
        {"date": "2025-07-25", "action": "Follow-up added"},
    ]
    return render_template("audit_logs.html", audit_id=audit_id, logs=logs)



@app.route("/audit_review")
def audit_review():
    audits = [
        {
            "id": 1,
            "title": "Supplier Quality Audit completed",
            "auditor": "Tom White",
            "date": "20 July 2025",
            "department": "Procurement",
            "project": "Supplier Onboarding",
            "compliance": "Compliant"
        },
        {
            "id": 2,
            "title": "Planning for ISO 27001 Security Audit started",
            "auditor": "Jane Smith",
            "date": "5 Aug 2025",
            "department": "IT Security",
            "project": "ISO Certification",
            "compliance": "Non-Compliant"
        }
    ]
    return render_template("audit_review.html", audits=audits)



# ---------------- DOC REPO ----------------
docs_by_department = {
    "Quality Engineering": {
        "01_PP_Project_Planning": [
            {"name": "Project Plan", "version": "v1.0", "owner": "John Smith", "last_updated": "2025-07-01", "file": "project_plan.pdf"}
        ],
        "02_PMC_Project_Monitoring_Control": [
            {"name": "Monitoring Report", "version": "v1.2", "owner": "Jane Doe", "last_updated": "2025-06-15", "file": "monitoring_report.pdf"}
        ],
        "03_REQM_Requirements_Management": [
            {"name": "Requirements Document", "version": "v1.5", "owner": "Mike Brown", "last_updated": "2025-05-10", "file": "requirements_doc.pdf"}
        ]
    },
    "Operations": {
        "01_PP_Project_Planning": [
            {"name": "Project Plan", "version": "v1.0", "owner": "John Smith", "last_updated": "2025-07-01", "file": "project_plan.pdf"}
        ],
        "02_PMC_Project_Monitoring_Control": [
            {"name": "Monitoring Report", "version": "v1.2", "owner": "Jane Doe", "last_updated": "2025-06-15", "file": "monitoring_report.pdf"}
        ],
        "03_REQM_Requirements_Management": [
            {"name": "Requirements Document", "version": "v1.5", "owner": "Mike Brown", "last_updated": "2025-05-10", "file": "requirements_doc.pdf"}
        ]
    },
    "Intelligent Automation": {
        "01_PP_Project_Planning": [
            {"name": "Project Plan", "version": "v1.0", "owner": "John Smith", "last_updated": "2025-07-01", "file": "project_plan.pdf"}
        ],
        "02_PMC_Project_Monitoring_Control": [
            {"name": "Monitoring Report", "version": "v1.2", "owner": "Jane Doe", "last_updated": "2025-06-15", "file": "monitoring_report.pdf"}
        ],
        "03_REQM_Requirements_Management": [
            {"name": "Requirements Document", "version": "v1.5", "owner": "Mike Brown", "last_updated": "2025-05-10", "file": "requirements_doc.pdf"}
        ]
    },
    "Data Analytics": {
        "01_PP_Project_Planning": [
            {"name": "Project Plan", "version": "v1.0", "owner": "John Smith", "last_updated": "2025-07-01", "file": "project_plan.pdf"}
        ],
        "02_PMC_Project_Monitoring_Control": [
            {"name": "Monitoring Report", "version": "v1.2", "owner": "Jane Doe", "last_updated": "2025-06-15", "file": "monitoring_report.pdf"}
        ],
        "03_REQM_Requirements_Management": [
            {"name": "Requirements Document", "version": "v1.5", "owner": "Mike Brown", "last_updated": "2025-05-10", "file": "requirements_doc.pdf"}
        ]
    },
      "QMS": {
        "01_PP_Project_Planning": [
            {"name": "Project Plan", "version": "v1.0", "owner": "John Smith", "last_updated": "2025-07-01", "file": "project_plan.pdf"}
        ],
        "02_DAR_REPORT": [
            {"name": "Monitoring Report", "version": "v1.2", "owner": "Jane Doe", "last_updated": "2025-06-15", "file": "monitoring_report.pdf"}
        ],
        "03_REQM_Requirements_Management": [
            {"name": "Requirements Document", "version": "v1.5", "owner": "Mike Brown", "last_updated": "2025-05-10", "file": "requirements_doc.pdf"}
        ]
    },
}

@app.route("/documents")
def documents():
    return render_template("documents_departments.html", departments=docs_by_department)


@app.route("/documents/<department>")
def department_folders(department):
    clauses = docs_by_department.get(department, {})
    return render_template("documents_clauses.html", department=department, clauses=clauses)


@app.route("/documents/<department>/<clause>")
def clause_documents(department, clause):
    docs = docs_by_department.get(department, {}).get(clause, [])
    return render_template("documents_list.html", department=department, clause=clause, docs=docs)


@app.route("/view/<filename>")
def view_pdf(filename):
    pdf_dir = os.path.join(app.root_path, "static", "pdfs")
    return send_from_directory(pdf_dir, filename)


# ---------------- MAIN PAGES ----------------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/home")
def home():
    return render_template("index.html")


@app.route("/training")
def training():
    return render_template("training.html")


# ======= COMPLIANCE CHECKER (new) =======
@app.route("/compliance", methods=["GET"])
def compliance():
    # Landing page only; we simulate results in the front-end
    audit_types = [
        "Supplier Audit",
        "Design Verification Audit",
        "Process Validation Audit",
        "Complaints Audit",
        "DAR Audit"
    ]
    categories = [
        "Identify Issue", "Initiate DAR", "Investigate Issue",
        "Plan Action", "Implementation", "Effectiveness Check",
        "Risk Assessment", "Communication", "Containment"
    ]
    return render_template("compliance.html", audit_types=audit_types, categories=categories)


@app.route("/generate_compliance_report", methods=["POST"])
def generate_compliance_report():
    """
    Generates a pretty dummy PDF based on form values coming from the compliance UI.
    Requires: pip install reportlab
    """
    audit_type = request.form.get("audit_type", "N/A")
    score = request.form.get("score", "0")
    good_feedback = request.form.getlist("good_feedback[]")
    bad_feedback = request.form.getlist("bad_feedback[]")
    chosen_categories = request.form.get("chosen_categories", "")

    # Build PDF in-memory
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elems = []

    title = f"Compliance Report - {audit_type}"
    elems.append(Paragraph(title, styles["Title"]))
    elems.append(Spacer(1, 12))
    elems.append(Paragraph(f"Generated on: {datetime.now().strftime('%d %b %Y, %H:%M')}", styles["Normal"]))
    elems.append(Paragraph(f"Overall Compliance Score: <b>{score}%</b>", styles["Heading3"]))
    elems.append(Spacer(1, 6))

    # Categories table
    elems.append(Paragraph("Selected Categories", styles["Heading4"]))
    if chosen_categories:
        cat_rows = [[c] for c in chosen_categories.split(",")]
    else:
        cat_rows = [["No categories selected"]]
    cat_table = Table(cat_rows, colWidths=[450])
    cat_table.setStyle(TableStyle([
        ("BOX", (0,0), (-1,-1), 0.5, colors.grey),
        ("INNERGRID", (0,0), (-1,-1), 0.25, colors.lightgrey),
        ("BACKGROUND", (0,0), (-1,-1), colors.whitesmoke),
        ("FONTNAME", (0,0), (-1,-1), "Helvetica")
    ]))
    elems.append(cat_table)
    elems.append(Spacer(1, 10))

    # Good feedback
    elems.append(Paragraph("Good Feedback", styles["Heading4"]))
    if good_feedback:
        for g in good_feedback:
            elems.append(Paragraph(f"• {g}", styles["Normal"]))
    else:
        elems.append(Paragraph("No items.", styles["Normal"]))
    elems.append(Spacer(1, 8))

    # Opportunities / Bad feedback
    elems.append(Paragraph("Opportunities for Review", styles["Heading4"]))
    if bad_feedback:
        for b in bad_feedback:
            elems.append(Paragraph(f"• {b}", styles["Normal"]))
    else:
        elems.append(Paragraph("No items.", styles["Normal"]))

    doc.build(elems)
    buffer.seek(0)

    filename = f"Compliance_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")



@app.route("/complaints")
def complaints():
    return render_template("complaints.html", datetime=datetime)


@app.route("/gamification")
def gamification():
    return render_template("gamification.html")


if __name__ == "__main__":
    app.run(debug=True)
