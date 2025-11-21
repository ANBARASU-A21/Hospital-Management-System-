from flask import Flask, render_template, request, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date

# App + DB config
app = Flask(__name__)
app.secret_key = 'hmsprojects'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:manoj%4021@localhost/hms'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------------------
# Models
# ---------------------------
class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    usertype = db.Column(db.String(50))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(1000))


class Patients(db.Model):
    pid = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(50))
    name = db.Column(db.String(50))
    gender = db.Column(db.String(50))
    slot = db.Column(db.String(50))
    disease = db.Column(db.String(50))
    time = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    dept = db.Column(db.String(50))
    number = db.Column(db.String(50))


class Doctors(db.Model):
    did = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(50))
    doctorname = db.Column(db.String(50))
    dept = db.Column(db.String(50))


class Trigr(db.Model):
    tid = db.Column(db.Integer, primary_key=True)
    pid = db.Column(db.Integer)
    email = db.Column(db.String(50))
    name = db.Column(db.String(50))
    action = db.Column(db.String(50))
    timestamp = db.Column(db.String(50))


class Rooms(db.Model):
    room_id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(20))
    room_type = db.Column(db.String(50))
    status = db.Column(db.String(20), default='Available')


class Treatments(db.Model):
    tid = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.pid'), nullable=False)
    treatment_name = db.Column(db.String(100))
    doctor_name = db.Column(db.String(100))
    treatment_date = db.Column(db.Date)
    treatment_cost = db.Column(db.Float)
    notes = db.Column(db.Text)


class Billing(db.Model):
    bill_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.pid'), nullable=False)
    room_charges = db.Column(db.Float, default=0.0)
    treatment_charges = db.Column(db.Float, default=0.0)
    medicine_charges = db.Column(db.Float, default=0.0)
    total_amount = db.Column(db.Float, default=0.0)
    billing_date = db.Column(db.Date, default=date.today)
    payment_status = db.Column(db.String(20), default="Pending")
    payment_date = db.Column(db.DateTime, nullable=True)
    paid_by = db.Column(db.Integer, nullable=True)


# ---------------------------
# Home
# ---------------------------
@app.route('/')
def index():
    return render_template('index.html')


# ---------------------------
# Doctors
# ---------------------------
@app.route('/doctors', methods=['POST', 'GET'])
@login_required
def doctors():
    if request.method == "POST":
        email = request.form.get('email')
        doctorname = request.form.get('doctorname')
        dept = request.form.get('dept')
        if not doctorname or not dept:
            flash("Please fill doctor name and department", "warning")
        else:
            query = Doctors(email=email, doctorname=doctorname, dept=dept)
            db.session.add(query)
            db.session.commit()
            flash("Doctor saved", "success")
    docs = Doctors.query.all()
    return render_template('doctor.html', doctors=docs)


# ---------------------------
# Patients
# ---------------------------
@app.route('/patients', methods=['POST', 'GET'])
@login_required
def patient():
    doct = Doctors.query.all()
    if request.method == "POST":
        email = request.form.get('email')
        name = request.form.get('name')
        gender = request.form.get('gender')
        slot = request.form.get('slot')
        disease = request.form.get('disease')
        time = request.form.get('time')
        datev = request.form.get('date')
        dept = request.form.get('dept')
        number = request.form.get('number')

        if not number or len(number) != 10:
            flash("Please give 10 digit number", "warning")
            return render_template('patient.html', doct=doct)

        query = Patients(email=email, name=name, gender=gender, slot=slot,
                         disease=disease, time=time, date=datev, dept=dept, number=number)
        db.session.add(query)
        db.session.commit()
        flash("Booking Confirmed", "info")
    return render_template('patient.html', doct=doct)


@app.route('/bookings')
@login_required
def bookings():
    em = current_user.email
    if current_user.usertype == "Doctor":
        query = Patients.query.all()
    else:
        query = Patients.query.filter_by(email=em).all()
    return render_template('booking.html', query=query)


