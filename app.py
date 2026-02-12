from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# MySQL database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sahil@2005",
        database="mydatabase"
    )

@app.route('/')
def index():
    return redirect(url_for('login'))


# -------------------- SIGNUP --------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # validations
        if not username or not password:
            flash("Username and Password are required.")
            return redirect(url_for('signup'))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for('signup'))

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # check existing username
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            connection.close()
            flash("Username already exists. Please choose another.")
            return redirect(url_for('signup'))

        # insert new user
        cursor.close()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )
        connection.commit()
        cursor.close()
        connection.close()

        flash("Signup successful! Please login.")
        return redirect(url_for('login'))

    return render_template('signup.html')


# -------------------- LOGIN --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            'SELECT * FROM users WHERE username = %s AND password = %s',
            (username, password)
        )
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        if user:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('welcome'))
        else:
            flash('Invalid credentials. Please try again.')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/welcome')
def welcome():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    return render_template('welcome.html')


@app.route('/students')
def students():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute('SELECT * FROM student')
    students_list = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template('students.html', students=students_list)


@app.route('/submit', methods=['POST'])
def submit():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    name = request.form['name']
    marks = request.form['marks']
    email = request.form['email']
    phone = request.form['phone']
    address = request.form['address']
    dob = request.form['dob']
    gender = request.form['gender']
    course = request.form['course']

    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute('''
        INSERT INTO student (name, marks, email, phone, address, dob, gender, course)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ''', (name, marks, email, phone, address, dob, gender, course))
    connection.commit()
    cursor.close()
    connection.close()

    return f"Thank you, {name}. Your form has been submitted successfully for the {course} course."


if __name__ == '__main__':
    app.run(debug=True)
