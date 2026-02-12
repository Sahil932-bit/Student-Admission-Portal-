from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import os

app = Flask(__name__)

# ✅ Secret key (set SECRET_KEY in Render Environment)
app.secret_key = os.environ.get("SECRET_KEY", "fallback_secret_key_change_me")


# ✅ MySQL database connection (local + Render-ready)
def get_db_connection():
    # 1) Read from environment variables (Render / cloud)
    host = os.environ.get("DB_HOST")
    user = os.environ.get("DB_USER")
    password = os.environ.get("DB_PASSWORD")
    database = os.environ.get("DB_NAME")
    port = int(os.environ.get("DB_PORT", 3306))

    # 2) If env vars not set, fallback to local defaults (XAMPP/WAMP)
    if not host:
        host = "localhost"
    if not user:
        user = "root"
    if password is None or password == "":
        password = "Sahil@2005"   # ✅ local MySQL password
    if not database:
        database = "mydatabase"

    return mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        database=database,
        port=port
    )


@app.route('/')
def index():
    return redirect(url_for('login'))


# -------------------- SIGNUP --------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not username or not password:
            flash("Username and Password are required.")
            return redirect(url_for('signup'))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for('signup'))

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            existing_user = cursor.fetchone()

            if existing_user:
                flash("Username already exists. Please choose another.")
                return redirect(url_for('signup'))

            cursor.close()
            cursor = connection.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, password)
            )
            connection.commit()

            flash("Signup successful! Please login.")
            return redirect(url_for('login'))

        except Exception as e:
            flash(f"Database error: {str(e)}")
            return redirect(url_for('signup'))

        finally:
            try:
                if cursor:
                    cursor.close()
                if connection:
                    connection.close()
            except:
                pass

    return render_template('signup.html')


# -------------------- LOGIN --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                (username, password)
            )
            user = cursor.fetchone()

            if user:
                session['logged_in'] = True
                session['username'] = username
                return redirect(url_for('welcome'))

            flash("Invalid credentials. Please try again.")
            return redirect(url_for('login'))

        except Exception as e:
            flash(f"Database error: {str(e)}")
            return redirect(url_for('login'))

        finally:
            try:
                if cursor:
                    cursor.close()
                if connection:
                    connection.close()
            except:
                pass

    return render_template('login.html')


# -------------------- LOGOUT --------------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# -------------------- WELCOME --------------------
@app.route('/welcome')
def welcome():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    return render_template('welcome.html')


# -------------------- STUDENTS LIST --------------------
@app.route('/students')
def students():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM student")
        students_list = cursor.fetchall()

        return render_template('students.html', students=students_list)

    except Exception as e:
        flash(f"Database error: {str(e)}")
        return redirect(url_for('welcome'))

    finally:
        try:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        except:
            pass


# -------------------- SUBMIT STUDENT FORM --------------------
@app.route('/submit', methods=['POST'])
def submit():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    name = request.form.get('name')
    marks = request.form.get('marks')
    email = request.form.get('email')
    phone = request.form.get('phone')
    address = request.form.get('address')
    dob = request.form.get('dob')
    gender = request.form.get('gender')
    course = request.form.get('course')

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO student (name, marks, email, phone, address, dob, gender, course)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (name, marks, email, phone, address, dob, gender, course))

        connection.commit()
        flash("Student submitted successfully!")
        return redirect(url_for('students'))

    except Exception as e:
        flash(f"Database error: {str(e)}")
        return redirect(url_for('students'))

    finally:
        try:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        except:
            pass


if __name__ == "__main__":
    # ✅ local run only (Render uses gunicorn)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
