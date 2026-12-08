import os
import sqlite3
from functools import wraps
from datetime import datetime
from flask import (
    Flask, request, jsonify, session,
    redirect, url_for, render_template_string
)

app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET", "change-this-demo-secret")
DB = "canteen_owner.db"

OWNER_USERNAME = os.environ.get("OWNER_USERNAME", "owner")
OWNER_PASSWORD = os.environ.get("OWNER_PASSWORD", "owner123")


def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = connect()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS menu (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        available INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        items TEXT NOT NULL,
        total REAL NOT NULL,
        status TEXT DEFAULT 'Pending',
        payment_status TEXT DEFAULT 'Demo unpaid',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    );
    """)

    db.execute("INSERT OR IGNORE INTO settings VALUES ('crowd', '12')")
    db.execute("INSERT OR IGNORE INTO settings VALUES ('service_time', '2')")

    if db.execute("SELECT COUNT(*) FROM menu").fetchone()[0] == 0:
        foods = [
            ("Veg Sandwich", 40),
            ("Samosa", 15),
            ("Poha", 25),
            ("Tea", 10),
            ("Coffee", 20),
            ("Veg Burger", 60),
        ]
        db.executemany("INSERT INTO menu (name, price) VALUES (?, ?)", foods)

    db.commit()
    db.close()


def owner_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("owner"):
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


LOGIN_PAGE = """
<!doctype html>
<title>Owner Login | Smart Canteen 360</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#edf4ee;display:grid;place-items:center;
min-height:90vh;margin:0}
.card{background:white;padding:28px;border-radius:18px;width:min(330px,85%)}
input,button{box-sizing:border-box;width:100%;padding:13px;margin:8px 0;
border-radius:8px;border:1px solid #ccc}
button{background:#17633e;color:white;border:0;font-weight:bold;cursor:pointer}
h2{color:#17633e}
</style>
<div class="card">
<h2>Smart Canteen 360</h2>
<h3>Owner Login</h3>
<form method="post">
<input name="username" placeholder="Owner username" required>
<input name="password" type="password" placeholder="Password" required>
<button>Login</button>
</form>
<p style="color:red">{{ error }}</p>
</div>
"""

DASHBOARD = """
<!doctype html>
<title>Owner Dashboard | Smart Canteen 360</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#f1f5f1;margin:0;color:#183b2b}
header{background:#17633e;color:white;padding:20px}
main{padding:16px;max-width:1000px;margin:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}
.card{background:white;border-radius:12px;padding:16px;margin:10px 0}
.stat{font-size:25px;font-weight:bold;color:#17633e}
button{background:#17633e;color:white;border:0;padding:10px 13px;
border-radius:7px;margin:4px;cursor:pointer}
input,select{padding:10px;margin:5px;border:1px solid #ccc;border-radius:6px}
table{width:100%;border-collapse:collapse;background:white}
td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left}
a{color:white}
.small{font-size:13px;color:#666}
</style>
<header>
<h2>SMART CANTEEN 360 — OWNER</h2>
<span>Nutan College Canteen</span>
<a style="float:right" href="/logout">Logout</a>
</header>
<main>
<h2>Owner Dashboard</h2>
<div class="grid">
<div class="card">Total Orders<div class="stat">{{ total_orders }}</div></div>
<div class="card">Today's Orders<div class="stat">{{ today_orders }}</div></div>
<div class="card">Today's Sales<div class="stat">₹{{ sales }}</div></div>
<div class="card">People Waiting<div class="stat">{{ crowd }}</div></div>
</div>

<div class="card">
<h3>Live Canteen Controls</h3>
<form method="post" action="/owner/crowd">
<label>People waiting</label><br>
<input type="number" min="0" name="crowd" value="{{ crowd }}" required><br>
<label>Average service time (minutes/person)</label><br>
<input type="number" min="1" name="service_time" value="{{ service_time }}" required><br>
<button>Update Crowd</button>
</form>
<p>Estimated waiting time: <b>{{ wait }} minutes</b></p>
</div>

<div class="card">
<h3>Recent Orders</h3>
<table>
<tr><th>Order</th><th>Student</th><th>Items</th><th>Total</th><th>Status</th><th>Action</th></tr>
{% for o in orders %}
<tr>
<td>#{{ o.id }}</td>
<td>{{ o.student_id }}</td>
<td>{{ o.items }}</td>
<td>₹{{ "%.2f"|format(o.total) }}</td>
<td>{{ o.status }}</td>
<td>
<form method="post" action="/owner/order/{{ o.id }}">
<select name="status">
{% for s in ["Pending","Accepted","Preparing","Ready","Completed","Cancelled"] %}
<option value="{{ s }}" {% if s == o.status %}selected{% endif %}>{{ s }}</option>
{% endfor %}
</select>
<button>Save</button>
</form>
</td>
</tr>
{% endfor %}
</table>
</div>

<div class="card">
<h3>Food Menu Management</h3>
<form method="post" action="/owner/menu/add">
<input name="name" placeholder="Food name" required>
<input name="price" type="number" min="1" step="0.01" placeholder="Price ₹" required>
<button>Add Food</button>
</form>
<table>
<tr><th>Food</th><th>Price</th><th>Availability</th><th>Action</th></tr>
{% for f in menu %}
<tr>
<td>{{ f.name }}</td>
<td>₹{{ "%.2f"|format(f.price) }}</td>
<td>{{ "Available" if f.available else "Unavailable" }}</td>
<td>
<form method="post" action="/owner/menu/{{ f.id }}">
<button name="action" value="toggle">
{{ "Disable" if f.available else "Enable" }}
</button>
<button name="action" value="delete"
onclick="return confirm('Delete this food item?')">Delete</button>
</form>
</td>
</tr>
{% endfor %}
</table>
</div>
<p class="small">Demo dashboard. Payment figures should only be treated as real sales
after verified payment integration.</p>
</main>
"""


# --- OWNER WEB ROUTES ---

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == OWNER_USERNAME and password == OWNER_PASSWORD:
            session.clear()
            session["owner"] = True
            return redirect(url_for("dashboard"))
        return render_template_string(LOGIN_PAGE, error="Invalid login")
    return render_template_string(LOGIN_PAGE, error="")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/owner")
@owner_required
def dashboard():
    db = connect()
    total_orders = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    today = datetime.now().strftime("%Y-%m-%d")
    today_orders = db.execute(
        "SELECT COUNT(*) FROM orders WHERE substr(created_at,1,10)=?", (today,)
    ).fetchone()[0]
    sales = db.execute(
        """SELECT COALESCE(SUM(total),0) FROM orders
        WHERE substr(created_at,1,10)=? AND status!='Cancelled'""", (today,)
    ).fetchone()[0]
    orders = db.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 50").fetchall()
    menu = db.execute("SELECT * FROM menu ORDER BY name").fetchall()
    settings = dict(db.execute("SELECT key,value FROM settings").fetchall())
    db.close()

    crowd = int(settings["crowd"])
    service_time = int(settings["service_time"])

    return render_template_string(
        DASHBOARD,
        total_orders=total_orders,
        today_orders=today_orders,
        sales=sales,
        orders=orders,
        menu=menu,
        crowd=crowd,
        service_time=service_time,
        wait=crowd * service_time
    )


@app.route("/owner/crowd", methods=["POST"])
@owner_required
def update_crowd():
    crowd = max(0, min(int(request.form["crowd"]), 10000))
    service_time = max(1, min(int(request.form["service_time"]), 120))
    db = connect()
    db.execute("UPDATE settings SET value=? WHERE key='crowd'", (str(crowd),))
    db.execute("UPDATE settings SET value=? WHERE key='service_time'", (str(service_time),))
    db.commit()
    db.close()
    return redirect(url_for("dashboard"))


@app.route("/owner/order/<int:order_id>", methods=["POST"])
@owner_required
def update_order(order_id):
    status = request.form.get("status", "Pending")
    db = connect()
    db.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    db.commit()
    db.close()
    return redirect(url_for("dashboard"))


@app.route("/owner/menu/add", methods=["POST"])
@owner_required
def add_menu():
    name = request.form["name"].strip()
    price = float(request.form["price"])
    if name and price > 0:
        db = connect()
        db.execute("INSERT INTO menu (name, price, available) VALUES (?, ?, 1)", (name, price))
        db.commit()
        db.close()
    return redirect(url_for("dashboard"))


@app.route("/owner/menu/<int:item_id>", methods=["POST"])
@owner_required
def manage_menu(item_id):
    action = request.form.get("action")
    db = connect()
    if action == "toggle":
        db.execute("UPDATE menu SET available = 1 - available WHERE id=?", (item_id,))
    elif action == "delete":
        db.execute("DELETE FROM menu WHERE id=?", (item_id,))
    db.commit()
    db.close()
    return redirect(url_for("dashboard"))


# --- STUDENT KIVY APP API ENDPOINTS ---

@app.route("/api/status", methods=["GET"])
def api_status():
    db = connect()
    settings = dict(db.execute("SELECT key, value FROM settings").fetchall())
    rows = db.execute("SELECT name, price FROM menu WHERE available=1 ORDER BY name").fetchall()
