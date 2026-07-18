# app.py
from flask import Flask

# Import the database from your models file
from models import db 

# Import the Blueprint extension cord from your routes file
from routes import main_bp

app = Flask(__name__)

# Configure settings
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement_portal.db'
app.config['SECRET_KEY'] = 'your_very_secret_key_here'

# Plug the database into the app
db.init_app(app)

# Plug the routes into the app
app.register_blueprint(main_bp)

# Start the server
if __name__ == '__main__':
    with app.app_context():
        # This reads models.py and generates the SQLite file
        db.create_all() 
    
    app.run(debug=True)