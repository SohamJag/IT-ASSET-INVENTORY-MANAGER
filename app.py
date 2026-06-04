import os
from flask import Flask
from models import db, Employee
from seed import seed_data
from routes import main_bp

def create_app():
    app = Flask(__name__)
    
    # Configure directories
    base_dir = os.path.abspath(os.path.dirname(__file__))
    db_dir = os.path.join(base_dir, 'database')
    os.makedirs(db_dir, exist_ok=True)
    
    # Flask settings
    app.config['SECRET_KEY'] = 'dev-secret-key-12345'
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(db_dir, 'inventory.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize DB
    db.init_app(app)
    
    # Register routes blueprint
    app.register_blueprint(main_bp)
    
    # Initialize DB and seed if empty
    with app.app_context():
        db.create_all()
        # Seed if there are no employees
        if Employee.query.first() is None:
            print("Database is empty. Seeding sample data...")
            seed_data()
        else:
            print("Database already contains data. Skipping seeding.")
            
    return app

if __name__ == '__main__':
    app = create_app()
    # Run on port 5001 since the metadata shows active port is 5001,
    # or just use default port or whatever, but 5001 matches their previous Help Desk tracker.
    # Let's run on 127.0.0.1:5001.
    app.run(debug=True, port=5001)
