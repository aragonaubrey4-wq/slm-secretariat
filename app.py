from flask import Flask, render_template, request, redirect, session, url_for
from datetime import datetime
from neo4j import GraphDatabase

app = Flask(__name__)
app.secret_key = "secret123"

# =========================
# NEO4J CONNECTION
# =========================
uri = "neo4j+s://7a5b4706.databases.neo4j.io"
username = "7a5b4706"
password = "13ZiQWZZO7-NYGxQ5AHLXN-h-1bKij-md459QDzV6os"

driver = GraphDatabase.driver(
    uri,
    auth=(username, password)
)

# TEST CONNECTION
try:
    driver.verify_connectivity()
    print("✅ CONNECTED TO NEO4J")
except Exception as e:
    print("❌ CONNECTION ERROR:", e)


# =========================
# HOME
# =========================
@app.route('/')
def home():
    return render_template('index.html')


# =========================
# PAGES
# =========================
@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/mission')
def mission():
    return render_template('mission.html')

@app.route('/leadership')
def leadership():
    return render_template('leadership.html')

@app.route('/updates')
def updates():
    return render_template('updates.html')

@app.route('/resources')
def resources():
    return render_template('resources.html')

@app.route('/about')
def about():
    return render_template('About Us.html')

@app.route('/services')
def services():
    return render_template('Services.html')

@app.route('/handbook')
def handbook():
    return render_template('handbook.html')

@app.route('/spread-the-word')
def spread_the_word():
    return render_template('spread_the_word.html')


# =========================
# SUBMIT CONTACT FORM
# =========================
@app.route('/submit_contact', methods=['POST'])
def submit_contact():

    print("🔥 FORM SUBMITTED")

    try:
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        print(name, email, message)

        with driver.session(database="7a5b4706") as session_db:

            session_db.run("""
                CREATE (m:Message {
                    name: $name,
                    email: $email,
                    message: $message,
                    date: $date
                })
            """,
            name=name,
            email=email,
            message=message,
            date=str(datetime.now()))

        print("✅ SAVED")

        return redirect('/')

    except Exception as e:
        print("❌ ERROR:", e)
        return str(e)


# =========================
# ADMIN
# =========================
@app.route('/admin')
def admin():
    return redirect('/admin/login')


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username_input = request.form.get('username')
        password_input = request.form.get('password')

        if username_input == "admin" and password_input == "1234":
            session['admin'] = True
            return redirect('/admin/messages')
        else:
            return "Invalid Credentials"

    return render_template('login.html')


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect('/admin/login')


# =========================
# VIEW MESSAGES
# =========================
@app.route('/admin/messages')
def view_messages():

    try:
        with driver.session(database="7a5b4706") as db:

            result = db.run("""
                MATCH (m:Message)
                RETURN id(m) AS id,
                       m.name AS name,
                       m.email AS email,
                       m.message AS message,
                       m.date AS date
                ORDER BY m.date DESC
            """)

            messages = [record.data() for record in result]

            print(messages)

        return render_template('messages.html', messages=messages)

    except Exception as e:
        print("DATABASE ERROR:", e)
        return f"Database error: {e}"


# =========================
# DELETE MESSAGE
# =========================
@app.route('/delete_message/<int:id>')
def delete_message(id):

    try:
        with driver.session(database="7a5b4706") as db:
            db.run("""
                MATCH (m:Message)
                WHERE id(m) = $id
                DELETE m
            """, id=id)

        return redirect('/admin/messages')

    except Exception as e:
        return f"Delete error: {e}"


# =========================
# RUN
# =========================
if __name__ == '__main__':
    app.run(debug=True)

    