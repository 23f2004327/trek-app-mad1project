from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime,timezone

db=SQLAlchemy()

class User(db.Model,UserMixin):
    role=db.Column(db.String(20),nullable=False)
    id=db.Column(db.Integer,primary_key=True)
    user_name=db.Column(db.String(80),nullable=False)
    email=db.Column(db.String(40),unique=True,nullable=False)
    password=db.Column(db.String(200),nullable=False)
    account_status=db.Column(db.String(12),nullable=False,default='Active')
    bookings=db.relationship('Booking',backref='booker')
    def get_id(self):
        return str(self.id)

class Trek(db.Model):
    Trek_id=db.Column(db.Integer,primary_key=True)
    Trek_name=db.Column(db.String(60),nullable=False)
    Leader_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    location=db.Column(db.String(60),nullable=False)
    duration=db.Column(db.Integer,nullable=True)
    Start_date=db.Column(db.Date,nullable=True)
    End_date=db.Column(db.Date,nullable=True)
    difficulty=db.Column(db.String(20),nullable=False)
    remaining_slots=db.Column(db.Integer,nullable=False)
    status=db.Column(db.String(20),default='Pending')
    bookings=db.relationship('Booking',backref='leader')

class Booking(db.Model):
    booking_id=db.Column(db.Integer,primary_key=True)
    User_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    Trek_id=db.Column(db.Integer,db.ForeignKey('trek.Trek_id'),nullable=False)
    booking_date=db.Column(db.DateTime,default=lambda:datetime.now(timezone.utc))
    Booking_status=db.Column(db.String(20),default='Booked')
    Payment_status=db.Column(db.String(20),default='Confirmed')

class Staff(db.Model):
    Staff_id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    name=db.Column(db.String(30),nullable=False)
    contact=db.Column(db.String(12),nullable=False)
    Status=db.Column(db.String(20),default='Pending')
    