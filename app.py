from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"

# Create database
def init_db():
    conn = sqlite3.connect('hospital.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    password TEXT)''')

    c.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    disease TEXT,
    patient_number TEXT,
    user_id INTEGER
)
""")

    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return redirect('/login')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('hospital.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username,password) VALUES (?,?)",
                  (username,password))
        conn.commit()
        conn.close()
        return redirect('/login')
    return render_template('register_user.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('hospital.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username,password))
        user = c.fetchone()
        conn.close()

        if user:
            session['user_id'] = user[0]
            return redirect('/dashboard')
        else:
            return "Invalid Credentials"

    return render_template('login.html')
@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('hospital.db')
    c = conn.cursor()

    c.execute("""
        SELECT name, age, gender, disease, patient_number 
        FROM patients
    """)

    patients = c.fetchall()
    conn.close()

    return render_template('dashboard.html', patients=patients)
@app.route('/hospital_form', methods=['GET', 'POST'])
def hospital_form():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        disease = request.form['disease']
        patient_number = request.form['patient_number']

        conn = sqlite3.connect('hospital.db')
        c = conn.cursor()

        c.execute("""
            INSERT INTO patients 
            (name, age, gender, disease, patient_number)
            VALUES (?, ?, ?, ?, ?)
        """, (name, age, gender, disease, patient_number))

        conn.commit()
        conn.close()

        return redirect('/dashboard')   
    return render_template('hospital_form.html')
    
@app.route('/doctor/<int:index>')
def doctor(index):
    conn = sqlite3.connect('hospital.db')
    c = conn.cursor()
    c.execute("SELECT name, age, gender, disease, patient_number FROM patients")
    patients = c.fetchall()
    conn.close()

    if len(patients) == 0:
        return "No Patients Registered"

    if index >= len(patients):
        index = 0

    patient = patients[index]

    return render_template('doctor.html', patient=patient, index=index, total=len(patients))
if __name__ == '__main__':
    app.run(debug=True)
