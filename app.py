from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
from flask_sqlalchemy import SQLAlchemy
from pyngrok import ngrok, conf

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Ngrok auth token
NGROK_AUTH_TOKEN = "32n2O0kLGGz0UcLQXmvKU5ZG0vh_3ApT3LyE9dxN782Cg94aW"

# Load CSV file
df = pd.read_csv("companies.csv")

# ---------------------------
# Database setup
# ---------------------------
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# ---------------------------
# Routes
# ---------------------------
@app.route("/")
def home():
    return render_template("index.html")

# Register route
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        username = request.form["username"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        # Check if passwords match
        if password != confirm_password:
            return "Passwords do not match! <a href='/register'>Try again</a>"

        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "Username already taken! <a href='/register'>Try again</a>"

        # Create and save the new user
        new_user = User(fullname=fullname, username=username, password=password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")

# Login route
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session["user_id"] = user.id
            return redirect(url_for("search"))
        else:
            return "Invalid username or password! <a href='/login'>Try again</a>"

    return render_template("login.html")

# Logout route
@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("home"))

# Search route
@app.route("/search", methods=["GET", "POST"])
def search():
    if "user_id" not in session:
        return redirect(url_for("login"))

    results = None
    if request.method == "POST":
        search_type = request.form["search_type"]  # company, sector, area
        query = request.form["query"]

        # Map form input to CSV columns
        column_map = {
            "company": "Company Name",
            "sector": "Sector",
            "area": "District/Area"
        }

        column = column_map.get(search_type.lower())

        if column:
            results = df[df[column].str.contains(query, case=False, na=False)]

    return render_template("search.html", results=results)

# ---------------------------
# Run with ngrok
# ---------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # create tables if not exist

    conf.get_default().auth_token = NGROK_AUTH_TOKEN
    public_url = ngrok.connect(5000)
    print(" * ngrok tunnel available at:", public_url)

    app.run(port=5000)
