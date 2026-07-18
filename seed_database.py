# seed_database.py

# We import 'app' to get the server context, and our models from 'models.py'
from app import app
from models import db, User, CompanyProfile, StudentProfile
from werkzeug.security import generate_password_hash

# Everything must run inside the app_context so SQLAlchemy knows which database to talk to
with app.app_context():
    print("Starting the database seeding process...\n")

    # ---------------------------------------------------------
    # 1. FORGING THE ADMIN (The Principal)
    # ---------------------------------------------------------
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            password=generate_password_hash('admin123'),
            role='admin'
        )
        db.session.add(admin_user)
        print(" [+] Admin 'Master Key' created!")
        print("     Username: admin | Password: admin123\n")
    else:
        print(" [-] Admin already exists. Skipping...\n")

    # ---------------------------------------------------------
    # 2. FORGING THE TEST COMPANY
    # ---------------------------------------------------------
    if not User.query.filter_by(username='testcompany').first():
        company_user = User(
            username='testcompany',
            password=generate_password_hash('company123'),
            role='company'
        )
        db.session.add(company_user)
        
        # Flush to generate the User ID before committing
        db.session.flush() 

        company_profile = CompanyProfile(
            user_id=company_user.id,
            company_name='Tech Solutions Inc.',
            hr_contact='hr@techsolutions.com',
            website='www.techsolutions.com',
            approval_status='Pending' 
        )
        db.session.add(company_profile)
        print(" [+] Test Company created!")
        print("     Username: testcompany | Password: company123\n")
    else:
        print(" [-] Test Company already exists. Skipping...\n")

    # ---------------------------------------------------------
    # 3. FORGING THE TEST STUDENT
    # ---------------------------------------------------------
    if not User.query.filter_by(username='teststudent').first():
        student_user = User(
            username='teststudent',
            password=generate_password_hash('student123'),
            role='student'
        )
        db.session.add(student_user)
        
        # Flush to generate the User ID before committing
        db.session.flush() 

        student_profile = StudentProfile(
            user_id=student_user.id,
            name='Alex Student',
            department='Computer Science and Engineering',
            contact_number='9876543210',
            resume_file='alex_resume.pdf'
        )
        db.session.add(student_profile)
        print(" [+] Test Student created!")
        print("     Username: teststudent | Password: student123\n")
    else:
        print(" [-] Test Student already exists. Skipping...\n")

    # ---------------------------------------------------------
    # 4. COMMIT EVERYTHING
    # ---------------------------------------------------------
    # This officially locks all three users into the database permanently.
    db.session.commit()
    print("========================================")
    print("Database seeding complete! You are ready to test.")
    print("========================================")