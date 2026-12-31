import os, re
from flask import Flask, request, render_template
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, select, insert
from sqlalchemy.exc import IntegrityError
from rapidfuzz import fuzz

app = Flask(__name__)

# Cloud: set DATABASE_URL (PostgreSQL). Local: SQLite file.
url = os.getenv("DATABASE_URL", "sqlite:///data.db")
url = url.replace("postgres://", "postgresql://", 1)
engine = create_engine(url, pool_pre_ping=True)

meta = MetaData()
users = Table("users", meta,
    Column("id", Integer, primary_key=True),
    Column("name", String(100), nullable=False),
    Column("email", String(150), nullable=False, unique=True),
    Column("phone", String(10), nullable=False, unique=True))
meta.create_all(engine)

SIMILARITY = 85  # name match percentage


def clean(name, email, phone):
    name = " ".join(name.split()).title()
    email = email.strip().lower()
    phone = re.sub(r"\D", "", phone)
    if len(phone) == 12 and phone.startswith("91"):
        phone = phone[2:]
    return name, email, phone


def validate(name, email, phone):
    if not 2 <= len(name) <= 100:
        return "Name must be 2 to 100 characters."
    if len(email) > 150 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Email is not valid."
    if not re.fullmatch(r"\d{10}", phone):
        return "Phone must have 10 digits."


def add_record(name, email, phone, confirmed=False):
    name, email, phone = clean(name, email, phone)
    error = validate(name, email, phone)
    if error:
        return "invalid", error
    try:
        with engine.begin() as db:
            rows = db.execute(select(users)).all()
            for r in rows:
                if r.email == email:
                    return "redundant", "This email already exists."
                if r.phone == phone:
                    return "redundant", "This phone number already exists."
            if not confirmed:
                for r in rows:
                    if fuzz.token_sort_ratio(name.lower(), r.name.lower()) >= SIMILARITY:
                        return "possible", "Name looks like an existing entry."
            db.execute(insert(users).values(name=name, email=email, phone=phone))
    except IntegrityError:
        return "redundant", "This record already exists."
    if confirmed:
        return "unique", "Verified as a false positive and added."
    return "unique", "Unique record added."


def mask(email, phone):
    user, domain = email.split("@")
    return f"{user[:2]}***@{domain}", f"******{phone[-4:]}"


@app.route("/", methods=["GET", "POST"])
def home():
    status = message = None
    form = {"name": "", "email": "", "phone": ""}
    if request.method == "POST":
        form = {k: request.form.get(k, "") for k in form}
        status, message = add_record(**form, confirmed="confirm" in request.form)
    with engine.connect() as db:
        rows = [(r.name, *mask(r.email, r.phone))
                for r in db.execute(select(users).order_by(users.c.id.desc()))]
    return render_template("index.html", status=status, message=message,
                           form=form, rows=rows)


if __name__ == "__main__":
    app.run()
