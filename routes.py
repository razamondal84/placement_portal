# routes.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from functools import wraps
from datetime import datetime

# Import the database tools we just built in models.py
from models import db, User, StudentProfile, CompanyProfile, PlacementDrive, Application

# Create the Blueprint (Think of this as a mini-app extension cord)
main_bp = Blueprint('main', __name__)


# ==========================================
# CUSTOM DECORATORS (The Bouncers)
# ==========================================
def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'student':
            flash("Access Denied. Student portal only.")
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash("Access Denied. Admin privileges required.")
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function

def company_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'company':
            flash("Access Denied. Company portal only.")
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function


# ==========================================
# PUBLIC ROUTES
# ==========================================
@main_bp.route('/', methods=['GET'])
def index():
    # Notice we now redirect to 'main.login' because it belongs to the blueprint
    return redirect(url_for('main.login'))

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        typed_username = request.form.get('username')
        typed_password = request.form.get('password')
        user = User.query.filter_by(username=typed_username).first()
        
        if user and check_password_hash(user.password, typed_password):
            if user.is_blacklisted:
                flash("Your account has been blacklisted by the Admin.")
                return redirect(url_for('main.login'))
                
            if user.role == 'company':
                company_profile = CompanyProfile.query.filter_by(user_id=user.id).first()
                if company_profile and company_profile.approval_status != 'Approved':
                    flash("Your account is pending Admin approval.")
                    return redirect(url_for('main.login'))
            
            session['user_id'] = user.id
            session['role'] = user.role
            
            if user.role == 'admin':
                return redirect(url_for('main.admin_dashboard'))
            elif user.role == 'company':
                return redirect(url_for('main.company_dashboard'))
            elif user.role == 'student':
                return redirect(url_for('main.student_dashboard'))
        else:
            flash("Invalid username or password.")
            return redirect(url_for('main.login'))

    return render_template('login.html')

@main_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for('main.login'))


# ==========================================
# ADMIN ROUTES
# ==========================================
@main_bp.route('/admin_dashboard')
@admin_required  
def admin_dashboard():
    total_students = StudentProfile.query.count()
    total_companies = CompanyProfile.query.count()
    total_drives = PlacementDrive.query.count()
    
    pending_companies = CompanyProfile.query.filter_by(approval_status='Pending').all()
    pending_drives = PlacementDrive.query.filter_by(status='Pending').all()
    
    all_students = StudentProfile.query.all()
    all_companies = CompanyProfile.query.all()
    
    return render_template('admin_dashboard.html', 
                           t_students=total_students, t_companies=total_companies, t_drives=total_drives,
                           p_companies=pending_companies, p_drives=pending_drives,
                           students=all_students, companies=all_companies)

@main_bp.route('/admin/approve_company/<int:company_id>', methods=['POST'])
@admin_required
def approve_company(company_id):
    company = CompanyProfile.query.get_or_404(company_id)
    company.approval_status = 'Approved'
    db.session.commit()
    flash(f"Company '{company.company_name}' has been approved.")
    return redirect(url_for('main.admin_dashboard'))

@main_bp.route('/admin/approve_drive/<int:drive_id>', methods=['POST'])
@admin_required
def approve_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'Approved'
    db.session.commit()
    flash(f"Drive '{drive.job_title}' has been approved.")
    return redirect(url_for('main.admin_dashboard'))

@main_bp.route('/admin/blacklist_user/<int:user_id>', methods=['POST'])
@admin_required
def blacklist_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_blacklisted = True 
    db.session.commit()
    flash(f"User '{user.username}' has been blacklisted.")
    return redirect(url_for('main.admin_dashboard'))


# ==========================================
# COMPANY ROUTES
# ==========================================
@main_bp.route('/company_dashboard')
@company_required
def company_dashboard():
    current_company = CompanyProfile.query.filter_by(user_id=session['user_id']).first()
    my_drives = PlacementDrive.query.filter_by(company_id=current_company.id).all()
    return render_template('company_dashboard.html', drives=my_drives, company=current_company)

@main_bp.route('/create_drive', methods=['GET', 'POST'])
@company_required  
def create_drive():
    current_company = CompanyProfile.query.filter_by(user_id=session['user_id']).first()
    
    if current_company.approval_status != 'Approved':
        flash("You cannot create a drive until the Admin approves your account.")
        return redirect(url_for('main.company_dashboard'))

    if request.method == 'POST':
        form_deadline_str = request.form.get('application_deadline')
        form_deadline = datetime.strptime(form_deadline_str, '%Y-%m-%d').date()

        new_drive = PlacementDrive(
            company_id=current_company.id, 
            drive_name=request.form.get('drive_name'),
            job_title=request.form.get('job_title'),
            job_description=request.form.get('job_description'),
            eligibility_criteria=request.form.get('eligibility_criteria'),
            application_deadline=form_deadline,
            salary=request.form.get('salary'),
            location=request.form.get('location'),
            status='Pending' 
        )

        db.session.add(new_drive)
        db.session.commit()
        flash("Placement Drive created successfully! Pending Admin approval.")
        return redirect(url_for('main.company_dashboard'))

    return render_template('create_drive.html')

@main_bp.route('/drive_applications/<int:drive_id>')
@company_required
def view_applications(drive_id):
    current_company = CompanyProfile.query.filter_by(user_id=session['user_id']).first()
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    if drive.company_id != current_company.id:
        flash("Unauthorized access.")
        return redirect(url_for('main.company_dashboard'))
        
    applications = Application.query.filter_by(drive_id=drive_id).all()
    return render_template('drive_applications.html', drive=drive, applications=applications)

@main_bp.route('/update_application/<int:app_id>', methods=['POST'])
@company_required
def update_application(app_id):
    application = Application.query.get_or_404(app_id)
    application.status = request.form.get('status')
    application.interview_mode = request.form.get('interview_mode')
    application.remarks = request.form.get('remarks')
    
    db.session.commit()
    flash("Student application updated successfully!")
    return redirect(url_for('main.view_applications', drive_id=application.drive_id))


# ==========================================
# STUDENT ROUTES
# ==========================================
@main_bp.route('/student_dashboard')
@student_required  
def student_dashboard():
    approved_drives = PlacementDrive.query.filter_by(status='Approved').all()
    return render_template('student_dashboard.html', available_drives=approved_drives)

@main_bp.route('/apply/<int:drive_id>')
@student_required
def apply_to_drive(drive_id):
    current_user_id = session['user_id']
    student = StudentProfile.query.filter_by(user_id=current_user_id).first()
    
    existing_application = Application.query.filter_by(
        student_id=student.id, 
        drive_id=drive_id
    ).first()
    
    if existing_application:
        flash("You have already applied for this placement drive.")
        return redirect(url_for('main.student_dashboard'))
        
    new_application = Application(
        student_id=student.id,
        drive_id=drive_id,
        status='Applied',
        interview_mode='Pending',
        remarks='None'
    )
    db.session.add(new_application)
    db.session.commit()
    
    flash("Application submitted successfully!")
    return redirect(url_for('main.student_dashboard'))

@main_bp.route('/student_history')
@student_required  
def student_history():
    current_user_id = session['user_id']
    student = StudentProfile.query.filter_by(user_id=current_user_id).first()
    my_applications = Application.query.filter_by(student_id=student.id).all()
    return render_template('student_history.html', history=my_applications)