# ---------------------------
# Edit/Delete patients
# ---------------------------
@app.route("/edit/<int:pid>", methods=['POST', 'GET'])
@login_required
def edit(pid):
    post = Patients.query.filter_by(pid=pid).first()
    if not post:
        flash("Record not found", "warning")
        return redirect('/bookings')

    if request.method == "POST":
        post.email = request.form.get('email')
        post.name = request.form.get('name')
        post.gender = request.form.get('gender')
        post.slot = request.form.get('slot')
        post.disease = request.form.get('disease')
        post.time = request.form.get('time')
        post.date = request.form.get('date')
        post.dept = request.form.get('dept')
        post.number = request.form.get('number')
        db.session.commit()
        flash("Slot is Updated", "success")
        return redirect('/bookings')

    return render_template('edit.html', posts=post)


@app.route("/delete/<int:pid>", methods=['POST', 'GET'])
@login_required
def delete(pid):
    query = Patients.query.filter_by(pid=pid).first()
    if not query:
        flash("Record not found", "warning")
    else:
        db.session.delete(query)
        db.session.commit()
        flash("Slot Deleted Successfully", "danger")
    return redirect('/bookings')


# ---------------------------
# Signup/Login/Logout
# ---------------------------
@app.route('/signup', methods=['POST', 'GET'])
def signup():
    if request.method == "POST":
        username = request.form.get('username')
        usertype = request.form.get('usertype')
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user:
            flash("Email Already Exist", "warning")
            return render_template('signup.html')
        encpassword = generate_password_hash(password)
        myquery = User(username=username, usertype=usertype, email=email, password=encpassword)
        db.session.add(myquery)
        db.session.commit()
        flash("Signup Success Please Login", "success")
        return redirect(url_for('login'))
    return render_template('signup.html')


@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login Success", "primary")
            return redirect(url_for('index'))
        else:
            flash("Invalid credentials", "danger")
            return render_template('login.html')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logout Successful", "warning")
    return redirect(url_for('login'))


# ---------------------------
# Room Management
# ---------------------------
@app.route('/rooms', methods=['GET', 'POST'])
@login_required
def rooms_route():
    if request.method == "POST":
        room_number = request.form.get('room_number')
        room_type = request.form.get('room_type')
        status = request.form.get('status') or 'Available'
        if not room_number or not room_type:
            flash("Please fill room number and type", "warning")
        else:
            new_room = Rooms(room_number=room_number, room_type=room_type, status=status)
            db.session.add(new_room)
            db.session.commit()
            flash("Room added successfully", "success")
    rooms = Rooms.query.all()
    return render_template('rooms.html', rooms=rooms)


@app.route('/rooms/delete/<int:room_id>')
@login_required
def rooms_delete(room_id):
    r = Rooms.query.filter_by(room_id=room_id).first()
    if not r:
        flash("Room not found", "warning")
    else:
        db.session.delete(r)
        db.session.commit()
        flash("Room deleted", "danger")
    return redirect('/rooms')


# ---------------------------
# Treatments
# ---------------------------
@app.route('/treatments', methods=['GET', 'POST'])
@login_required
def treatments_route():
    if request.method == "POST":
        try:
            patient_id = int(request.form.get('patient_id'))
        except (TypeError, ValueError):
            flash("Invalid patient id", "warning")
            return redirect('/treatments')

        patient = Patients.query.filter_by(pid=patient_id).first()
        if not patient:
            flash("Patient not found", "warning")
            return redirect('/treatments')

        treatment_name = request.form.get('treatment_name')
        doctor_name = request.form.get('doctor_name')
        treatment_date = request.form.get('treatment_date')
        treatment_cost = request.form.get('treatment_cost') or 0
        notes = request.form.get('notes')

        try:
            cost = float(treatment_cost)
        except:
            cost = 0.0

        try:
            date_obj = datetime.strptime(treatment_date, '%Y-%m-%d').date()
        except:
            date_obj = date.today()

        new_t = Treatments(
            patient_id=patient_id,
            treatment_name=treatment_name,
            doctor_name=doctor_name,
            treatment_date=date_obj,
            treatment_cost=cost,
            notes=notes
        )
        db.session.add(new_t)
        db.session.commit()
        flash("Treatment added", "success")

    treatments = Treatments.query.all()
    return render_template('treatments.html', treatments=treatments)


