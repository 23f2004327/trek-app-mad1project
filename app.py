from flask import Flask
from flask_login import LoginManager
from model import db
from model import User,Trek,Booking,Staff
from werkzeug.security import generate_password_hash,check_password_hash
from flask import render_template, request, redirect,url_for,flash
from flask_login import login_user, logout_user , login_required, current_user 
from datetime import date 
from sqlalchemy import func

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
            if user.account_status=='Blacklisted':
                flash('Your account is blacklisted','danger')
                return redirect(url_for('login'))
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
            profile=Staff(user_id=new_user.id,name=user_name,contact='',Status='Pending')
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

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied','danger')
        return redirect(url_for('login'))
    all_users=User.query.filter_by(role='member').all()
    trek_count=Trek.query.count()
    all_staff=Staff.query.all()
    all_bookings=Booking.query.all()
    return render_template('admin_dashboard.html',
        all_users=all_users,
        trek_count=trek_count,
        all_staff=all_staff,
        all_bookings=all_bookings)

@app.route('/admin/trek/add',methods=['GET','POST'])
@login_required
def add_trek():
    if current_user.role !='admin':
        return redirect(url_for('login'))
    if request.method=='POST':
        start_date_str=request.form.get('start_date')
        start_date=date.fromisoformat(start_date_str) if start_date_str else None
        end_date_str=request.form.get('end_date')
        end_date=date.fromisoformat(end_date_str) if end_date_str else None
        new_trek=Trek(
            Trek_name=request.form.get('name'),
            location=request.form.get('location'),
            difficulty=request.form.get('difficulty'),
            duration=int(request.form.get('duration')),
            remaining_slots=int(request.form.get('slots')),
            Start_date=start_date,
            End_date=end_date,
            status=request.form.get('status','Pending')
        )
        db.session.add(new_trek)
        db.session.commit()
        flash('Trek has been added','success')
        return redirect(url_for('admin_dashboard'))
    return render_template('trek_form.html',trek=None)

@app.route('/admin/trek/edit/<int:trek_id>',methods=['GET','POST'])
@login_required
def edit_trek(trek_id):
    if current_user.role!='admin':
        return redirect(url_for('login'))
    trek=Trek.query.get_or_404(trek_id)
    if request.method=='POST':
        start_date_str=request.form.get('start_date')
        start_date=date.fromisoformat(start_date_str) if start_date_str else None
        end_date_str=request.form.get('end_date')
        end_date=date.fromisoformat(end_date_str) if end_date_str else None

        trek.Trek_name=request.form.get('name')
        trek.location=request.form.get('location')
        trek.difficulty=request.form.get('difficulty')
        trek.duration=int(request.form.get('duration'))
        trek.remaining_slots=int(request.form.get('slots'))
        trek.Start_date=start_date
        trek.End_date=end_date
        trek.status=request.form.get('status')
        db.session.commit()
        flash('Trek has been updated','success')
        return redirect(url_for('admin_dashboard'))
    return render_template('trek_form.html',trek=trek)

@app.route('/admin/trek/delete/<int:trek_id>')
@login_required
def delete_trek(trek_id):
    if current_user.role!='admin':
        return redirect(url_for('login'))
    trek=Trek.query.get_or_404(trek_id)
    db.session.delete(trek)
    db.session.commit()
    flash('Trek has been deleted','success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/staff/approve/<int:staff_id>')
@login_required
def approve_staff(staff_id):
    if current_user.role != 'admin':
        return redirect(url_for('login'))
    profile=Staff.query.get_or_404(staff_id)
    profile.Status='Approved'
    user=User.query.get(profile.user_id)
    if user:
        user.account_status='Active'
    db.session.commit()
    flash('Staff has been approved','success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/trek/assign/<int:trek_id>',methods=['GET','POST'])
@login_required
def assign_staff(trek_id):
    if current_user.role != 'admin':
        return redirect(url_for('login'))
    trek=Trek.query.get_or_404(trek_id)
    if request.method=='POST':
        staff_user_id=request.form.get('staff_user_id')
        trek.Leader_id=int(staff_user_id) if staff_user_id else None
        db.session.commit()
        flash('Guide has been assigned','success')
        return redirect(url_for('admin_treks'))
    approved_staff=Staff.query.filter_by(Status='Approved').all()
    return render_template('assign_staff.html',trek=trek,approved_staff=approved_staff)

