from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from datetime import datetime

from models import (
    db,
    Admin,
    Customer,
    Payment
)

app = Flask(__name__)

app.secret_key = "finance_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///finance.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        admin = Admin.query.filter_by(
            username=username
        ).first()

        if admin and check_password_hash(
            admin.password,
            password
        ):
            login_user(admin)

            return redirect(
                url_for("dashboard")
            )

        flash("Invalid Username or Password")

    return render_template(
        "login.html"
    )


@app.route("/dashboard")
@login_required
def dashboard():

    customers = Customer.query.all()

    return render_template(
        "dashboard.html",
        customers=customers
    )


@app.route(
    "/add_customer",
    methods=["POST"]
)
@login_required
def add_customer():

    customer = Customer(
        customer_id=request.form["customer_id"],
        name=request.form["name"],
        mobile=request.form["mobile"],
        loan_amount=float(
            request.form["loan_amount"]
        ),
        daily_due=float(
            request.form["daily_due"]
        ),
        start_date=request.form["start_date"]
    )

    db.session.add(customer)
    db.session.commit()

    flash("Customer Added Successfully")

    return redirect(
        url_for("dashboard")
    )


@app.route(
    "/add_payment",
    methods=["POST"]
)
@login_required
def add_payment():

    payment = Payment(
        customer_id=request.form["customer_id"],
        payment_date=request.form["payment_date"],
        amount=float(
            request.form["amount"]
        )
    )

    db.session.add(payment)
    db.session.commit()

    flash("Payment Added Successfully")

    return redirect(
        url_for("dashboard")
    )


# ==========================
# COLLECTION SHEET PAGE
# ==========================

@app.route("/collection_sheet")
@login_required
def collection_sheet():

    selected_month = request.args.get(
        "month",
        datetime.now().strftime("%Y-%m")
    )

    customers = Customer.query.all()

    payments = Payment.query.all()

    return render_template(
        "collection_sheet.html",
        customers=customers,
        payments=payments,
        selected_month=selected_month
    )


@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(
        url_for("login")
    )


with app.app_context():

    db.create_all()

    admin = Admin.query.filter_by(
        username="admin"
    ).first()

    if not admin:

        admin = Admin(
            username="admin",
            password=generate_password_hash(
                "admin123"
            )
        )

        db.session.add(admin)
        db.session.commit()

        print(
            "Default Admin Created"
        )


if __name__ == "__main__":
    app.run(debug=True)