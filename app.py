from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os

# ✅ Flask Init
app = Flask(__name__)
app.config.from_pyfile("instance/secret_key.cfg")
app.secret_key = app.config.get("SECRET_KEY")

# ✅ Login Required Decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ✅ Scan logger
def log_scan(user, scan_type, input_text, result, confidence):
    try:
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO scan_logs (user, scan_type, input, result, confidence)
            VALUES (?, ?, ?, ?, ?)
        """, (user, scan_type, input_text[:200], result, confidence))
        conn.commit()
        conn.close()
    except Exception as e:
        print("Log Error:", e)


# ✅ Home Page (no restriction)
@app.route('/')
def home():
    return render_template('index.html')


# ------------------ CYBER TOOLS ------------------

@app.route('/phishing', methods=['GET', 'POST'])
@login_required
def phishing():
    from models.phishing_detector import predict_phishing
    result = None
    if request.method == 'POST':
        url = request.form.get('url', '').strip()
        if url:
            try:
                result = predict_phishing(url)
                log_scan(session['user'], "Phishing Scan", url, result['label'], result['probability'] * 100)
            except Exception as e:
                result = {'error': str(e)}
    return render_template('phishing_detector.html', result=result)


@app.route('/spam_sms', methods=['GET', 'POST'])
@login_required
def spam_sms():
    from models.spam_sms_detector import predict_spam_sms
    result = None
    if request.method == 'POST':
        message = request.form['message']
        result = predict_spam_sms(message)
        log_scan(session['user'], "SMS Scan", message, result['label'], result['confidence'])
    return render_template('spam_sms.html', result=result)


@app.route('/spam_email', methods=['GET', 'POST'])
@login_required
def spam_email():
    from models.email_spam_detector import predict_email_spam
    result = None
    if request.method == 'POST':
        message = request.form.get('message', '').strip()
        result = predict_email_spam(message)
        log_scan(session['user'], "Email Scan", message, result['label'], result['confidence'])
    return render_template('email_spam.html', result=result)


@app.route('/fake_news', methods=['GET','POST'])
@login_required
def fake_news():
    from models.fake_news_detector import predict_fake_news
    result = None
    if request.method == 'POST':
        text = request.form.get('text','').strip()
        result = predict_fake_news(text)
        log_scan(session['user'], "Fake News Scan", text, result['label'], result['confidence'])
    return render_template('fake_news.html', result=result)


@app.route('/password_checker', methods=['GET', 'POST'])
@login_required
def password_checker():
    result = None
    if request.method == 'POST':
        password = request.form['password']
        result = check_password_strength(password)
        log_scan(session['user'], "Password Strength", password, result['label'], result['confidence'])
    return render_template('password_checker.html', result=result)


def check_password_strength(password: str):
    import re
    score = 0
    length = len(password or "")

    if length >= 12: score += 40
    elif length >= 10: score += 30
    elif length >= 8: score += 20
    elif length >= 5: score += 10

    if re.search(r"[A-Z]", password): score += 10
    if re.search(r"[a-z]", password): score += 10
    if re.search(r"\d", password): score += 10
    if re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=/\\\[\]`~]", password): score += 20

    score = max(0, min(100, score))
    label = "✅ Strong" if score >= 75 else "🟡 Moderate" if score >= 50 else "⚠️ Weak" if score >= 30 else "❌ Very Weak"
    return {"label": label, "confidence": score}


@app.route('/fake_profile', methods=['GET', 'POST'])
@login_required
def fake_profile():
    from models.fake_profile_detector import predict_fake_profile
    result = None
    if request.method == 'POST':
        inputs = {field: request.form.get(field, 0) for field in ['pos','flw','flg','bl','pic','lin','cl','cz','ni','erl','erc','lt','hc','pr','fo','cs','pi']}
        result = predict_fake_profile(inputs)
        log_scan(session['user'], "Fake Profile Scan", str(inputs), result['label'], result['confidence'])
    return render_template('fake_profile.html', result=result)


@app.route('/fake_profile_basic', methods=['GET', 'POST'])
@login_required
def fake_profile_basic():
    result = None
    if request.method == 'POST':
        username = request.form.get("username")
        bio = request.form.get("bio")
        followers = int(request.form.get("followers"))
        following = int(request.form.get("following"))
        posts = int(request.form.get("posts"))
        pic = int(request.form.get("pic"))

        score = 0
        if pic == 0: score += 30
        if len(bio.strip()) < 10: score += 25
        if followers < 100 and following > 1000: score += 30
        if posts < 5: score += 20
        if followers < 50 and following > 500: score += 25

        confidence = min(100, max(50, score))
        label = "⚠️ Likely Fake Profile" if score >= 50 else "✅ Likely Real Profile"
        result = {"label": label, "confidence": confidence}

        log_scan(session['user'], "Basic Fake Profile", username, label, confidence)

    return render_template("fake_profile_basic.html", result=result)


# ------------------ AUTH ------------------

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conn = sqlite3.connect("database/users.db")
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)", (name,email,password))
            conn.commit()
            flash("Signup successful! Please login", "success")
            return redirect(url_for("login"))
        except:
            flash("Email already exists!", "danger")
        conn.close()
    return render_template("signup.html")


@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect("database/users.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session['user'] = user[1]
            return redirect(url_for("home"))
        else:
            flash("Invalid email or password!", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop('user', None)
    return redirect(url_for("home"))

@app.route("/profile")
def profile():
    if 'user' not in session:
        return redirect(url_for("login"))

    username = session['user']

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    # Total scans
    cur.execute("SELECT COUNT(*) FROM scan_logs WHERE user=?", (username,))
    total_scans = cur.fetchone()[0] or 0

    # Threats
    cur.execute("""
        SELECT COUNT(*) FROM scan_logs 
        WHERE user=? AND (result LIKE '%phish%' OR result LIKE '%fake%' OR result LIKE '%spam%')
    """, (username,))
    threats = cur.fetchone()[0] or 0

    safe = total_scans - threats

    # Logs
    cur.execute("""
        SELECT timestamp, scan_type, result, confidence
        FROM scan_logs 
        WHERE user=? 
        ORDER BY id DESC LIMIT 10
    """, (username,))
    
    rows = cur.fetchall()

    logs = [
        {
            'timestamp': r[0], 
            'type': r[1],
            'result': r[2], 
            'confidence': round(float(r[3]), 2) if r[3] else 0
        }
        for r in rows
    ]

    conn.close()

    return render_template(
        "profile.html",
        user=username,
        total_scans=total_scans,
        threats=threats,
        safe=safe,
        logs=logs
    )

@app.route("/study")
@login_required
def study():
    return render_template("study.html")


if __name__ == '__main__':
    app.run(debug=True)
