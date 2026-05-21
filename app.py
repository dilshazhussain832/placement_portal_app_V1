from flask import Flask, render_template, request, redirect, session
from models import db, Student, Drive, Application, Company, Admin
import os
from werkzeug.utils import secure_filename



app = Flask(__name__)

app.secret_key = "secret123"

UPLOAD_FOLDER = "static/resumes"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)



@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role")
        email = request.form.get("email")
        password = request.form.get("password")

        if role == "student":
            user = Student.query.filter_by(email=email, password=password, blocked=0).first()

            if user:
                session["student"] = user.id
                return redirect("/student")
            else:
                return "Invalid credentials"
            
        elif role == "company":
            user = Company.query.filter_by(email=email, password=password, approved=1, blocked=0).first()

            if user:
                session["company"] = user.id
                return redirect("/company")
            else:
                return "Invalid credentials or company not approved yet"
            
        elif role == "admin":
            user = Admin.query.filter_by(email=email, password=password).first()

            if user:
                session["admin"] = user.id
                return redirect("/admin")
            else:
                return "Invalid credentials"
            
    return render_template("login.html")


@app.route("/register_student", methods=["GET", "POST"])
def register_student():
    if request.method == "POST":

        file = request.files["resume"]
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        email = request.form.get("email")

        existing = Student.query.filter_by(email=email).first()

        if existing:
            return "Email already registered"

        s = Student(
            name = request.form.get("name"),
            email=email,
            password=request.form.get("password"),
            resume = filename
        )

        db.session.add(s)
        db.session.commit()

        return redirect("/")
    return render_template("register_student.html")


@app.route("/edit_profile", methods=["GET", "POST"])
def edit_profile():
    if "student" not in session:
        return redirect("/")
    
    s = Student.query.get(session["student"])

    if request.method == "POST":
        s.name = request.form.get("name")
        s.education = request.form.get("education")
        s.skills = request.form.get("skills")

        file = request.files.get("resume")
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            s.resume = filename
        db.session.commit()
        return redirect("/student")
    
    return render_template("edit_profile.html", s=s)

        

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/student")
def student_dashboard():
    if "student" not in session:
        return redirect("/")
    
    s = Student.query.get(session["student"])
    
    drives = Drive.query.filter_by(approved=1,status=1).all()

    companies = Company.query.all()

    applications = Application.query.filter_by(student_id=session["student"]).all()

    applied_ids = [a.drive_id for a in applications]

    applications_data = []

    for a in applications:
        d = Drive.query.get(a.drive_id)

        if not d:
            continue

        c = Company.query.get(d.company_id)

        if not c:
            continue

        applications_data.append({
            "job": d.job_title,
            "company": c.name,
            "status": a.status
        })
    
    return render_template("student_dashboard.html", drives=drives, applications_data=applications_data, companies=companies, s=s, applied_ids=applied_ids)
    

@app.route("/apply/<int:drive_id>")
def apply(drive_id):
    if "student" not in session:
        return redirect("/")
    
    student_id = session["student"]

    #check duplicate
    existing = Application.query.filter_by(
        student_id=student_id,
        drive_id=drive_id
    ).first()

    if not existing:
        app_obj = Application(
            student_id=student_id,
            drive_id=drive_id
        )
        db.session.add(app_obj)
        db.session.commit()
    return redirect("/student")

@app.route("/register_company", methods=["GET", "POST"])
def register_company():
    if request.method == "POST":

        email = request.form.get("email")

        existing = Company.query.filter_by(email=email).first()

        if existing:
            return "Company already registered"

        c = Company(
            name = request.form.get("name"),
            email = email,
            password = request.form.get("password")
        )
        db.session.add(c)
        db.session.commit()

        return redirect("/")
    
    return render_template("register_company.html")

@app.route("/company")
def company_dashboard():
    if "company" not in session:
        return redirect("/")
    
    drives = Drive.query.filter_by(company_id=session["company"]).all()
    c = Company.query.get(session["company"])

    data=[]
    for d in drives:
        count = Application.query.filter_by(drive_id=d.id).count()
        data.append((d, count))

    return render_template("company_dashboard.html", drives=drives, data=data, c=c)

