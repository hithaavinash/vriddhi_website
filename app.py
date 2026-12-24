import json
import os
import re
import smtplib
import ssl
import threading
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
# Set SECRET_KEY in the server environment (systemd: Environment="SECRET_KEY=...").
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

SITE = {
    "name": "Vriddhi Constructions",
    "tagline": "Constructions & Civil Consultancy",
    "email": "constructionsvriddhi@gmail.com",
    "phone": "+91-9980-28-0116",
    "phone_raw": "919980280116",
    "address": ["Suvarna Residency, 1st Floor", "Marikamba Temple Road"],
    "year": datetime.now().year,
}

SERVICES = [
    {"icon": "home", "title": "Residential Construction",
     "text": "From independent homes to gated communities, built with quality materials and careful supervision."},
    {"icon": "building", "title": "Commercial Projects",
     "text": "Efficient execution of offices, malls and retail spaces, delivered on schedule."},
    {"icon": "factory", "title": "Industrial Buildings",
     "text": "Warehouses and industrial structures engineered for load, durability and safety."},
    {"icon": "ruler", "title": "Civil Consultancy",
     "text": "Planning, estimation, measurement and billing support with full transparency."},
]

PROJECTS = [
    {"img": "Bajpe.jpg", "title": "Bajpe Residential Project", "tag": "Residential"},
    {"img": "Kuntikana.jpg", "title": "Kuntikana Residential Project", "tag": "Residential"},
    {"img": "BG.jpg", "title": "Mangalore Residential Building", "tag": "Residential"},
    {"img": "Image2.jpg", "title": "Shivamoga Residential Building", "tag": "Residential"},
    {"img": "Image1.jpg", "title": "Madikeri Project - Phase 1", "tag": "Residential"},
    {"img": "Image5.jpg", "title": "Virajpete Industrial Warehouse", "tag": "Industrial"},
    {"img": "Image4.jpg", "title": "Residential Villa (3D Design)", "tag": "Design"},
]

PROCESS = [
    ("Consult", "We understand your plot, budget and requirements."),
    ("Plan & Estimate", "Designs, drawings and a transparent cost estimate."),
    ("Build", "Supervised construction with quality checks at every stage."),
    ("Handover", "Final measurement, clear billing and on-time handover."),
]

ENQUIRY_FILE = Path(app.instance_path) / "enquiries.jsonl"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _clean(value):
    """Strip CR/LF so user input can never inject extra mail headers."""
    return re.sub(r"[\r\n]+", " ", value).strip()


def _send_enquiry_email(form):
    """Email an enquiry via SMTP. Configured by environment variables:

    SMTP_HOST (default smtp.gmail.com), SMTP_PORT (default 587, STARTTLS),
    SMTP_USER, SMTP_PASSWORD (a Gmail *App Password*), MAIL_TO (default: company inbox).
    Runs in a background thread so the visitor never waits on the mail server.
    """
    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    if not (user and password):
        app.logger.warning("Enquiry saved but NOT emailed: SMTP_USER / SMTP_PASSWORD not set.")
        return

    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SMTP_PORT", "587"))
    to_addr = os.environ.get("MAIL_TO", SITE["email"])

    msg = EmailMessage()
    msg["Subject"] = f"New website enquiry from {_clean(form['name'])[:60]}"
    msg["From"] = f"Vriddhi Website <{user}>"
    msg["To"] = to_addr
    if EMAIL_RE.match(form["email"]):
        msg["Reply-To"] = _clean(form["email"])
    msg.set_content(
        "New enquiry from the Vriddhi Constructions website\n"
        "--------------------------------------------------\n"
        f"Name   : {form['name']}\n"
        f"Phone  : {form['phone'] or '-'}\n"
        f"Email  : {form['email'] or '-'}\n"
        f"Time   : {form['received']}\n\n"
        f"Message:\n{form['message']}\n"
    )

    def _worker():
        try:
            with smtplib.SMTP(host, port, timeout=20) as smtp:
                smtp.starttls(context=ssl.create_default_context())
                smtp.login(user, password)
                smtp.send_message(msg)
            app.logger.info("Enquiry email sent to %s", to_addr)
        except Exception:
            app.logger.exception("Failed to send enquiry email (enquiry is still saved in %s)", ENQUIRY_FILE)

    threading.Thread(target=_worker, daemon=True).start()


@app.context_processor
def inject_site():
    return {"site": SITE}


@app.route("/")
def home():
    return render_template("index.html", services=SERVICES, projects=PROJECTS[:3], process=PROCESS)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/services")
def services():
    return render_template("services.html", services=SERVICES, process=PROCESS)


@app.route("/projects")
def projects():
    return render_template("projects.html", projects=PROJECTS)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in ("name", "phone", "email", "message")}
        # Honeypot: real users never fill this hidden field.
        if request.form.get("website"):
            return redirect(url_for("contact"))
        errors = []
        if not form["name"]:
            errors.append("Please enter your name.")
        if not form["phone"] and not EMAIL_RE.match(form["email"]):
            errors.append("Please give a phone number or a valid email so we can reach you.")
        if len(form["message"]) < 10:
            errors.append("Please tell us a little about your project.")
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("contact.html", form=form), 400

        form = {k: v[:2000] for k, v in form.items()}
        form["received"] = datetime.now(timezone.utc).isoformat()
        ENQUIRY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with ENQUIRY_FILE.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(form) + "\n")
        _send_enquiry_email(form)
        flash("Thank you! We have received your enquiry and will call you soon.", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html", form={})


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