# ---------------------------
# Billing
# ---------------------------
@app.route('/billing', methods=['GET', 'POST'])
@login_required
def billing_route():
    if request.method == "POST":
        # create bill
        try:
            patient_id = int(request.form.get('patient_id'))
            room_charges = float(request.form.get('room_charges') or 0)
            treatment_charges = float(request.form.get('treatment_charges') or 0)
            medicine_charges = float(request.form.get('medicine_charges') or 0)
        except (TypeError, ValueError):
            flash("Invalid input", "danger")
            return redirect('/billing')

        patient = Patients.query.filter_by(pid=patient_id).first()
        if not patient:
            flash("Invalid Patient ID — No such patient", "danger")
            return redirect('/billing')

        total = room_charges + treatment_charges + medicine_charges
        bill = Billing(
            patient_id=patient_id,
            room_charges=room_charges,
            treatment_charges=treatment_charges,
            medicine_charges=medicine_charges,
            total_amount=total,
            billing_date=date.today(),
            payment_status="Pending"
        )
        db.session.add(bill)
        db.session.commit()
        flash("Bill generated", "success")
        return redirect('/billing')

    # show bills
    if current_user.usertype == "Doctor":
        bills = Billing.query.order_by(Billing.billing_date.desc()).all()
    else:
        patient = Patients.query.filter_by(email=current_user.email).first()
        if patient:
            bills = Billing.query.filter_by(patient_id=patient.pid).order_by(Billing.billing_date.desc()).all()
        else:
            bills = []

    return render_template('billing.html', bills=bills)


@app.route('/billing/delete/<int:bill_id>')
@login_required
def billing_delete(bill_id):
    b = Billing.query.filter_by(bill_id=bill_id).first()
    if not b:
        flash("Bill not found", "warning")
    else:
        db.session.delete(b)
        db.session.commit()
        flash("Bill deleted", "danger")
    return redirect('/billing')


# ---------------------------
# Billing Payment (GET+POST combined)
# ---------------------------
@app.route('/billing/pay/<int:bill_id>', methods=['GET', 'POST'])
@login_required
def billing_pay(bill_id):
    bill = Billing.query.get(bill_id)
    if not bill:
        flash("Bill not found", "danger")
        return redirect('/billing')

    # Authorization: patient owner or doctor
    if current_user.usertype != "Doctor":
        patient = Patients.query.filter_by(pid=bill.patient_id).first()
        if not patient or patient.email != current_user.email:
            flash("You cannot pay this bill", "danger")
            return redirect('/billing')

    if request.method == "POST":
        if bill.payment_status == "Paid":
            flash("Bill already paid", "info")
            return redirect('/billing')

        # Mark paid
        bill.payment_status = "Paid"
        bill.payment_date = datetime.now()
        bill.paid_by = current_user.id
        db.session.commit()
        flash("Payment successful!", "success")
        return redirect('/billing')

    return render_template('pay_bill.html', bill=bill)


# ---------------------------
# Test + Init
# ---------------------------
@app.route('/test')
def test():
    try:
        Test.query.all()
        return 'My database is Connected'
    except Exception:
        return 'My db is not Connected'


@app.route('/details')
@login_required
def details():
    posts = Trigr.query.all()
    return render_template('trigers.html', posts=posts)


@app.route('/initdb')
def initdb():
    # creates tables according to models (safe to run multiple times)
    db.create_all()
    flash("Database initialized/updated", "info")
    return "Initialized the database."


if __name__ == '__main__':
    app.run(debug=True)
