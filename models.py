# models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Initialize the database tool (we will link it to the app later)
db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False) 
    is_blacklisted = db.Column(db.Boolean, default=False) 

class StudentProfile(db.Model):
    __tablename__ = 'student_profile'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100)) 
    contact_number = db.Column(db.String(15))
    resume_file = db.Column(db.String(100))
    applications = db.relationship('Application', backref='student', lazy=True)
    user = db.relationship('User', backref='student_profile', uselist=False)

class CompanyProfile(db.Model):
    __tablename__ = 'company_profile'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    company_name = db.Column(db.String(100), nullable=False)
    hr_contact = db.Column(db.String(100))
    website = db.Column(db.String(100))
    approval_status = db.Column(db.String(20), default='Pending') 
    drives = db.relationship('PlacementDrive', backref='company', lazy=True)
    user = db.relationship('User', backref='company_profile', uselist=False)

class PlacementDrive(db.Model):
    __tablename__ = 'placement_drive'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    drive_name = db.Column(db.String(100), nullable=False) 
    job_title = db.Column(db.String(100), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    eligibility_criteria = db.Column(db.Text)
    application_deadline = db.Column(db.Date)
    salary = db.Column(db.String(50)) 
    location = db.Column(db.String(100)) 
    status = db.Column(db.String(20), default='Pending') 
    applications = db.relationship('Application', backref='drive', lazy=True)

class Application(db.Model):
    __tablename__ = 'application'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Applied') 
    interview_mode = db.Column(db.String(50), default='Pending')
    remarks = db.Column(db.String(255), default='None')