@app.route("/company_profile")
def company_profile():
    if "company" not in session:
        return redirect("/")
    
    c = Company.query.get(session["company"])

    return render_template("company_profile.html", c=c)

@app.route("/edit_company", methods=["GET", "POST"])
def edit_company():
    if "company" not in session:
        return redirect("/")
    
    c = Company.query.get(session["company"])

    if request.method == "POST":
        c.description = request.form.get("description")
        c.location = request.form.get("location")

        db.session.commit()
        return redirect("/company_profile")
    
    return render_template("edit_company.html", c=c)


@app.route("/admin")
def admin_dashboard():
    if "admin" not in session:
        return redirect("/")
    
    search = request.args.get("search")

    if search:
        companies = Company.query.filter(Company.name.contains(search)).all()
        students = Student.query.filter((Student.name.contains(search)) | (Student.email.contains(search))).all()
    else:
        companies = Company.query.all()
        students = Student.query.all()
        
    drives = Drive.query.all()
    

    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = Drive.query.count()
    total_applications = Application.query.count()

    return render_template("admin_dashboard.html", companies=companies, drives=drives, students=students, total_students=total_students, total_companies=total_companies, total_drives=total_drives, total_applications=total_applications)

@app.route("/create_drive", methods=["POST"])
def create_drive():
    if "company" not in session:
        return redirect("/")
    
    company = Company.query.get(session["company"])

    if company.approved != 1:
        return "Company not approved yet"

    d = Drive(
        job_title = request.form.get("job_title"),
        location = request.form.get("location"),
        salary = request.form.get("salary"),
        company_id = session["company"],
        approved=0,
        status=1
    )

    db.session.add(d)
    db.session.commit()

    return redirect("/company")

@app.route("/toggle_drive/<int:id>")
def toggle_drive(id):
    if "company" not in session:
        return redirect("/")
    
    d = Drive.query.get(id)

    if d.status == 1:
        d.status = 0
    else:
        d.status = 1

    db.session.commit()

    return redirect("/company")

@app.route("/approve_company/<int:company_id>")
def approve_company(company_id):
    if "admin" not in session:
        return redirect("/")
    
    c = Company.query.get(company_id)
    c.approved = 1
    db.session.commit()

    return redirect("/admin")

@app.route("/reject_company/<int:id>")
def reject_company(id):
    if "admin" not in session:
        return redirect("/")
    
    c = Company.query.get(id)
    db.session.delete(c)
    db.session.commit()
    return redirect("/admin")

@app.route("/blacklist_company/<int:id>")
def blacklist_company(id):
    if "admin" not in session:
        return redirect("/")
    
    c = Company.query.get(id)
    c.blocked = 1
    db.session.commit()

    return redirect("/admin")

@app.route("/blacklist_student/<int:id>")
def blacklist_student(id):
    if "admin" not in session:
        return redirect("/")
    
    s = Student.query.get(id)
    s.blocked = 1
    db.session.commit()

    return redirect("/admin")

@app.route("/approve_drive/<int:id>")
def approve_drive(id):
    if "admin" not in session:
        return redirect("/")
    
    d = Drive.query.get(id)
    d.approved = 1
    db.session.commit()

    return redirect("/admin")

@app.route("/reject_drive/<int:id>")
def reject_drive(id):
    if "admin" not in session:
        return redirect("/")
    
    d = Drive.query.get(id)
    db.session.delete(d)
    db.session.commit()
    return redirect("/admin")

@app.route("/company_applications/<int:drive_id>")
def company_applications(drive_id):
    if "company" not in session:
        return redirect("/")
    
    applications = Application.query.filter_by(drive_id=drive_id).all()
    students = Student.query.all()

    return render_template("company_applications.html", applications=applications, students=students,drive_id=drive_id)

@app.route("/update_status/<int:id>/<status>")
def update_status(id, status):
    if "company" not in session:
        return redirect("/")
    
    app_obj = Application.query.get(id)
    app_obj.status = status
    db.session.commit()

    return redirect(request.referrer)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        if not Admin.query.first():
            admin = Admin(email="admin@iitm.com", password="admin")
            db.session.add(admin)
            db.session.commit()

    app.run(debug=True)