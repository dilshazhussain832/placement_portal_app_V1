from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    
    education = db.Column(db.String(200))
    skills = db.Column(db.String(200))
    resume = db.Column(db.String(200))
    blocked = db.Column(db.Integer, default=0)


class Drive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_title = db.Column(db.String(100))
    company_id = db.Column(db.Integer)
    location = db.Column(db.String(100))
    salary = db.Column(db.String(50))
    approved = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    drive_id = db.Column(db.Integer)
    status = db.Column(db.String(20), default="Applied")


class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    approved = db.Column(db.Integer, default=0)

    description = db.Column(db.String(200))
    location = db.Column(db.String(100))
    blocked = db.Column(db.Integer, default=0)


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
