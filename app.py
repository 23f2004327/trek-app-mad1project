from flask import Flask
from flask_login import LoginManager
from model import db
from model import User,Trek,Booking,Staff
from werkzeug.security import generate_password_hash,check_password_hash
from flask import render_template, request, redirect,url_for,flash
from flask_login import login_user, logout_user , login_required, current_user 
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

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email')
        password=request.form.get('password')
        user=User.query.filter_by(email=email).first()

        
        if user and check_password_hash(user.password,password):
            login_user(user)
            if user.role=='admin':
                 return redirect(url_for('admin_dashboard'))
            elif user.role=='staff':
                return redirect(url_for('staff_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid email or password','danger')
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        user_name=request.form.get('user_name')
        email=request.form.get('email')
        password=request.form.get('password')
        role=request.form.get('role')
        existing=User.query.filter_by(email=email).first()
        if existing:
            flash('Email already registered','danger')
            return redirect(url_for('register'))
        new_user=User(
            user_name=user_name,
            email=email,
            password=generate_password_hash(password),
            role=role,
            account_status='Active'
        )
        db.session.add(new_user)
        db.session.commit()
        if role == 'staff':
            profile=Staff(user_id=new_user.user_id,name=user_name,contact='',Status='Pending')
            db.session.add(profile)
            db.session.commit()

        flash('Registration successful,please log in','success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/admin/dashboard/')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied','danger')
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html')

@app.route('/staff/dashboard')
@login_required
def staff_dashboard():
    if current_user.role != 'staff':
        flash('Access denied','danger')
        return redirect(url_for('login'))
    profile=Staff.query.filter_by(user_id=current_user.user_id).first()
    if profile and profile.Status != 'Approved':
        return render_template('staff_pending.html')
    return render_template('staff_dashboard.html')

@app.route('/user/dashboard')
@login_required 
def user_dashboard():
    if current_user.role != 'trekker':
        flash('Access denied','danger')
        return redirect(url_for('login'))
    return render_template('user_dashboard.html')
    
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


    
                          




    