@app.route('/admin/treks')
@login_required
def admin_treks():
    if current_user.role!='admin':
        return redirect(url_for('login'))
    q=request.args.get('q','')
    if q:
        if q.isdigit():
            treks=Trek.query.filter(Trek.Trek_id == int(q)).all()
        else:
            treks=Trek.query.filter(func.lower(Trek.Trek_name).like(f'%{q.lower()}%')).all()
    else:
        treks=Trek.query.all()
    return render_template('admin_treks.html',treks=treks,q=q)


@app.route('/admin/staff')
@login_required
def admin_staff():
    if current_user.role!='admin':
        return redirect(url_for('login'))
    q=request.args.get('q','')
    if q:
        if q.isdigit():
            staff_list=Staff.query.filter(Staff.Staff_id==int(q)).all()
        else:
            staff_list=Staff.query.filter(func.lower(Staff.name).like(f'%{q.lower()}%')).all()
    else:
        staff_list = Staff.query.all()
    return render_template('admin_staff.html',staff_list=staff_list,q=q)

@app.route('/admin/staff/blacklist/<int:staff_id>')
@login_required
def blacklist_staff(staff_id):
    if current_user.role != 'admin':
        return redirect(url_for('login'))
    profile=Staff.query.get_or_404(staff_id)
    profile.Status='Blacklisted'
    user=User.query.get(profile.user_id)
    if user:
        user.account_status='Blacklisted'
    db.session.commit()
    flash('Staff has been blacklisted','warning')
    return redirect(url_for('admin_staff'))

@app.route('/staff/dashboard')
@login_required
def staff_dashboard():
    if current_user.role != 'staff':
        flash('Access denied','danger')
        return redirect(url_for('login'))
    profile=Staff.query.filter_by(user_id=current_user.id).first()
    if profile and profile.Status != 'Approved':
        return render_template('staff_pending.html')
    leader_treks=Trek.query.filter_by(Leader_id=current_user.id).all()
    trek_data=[]
    for trek in leader_treks:
        count=Booking.query.filter_by(Trek_id=trek.Trek_id,Booking_status='Booked').count()
        trek_data.append({'trek':trek,'count':count})
    return render_template('staff_dashboard.html',trek_data=trek_data)

@app.route('/staff/trek/<int:trek_id>',methods=['GET','POST'])
@login_required
def staff_trek_details(trek_id):
    if current_user.role != 'staff':
        return redirect(url_for('login'))
    trek=Trek.query.get_or_404(trek_id)
    if trek.Leader_id != current_user.id:
        flash('This trek has not been assigned to you','danger')
        return redirect(url_for('staff_dashboard'))
    if request.method=='POST':
        new_slots=request.form.get('slots')
        new_status=request.form.get('status')
        if new_slots is not None:
            trek.remaining_slots=int(new_slots)
        if new_status:
            trek.status=new_status
        if new_status=='Completed':
            all_bookings=Booking.query.filter_by(Trek_id=trek_id).all()
            for b in all_bookings:
                if b.Booking_status=='Booked':
                    b.Booking_status='Completed'
        db.session.commit()
        flash('Treks have been updated','success')
        return redirect(url_for('staff_trek_details',trek_id=trek_id))
    participants=Booking.query.filter_by(Trek_id=trek_id).all()
    return render_template('staff_trek_details.html',trek=trek,participants=participants)

@app.route('/staff/profile',methods=['GET','POST'])
@login_required
def staff_profile():
    if current_user.role != 'staff':
        return redirect(url_for('login'))
    staff_record=Staff.query.filter_by(user_id=current_user.id).first()
    if request.method=='POST':
        if staff_record:
            staff_record.contact=request.form.get('contact')
        db.session.commit()
        flash('Profile updated','success')
        return redirect(url_for('staff_profile'))
    return render_template('staff_profile.html',staff_record=staff_record)

@app.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'admin':
        return redirect(url_for('login'))
    q=request.args.get('q','')
    if q:
        if q.isdigit():
            users=User.query.filter(User.role=='member',User.id==int(q)).all()
        else:
            users=User.query.filter(User.role=='member',func.lower(User.user_name).like(f'%{q.lower()}%')).all()
    else:
        users=User.query.filter_by(role='member').all()
    return render_template('admin_users.html',users=users,q=q)

