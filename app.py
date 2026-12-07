from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
import os
from flask_sqlalchemy import SQLAlchemy
from config import Config
from datetime import datetime, date

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please log in to continue.", "danger")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

# ========================
# DATABASE MODELS
# ========================

class Guest(db.Model):
    __tablename__ = "guests"
    guest_id = db.Column(db.Integer, primary_key=True)
    guest_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15))
    email = db.Column(db.String(100))
    address = db.Column(db.Text)
    id_proof = db.Column(db.String(50))


class Room(db.Model):
    __tablename__ = "rooms"
    room_id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(10), nullable=False, unique=True)
    room_type = db.Column(db.String(30), nullable=False)
    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Available")


class Booking(db.Model):
    __tablename__ = "bookings"
    booking_id = db.Column(db.Integer, primary_key=True)
    guest_id = db.Column(db.Integer, db.ForeignKey("guests.guest_id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.room_id"), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.now)

    guest = db.relationship("Guest", backref="bookings")
    room = db.relationship("Room", backref="bookings")


class Billing(db.Model):
    __tablename__ = "billing"
    bill_id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.booking_id"), nullable=False)
    total_amount = db.Column(db.Float, nullable=True)
    payment_status = db.Column(db.String(30), default="Pending")

    booking = db.relationship("Booking", backref="bills")


class Housekeeping(db.Model):
    __tablename__ = "housekeeping"
    house_id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.room_id"), nullable=False)
    cleaning_date = db.Column(db.Date, nullable=True)
    cleaning_status = db.Column(db.String(30), default="Pending")

    room = db.relationship("Room", backref="tasks")


with app.app_context():
    db.create_all()


# ========================
# ROUTES
# ========================

