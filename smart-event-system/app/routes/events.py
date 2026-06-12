from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Event, Registration, User
import qrcode, os
from flask import send_file
from app.utils import generate_certificate
from flask import send_file


events = Blueprint("events", __name__)

@events.route("/student/dashboard")
@login_required
def student_dashboard():
    all_events = Event.query.all()
    registrations = Registration.query.filter_by(student_id=current_user.id).all()
    registered_ids = [r.event_id for r in registrations]
    return render_template("student_dashboard.html", 
        events=all_events, 
        registered_ids=registered_ids,
        registrations=registrations
    )

@events.route("/admin/dashboard")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        flash("Access denied!", "danger")
        return redirect(url_for("events.student_dashboard"))
    
    all_events = Event.query.all()
    
    # Stats for each event
    event_stats = []
    for event in all_events:
        total_registered = Registration.query.filter_by(event_id=event.id).count()
        total_attended = Registration.query.filter_by(event_id=event.id, attended=True).count()
        total_certificates = Registration.query.filter(
            Registration.event_id == event.id,
            Registration.certificate_path != None
        ).count()
        event_stats.append({
            "event": event,
            "registered": total_registered,
            "attended": total_attended,
            "certificates": total_certificates
        })

    # Overall stats
    total_events = len(all_events)
    total_students = User.query.filter_by(role="student").count()
    total_registrations = Registration.query.count()
    total_attended_all = Registration.query.filter_by(attended=True).count()

    return render_template("admin_dashboard.html",
        event_stats=event_stats,
        total_events=total_events,
        total_students=total_students,
        total_registrations=total_registrations,
        total_attended_all=total_attended_all
    )

@events.route("/admin/create-event", methods=["GET", "POST"])
@login_required
def create_event():
    if request.method == "POST":
        event = Event(
            title=request.form.get("title"),
            date=request.form.get("date"),
            venue=request.form.get("venue"),
            description=request.form.get("description")
        )
        db.session.add(event)
        db.session.commit()
        flash("Event created successfully!", "success")
        return redirect(url_for("events.admin_dashboard"))
    return render_template("create_event.html")

@events.route("/register/<int:event_id>")
@login_required
def register_event(event_id):
    existing = Registration.query.filter_by(
        student_id=current_user.id,
        event_id=event_id
    ).first()
    if existing:
        flash("Already registered!", "warning")
        return redirect(url_for("events.student_dashboard"))

    reg = Registration(student_id=current_user.id, event_id=event_id)
    db.session.add(reg)
    db.session.commit()

   # Generate QR Code
    qr_data = f"REG-{reg.id}-STUDENT-{current_user.id}-EVENT-{event_id}"
    qr_filename = f"qr_{reg.id}.png"
    qr_folder = os.path.abspath("static/qrcodes")
    os.makedirs(qr_folder, exist_ok=True)
    qr_path = os.path.join(qr_folder, qr_filename)
    qrcode.make(qr_data).save(qr_path)
    reg.qr_code_path = qr_filename
    db.session.commit()

    flash("Registered! Your QR code is ready.", "success")
    return redirect(url_for("events.student_dashboard"))

@events.route("/qr/<int:event_id>")
@login_required
def view_qr(event_id):
    reg = Registration.query.filter_by(
        student_id=current_user.id,
        event_id=event_id
    ).first()
    if not reg:
        flash("Registration not found!", "danger")
        return redirect(url_for("events.student_dashboard"))
    event = Event.query.get(event_id)
    return render_template("view_qr.html", reg=reg, event=event)

@events.route("/admin/attendance/<int:event_id>")
@login_required
def view_attendance(event_id):
    registrations = Registration.query.filter_by(event_id=event_id).all()
    event = Event.query.get(event_id)
    students = []
    for r in registrations:
        student = User.query.get(r.student_id)
        students.append({
            "name": student.name,
            "email": student.email,
            "attended": r.attended,
            "reg_id": r.id
        })
    return render_template("attendance.html", students=students, event=event)

@events.route("/admin/mark-attendance/<int:reg_id>")
@login_required
def mark_attendance(reg_id):
    reg = Registration.query.get(reg_id)
    if reg:
        reg.attended = True
        db.session.commit()
        flash("Attendance marked!", "success")
    return redirect(url_for("events.view_attendance", event_id=reg.event_id))

@events.route("/admin/generate-certificate/<int:reg_id>")
@login_required
def generate_cert(reg_id):
    reg = Registration.query.get(reg_id)
    if not reg or not reg.attended:
        flash("Student has not attended the event!", "danger")
        return redirect(url_for("events.admin_dashboard"))

    student = User.query.get(reg.student_id)
    event = Event.query.get(reg.event_id)

    filename = generate_certificate(
        student_name=student.name,
        event_name=event.title,
        event_date=event.date,
        reg_id=reg.id
    )

    reg.certificate_path = filename
    db.session.commit()
    flash(f"Certificate generated for {student.name}!", "success")
    return redirect(url_for("events.view_attendance", event_id=event.id))

@events.route("/download-certificate/<int:reg_id>")
@login_required
def download_certificate(reg_id):
    reg = Registration.query.get(reg_id)
    if not reg or not reg.certificate_path:
        flash("Certificate not found!", "danger")
        return redirect(url_for("events.student_dashboard"))
    cert_path = os.path.join(os.path.abspath("certificates"), reg.certificate_path)
    return send_file(cert_path, as_attachment=True)