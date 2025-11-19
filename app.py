from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
import os
import cv2
import face_recognition
import numpy as np
import base64
from web3 import Web3
from werkzeug.utils import secure_filename
import json


app = Flask(__name__)

# Load environment variables from .env file


app.secret_key = "secret_key"

# Database Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'voting'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

mysql = MySQL(app)

# Web3 Configuration (Ganache)
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))
with open('truffle/build/contracts/VoteContract.json') as f:
    contract_data = json.load(f)
abi = contract_data['abi']
contract_address = '0x3c02530234680194fFd14198027D0761712C40C9'
contract = w3.eth.contract(address=contract_address, abi=abi)

# Admin Credentials
ADMIN_EMAIL = 'admin'
ADMIN_PASSWORD = 'admin'




@app.route('/', methods=['GET', 'POST'])
def login():

    return render_template('index.html')




@app.route('/home')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid Credentials')
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT c.name, COUNT(v.id) as votes FROM candidates c LEFT JOIN votes v ON c.id = v.candidate_id GROUP BY c.id")
    data = cur.fetchall()
    return render_template('admin_dashboard.html', data=data)

@app.route('/admin/candidates', methods=['GET', 'POST'])
def manage_candidates():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        name = request.form['name']
        dob = request.form['dob']
        place = request.form['place']
        ward = request.form['ward']
        party = request.form['party']
        pic = request.files['picture']
        party_pic = request.files['party_pic']
        pic_path = os.path.join(app.config['UPLOAD_FOLDER'], 'candidates', secure_filename(pic.filename))
        party_pic_path = os.path.join(app.config['UPLOAD_FOLDER'], 'candidates', secure_filename(party_pic.filename))
        os.makedirs(os.path.dirname(pic_path), exist_ok=True)
        pic.save(pic_path)
        party_pic.save(party_pic_path)
        cur.execute("INSERT INTO candidates (name, picture, dob, place, ward_name, party_name, party_photo) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (name, pic_path, dob, place, ward, party, party_pic_path))
        mysql.connection.commit()
    cur.execute("SELECT * FROM candidates")
    candidates = cur.fetchall()
    return render_template('manage_candidates.html', candidates=candidates)

@app.route('/admin/candidates/edit/<int:id>', methods=['GET', 'POST'])
def edit_candidate(id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        name = request.form['name']
        dob = request.form['dob']
        place = request.form['place']
        ward = request.form['ward']
        party = request.form['party']

        # Update basic info
        cur.execute("""
            UPDATE candidates SET name=%s, dob=%s, place=%s, ward_name=%s, party_name=%s 
            WHERE id=%s
        """, (name, dob, place, ward, party, id))

        # Optional image updates
        if 'picture' in request.files and request.files['picture'].filename != '':
            picture = request.files['picture']
            pic_path = os.path.join(app.config['UPLOAD_FOLDER'], 'candidates', secure_filename(picture.filename))
            picture.save(pic_path)
            cur.execute("UPDATE candidates SET picture=%s WHERE id=%s", (pic_path, id))

        if 'party_pic' in request.files and request.files['party_pic'].filename != '':
            party_pic = request.files['party_pic']
            party_pic_path = os.path.join(app.config['UPLOAD_FOLDER'], 'candidates', secure_filename(party_pic.filename))
            party_pic.save(party_pic_path)
            cur.execute("UPDATE candidates SET party_photo=%s WHERE id=%s", (party_pic_path, id))

        mysql.connection.commit()
        flash("Candidate updated successfully.")
        return redirect(url_for('manage_candidates'))

    cur.execute("SELECT * FROM candidates WHERE id = %s", (id,))
    candidate = cur.fetchone()
    return render_template('edit_candidate.html', candidate=candidate)

@app.route('/admin/candidates/delete/<int:id>')
def delete_candidate(id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM candidates WHERE id = %s", (id,))
    mysql.connection.commit()
    flash("Candidate deleted successfully.")
    return redirect(url_for('manage_candidates'))

@app.route('/admin/voters')
def view_voters():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM voters")
    voters = cur.fetchall()
    return render_template('view_voters.html', voters=voters)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        place = request.form['place']
        uid = request.form['uid']
        image = request.files['image']
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], 'voters', secure_filename(image.filename))
        os.makedirs(os.path.dirname(image_path), exist_ok=True)
        image.save(image_path)
        img = face_recognition.load_image_file(image_path)
        encoding = face_recognition.face_encodings(img)[0]
        encoding_bytes = base64.b64encode(encoding.tobytes())
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO voters (username, email, place, uid_number, face_encoding, image_path) VALUES (%s, %s, %s, %s, %s, %s)",
                    (username, email, place, uid, encoding_bytes, image_path))
        mysql.connection.commit()
        flash("Registered Successfully")
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login1', methods=['GET', 'POST'])
def login1():
    if request.method == 'POST':
        email = request.form['email']
        uid = request.form['uid']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM voters WHERE email = %s AND uid_number = %s", (email, uid))
        voter = cur.fetchone()
        if voter:
            session['voter_id'] = voter[0]
            return redirect(url_for('vote'))
        flash("Invalid Credentials")
    return render_template('login1.html')


@app.route('/vote', methods=['GET', 'POST'])
def vote():
    if 'voter_id' not in session:
        return redirect(url_for('login'))

    voter_id = session['voter_id']
    cur = mysql.connection.cursor()

    # Check if already voted
    cur.execute("SELECT * FROM votes WHERE voter_id = %s", (voter_id,))
    if cur.fetchone():
        cur.execute("SELECT * FROM candidates")
        candidates = cur.fetchall()
        cur.execute("SELECT username FROM voters")
        voter_names = [row[0] for row in cur.fetchall()]
        flash("You have already voted")
        return render_template('vote.html', candidates=candidates, abi=abi, address=contract_address, voter_names=voter_names)

    # Fetch candidates and voters
    cur.execute("SELECT * FROM candidates")
    candidates = cur.fetchall()
    cur.execute("SELECT username FROM voters")
    voter_names = [row[0] for row in cur.fetchall()]

    if request.method == 'POST':
        candidate_id = request.form['candidate_id']
        tx_hash = request.form.get('tx_hash')
        image_base64 = request.form.get('image_base64')

        if not image_base64:
            flash("No image captured.")
            return redirect(url_for('vote'))

        try:
            header, encoded = image_base64.split(',', 1)
            img_bytes = base64.b64decode(encoded)
            img_np = np.frombuffer(img_bytes, dtype=np.uint8)
            frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
            encoding = face_recognition.face_encodings(frame)[0]
        except Exception as e:
            flash(f"Face encoding failed: {str(e)}")
            return redirect(url_for('vote'))

        # Compare with stored encoding
        cur.execute("SELECT face_encoding FROM voters WHERE id = %s", (voter_id,))
        stored_encoding_blob = cur.fetchone()[0]
        stored_encoding = np.frombuffer(base64.b64decode(stored_encoding_blob), dtype=np.float64)
        match = face_recognition.compare_faces([stored_encoding], encoding)[0]

        if match:
            cur.execute("INSERT INTO votes (voter_id, candidate_id, transaction_hash) VALUES (%s, %s, %s)",
                        (voter_id, candidate_id, tx_hash))
            mysql.connection.commit()
            flash("✅ Vote cast successfully and recorded.")
        else:
            flash("❌ Face did not match. Try again.")

        return redirect(url_for('vote'))

    return render_template('vote.html', candidates=candidates, abi=abi, address=contract_address, voter_names=voter_names)


# @app.route('/prediction', methods=['GET', 'POST'])
# def prediction():
  


#     return render_template('service.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')










@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
