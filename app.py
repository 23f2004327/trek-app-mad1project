from flask import Flask
from flask_login import LoginManager
from model import db
app=Flask(__name__)
app.config['SECRET_KEY']='abc123'
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///trekking_db.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False
db.init_app(app)
login_manager=LoginManager(app)
login_manager.login_view='login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
from model import User,Trek,Booking,Staff
from werkzeug.security import generate_password_hash
if __name__=='__main__':
    with app.app_context():
        db.create_all()
        admin_exists=User.query.filter_by(role='admin').first()
        if not admin_exists:
            admin=User(
                user_name='Admin',
                email='Admin_trek@gmail.com',
                password=generate_password_hash('Admin123'),
                role='admin',
                account_status='Active'
                )
            db.session.add(admin)
            db.session.commit()
            print('Admin created')
    app.run(debug=True)
    