@app.route('/admin/user/blacklist/<int:user_id>')
@login_required
def blacklist_user(user_id):
    if current_user.role != 'admin':
        return redirect(url_for('login'))
    user=User.query.get_or_404(user_id)
    user.account_status='Blacklisted'
    db.session.commit()
    flash('User has been blacklisted','warning')
    return redirect(url_for('admin_users'))

@app.route('/user/dashboard')
@login_required 
def user_dashboard():
    if current_user.role != 'member':
        flash('Access denied','danger')
        return redirect(url_for('login'))
    q=request.args.get('q','')
    difficulty=request.args.get('difficulty','')
    location=request.args.get('location','')
    query=Trek.query.filter_by(status='Open')
    if q:
        query=query.filter(func.lower(Trek.Trek_name).like(f'%{q.lower()}%'))
    if difficulty:
        query=query.filter_by(difficulty=difficulty)
    if location:
        query=query.filter(func.lower(Trek.location).like(f'%{location.lower()}%'))
    treks=query.all()
    return render_template('user_dashboard.html',treks=treks,q=q,difficulty=difficulty,location=location)

@app.route('/trek/<int:trek_id>')
@login_required
def trek_detail(trek_id):
    trek=Trek.query.get_or_404(trek_id)
    guide=User.query.get(trek.Leader_id) if trek.Leader_id else None 
    return render_template('trek_detail.html',trek=trek,guide=guide)

@app.route('/book/<int:trek_id>')
@login_required
def book_trek(trek_id):
    if current_user.role != 'member':
        return redirect(url_for('login'))
    trek=Trek.query.get_or_404(trek_id)
    if trek.status != 'Open':
        flash('This trek is not open for booking','danger')
        return redirect(url_for('user_dashboard'))
    if trek.remaining_slots<=0:
        flash('This trek is fully booked','danger')
        return redirect(url_for('user_dashboard'))
    already_booked=Booking.query.filter_by(User_id=current_user.id,Trek_id=trek_id,Booking_status='Booked').first()
    if already_booked:
        flash('You booked this trek before','warning')
        return redirect(url_for('user_dashboard'))
    new_booking=Booking(User_id=current_user.id,Trek_id=trek_id,Booking_status='Booked',Payment_status='Confirmed')
    trek.remaining_slots-=1
    db.session.add(new_booking)
    db.session.commit()
    flash('Trek booked successfully','success')
    return redirect(url_for('my_bookings'))

@app.route('/my_bookings')
@login_required
def my_bookings():
    if current_user.role != 'member':
        return redirect(url_for('login'))
    bookings=Booking.query.filter_by(User_id=current_user.id).all()
    return render_template('user_bookings.html',bookings=bookings)

@app.route('/cancel/<int:booking_id>')
@login_required
def cancel_booking(booking_id):
    booking=Booking.query.get_or_404(booking_id)
    if booking.User_id != current_user.id:
        flash('Not authorized','danger')
        return redirect(url_for('my_bookings'))
    if booking.Booking_status != 'Booked':
        flash('This booking cannot be cancelled','warning')
        return redirect(url_for('my_bookings'))
    booking.Booking_status='Cancelled'
    booking.Payment_status='Refunded'
    trek=Trek.query.get(booking.Trek_id)
    if trek:
        trek.remaining_slots+=1
    db.session.commit()
    flash('Booking cancelled','success')
    return redirect(url_for('my_bookings'))

@app.route('/profile',methods=['GET','POST'])
@login_required
def profile():
    if current_user.role != 'member':
        return redirect(url_for('login'))
    if request.method=='POST':
        current_user.user_name=request.form.get('user_name')
        db.session.commit()
        flash('Profile has been updated','success')
        return redirect(url_for('profile'))
    return render_template('profile.html')

@app.route('/admin/bookings')
@login_required
def admin_bookings():
    if current_user.role != 'admin':
        return redirect(url_for('login'))
    bookings=Booking.query.all()
    return render_template('admin_bookings.html',bookings=bookings)
    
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