# --- LOGIN ---
@app.route("/")
def login():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login_post():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    expected_username = os.getenv("ADMIN_USERNAME", "admin")
    expected_password = os.getenv("ADMIN_PASSWORD", "admin")

    if username == expected_username and password == expected_password:
        session["logged_in"] = True
        session["username"] = username
        return redirect(url_for("home"))
    else:
        flash("Invalid username or password!", "danger")
        return redirect(url_for("login"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# --- HOME ---
@app.route("/home")
@login_required
def home():
    total_guests = Guest.query.count()
    total_rooms = Room.query.count()
    available_rooms = Room.query.filter_by(status="Available").count()
    occupied_rooms = Room.query.filter_by(status="Occupied").count()
    total_bookings = Booking.query.count()
    pending_bills = Billing.query.filter_by(payment_status="Pending").count()

    return render_template("home.html",
                           total_guests=total_guests,
                           total_rooms=total_rooms,
                           available_rooms=available_rooms,
                           occupied_rooms=occupied_rooms,
                           total_bookings=total_bookings,
                           pending_bills=pending_bills)


# --- GUESTS ---
@app.route("/guests", methods=["GET", "POST"])
@login_required
def guests():
    if request.method == "POST":
        new_guest = Guest(
            guest_name=request.form["guest_name"],
            phone=request.form["phone"],
            email=request.form["email"],
            address=request.form["address"],
            id_proof=request.form["id_proof"]
        )
        db.session.add(new_guest)
        db.session.commit()
        flash("Guest registered successfully!", "success")
        return redirect(url_for("guests"))

    all_guests = Guest.query.all()
    return render_template("guest.html", guests=all_guests)


@app.route("/guests/delete/<int:guest_id>")
@login_required
def delete_guest(guest_id):
    guest = Guest.query.get_or_404(guest_id)
    db.session.delete(guest)
    db.session.commit()
    flash("Guest deleted!", "info")
    return redirect(url_for("guests"))


# --- ROOMS ---
@app.route("/rooms", methods=["GET", "POST"])
@login_required
def rooms():
    if request.method == "POST":
        new_room = Room(
            room_number=request.form["room_number"],
            room_type=request.form["room_type"],
            price=float(request.form["price"]),
            status=request.form.get("status", "Available")
        )
        try:
            db.session.add(new_room)
            db.session.commit()
            flash("Room added successfully!", "success")
        except Exception:
            db.session.rollback()
            flash("Room number already exists! Use a different number.", "danger")
        return redirect(url_for("rooms"))

    all_rooms = Room.query.order_by(Room.room_number).all()
    return render_template("rooms.html", rooms=all_rooms)


@app.route("/rooms/delete/<int:room_id>")
@login_required
def delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    flash("Room deleted!", "info")
    return redirect(url_for("rooms"))


# --- BOOKING ---
@app.route("/booking", methods=["GET", "POST"])
@login_required
def booking():
    if request.method == "POST":
        guest_id = int(request.form["guest_id"])
        room_id = int(request.form["room_id"])
        check_in = datetime.strptime(request.form["check_in_date"], "%Y-%m-%d").date()
        check_out = datetime.strptime(request.form["check_out_date"], "%Y-%m-%d").date()

        new_booking = Booking(
            guest_id=guest_id,
            room_id=room_id,
            check_in=check_in,
            check_out=check_out
        )
        db.session.add(new_booking)

        # Mark room as Occupied
        room = Room.query.get(room_id)
        room.status = "Occupied"

        db.session.commit()
        flash("Booking created successfully!", "success")
        return redirect(url_for("booking"))

    all_guests = Guest.query.all()
    available_rooms = Room.query.filter_by(status="Available").all()
    all_bookings = Booking.query.order_by(Booking.booking_id.desc()).all()

    return render_template("booking.html",
                           guests=all_guests,
                           rooms=available_rooms,
                           bookings=all_bookings)


# --- CHECK IN ---
@app.route("/checkin", methods=["GET", "POST"])
@login_required
def checkin():
    if request.method == "POST":
        booking_id = int(request.form["booking_id"])
        booking_obj = Booking.query.get(booking_id)
        if booking_obj:
            booking_obj.room.status = "Occupied"
            db.session.commit()
            flash("Guest checked in successfully!", "success")

        return redirect(url_for("checkin"))

    all_bookings = Booking.query.all()
    return render_template("checkin.html", bookings=all_bookings)


# --- CHECK OUT ---
@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    if request.method == "POST":
        booking_id = int(request.form["booking_id"])
        booking_obj = Booking.query.get(booking_id)
        if booking_obj:
            booking_obj.room.status = "Available"

            # Calculate bill
            days = (booking_obj.check_out - booking_obj.check_in).days
            if days <= 0:
                days = 1
            total = days * booking_obj.room.price

            bill = Billing(
                booking_id=booking_id,
                total_amount=total,
                payment_status="Pending"
            )
            db.session.add(bill)
            db.session.commit()
            flash(f"Guest checked out! Bill of ₹{total:.2f} generated.", "success")

        return redirect(url_for("checkout"))

    all_bookings = Booking.query.all()
    return render_template("checkout.html", bookings=all_bookings)


# --- BILLING ---
@app.route("/billing", methods=["GET", "POST"])
@login_required
def billing():
    if request.method == "POST":
        bill_id = int(request.form["bill_id"])
        bill = Billing.query.get(bill_id)
        if bill:
            bill.payment_status = "Paid"
            db.session.commit()
            flash("Payment recorded successfully!", "success")

        return redirect(url_for("billing"))

    all_bills = Billing.query.order_by(Billing.bill_id.desc()).all()
    return render_template("billing.html", bills=all_bills)


# --- HOUSEKEEPING ---
@app.route("/housekeeping", methods=["GET", "POST"])
@login_required
def housekeeping():
    if request.method == "POST":
        room_id = int(request.form["room_id"])
        cleaning_date_str = request.form.get("cleaning_date", "")
        cleaning_date = datetime.strptime(cleaning_date_str, "%Y-%m-%d").date() if cleaning_date_str else date.today()

        task = Housekeeping(
            room_id=room_id,
            cleaning_date=cleaning_date,
            cleaning_status="Pending"
        )
        db.session.add(task)
        db.session.commit()
        flash("Housekeeping task assigned!", "success")
        return redirect(url_for("housekeeping"))

    all_rooms = Room.query.all()
    all_tasks = Housekeeping.query.order_by(Housekeeping.house_id.desc()).all()
    return render_template("housekeeping.html", rooms=all_rooms, tasks=all_tasks)


@app.route("/housekeeping/complete/<int:house_id>")
@login_required
def complete_task(house_id):
    task = Housekeeping.query.get_or_404(house_id)
    task.cleaning_status = "Completed"
    db.session.commit()
    flash("Task marked as completed!", "success")
    return redirect(url_for("housekeeping"))


# --- REPORTS ---
@app.route("/reports")
@login_required
def reports():
    total_guests = Guest.query.count()
    total_rooms = Room.query.count()
    total_bookings = Booking.query.count()

    total_revenue = db.session.query(db.func.sum(Billing.total_amount)).filter_by(
        payment_status="Paid").scalar() or 0
    pending_amount = db.session.query(db.func.sum(Billing.total_amount)).filter_by(
        payment_status="Pending").scalar() or 0

    available_rooms = Room.query.filter_by(status="Available").count()
    occupied_rooms = Room.query.filter_by(status="Occupied").count()

    recent_bookings = Booking.query.order_by(Booking.booking_id.desc()).limit(10).all()

    return render_template("report.html",
                           total_guests=total_guests,
                           total_rooms=total_rooms,
                           total_bookings=total_bookings,
                           total_revenue=total_revenue,
                           pending_amount=pending_amount,
                           available_rooms=available_rooms,
                           occupied_rooms=occupied_rooms,
                           recent_bookings=recent_bookings)


# ========================
# RUN
# ========================
if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")