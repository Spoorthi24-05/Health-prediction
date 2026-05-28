from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Database path
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "database.db")

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# Patient Model
class Patient(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(100), nullable=False)

    dob = db.Column(db.String(20), nullable=False)

    email = db.Column(db.String(100), nullable=False)

    glucose = db.Column(db.Float, nullable=False)

    haemoglobin = db.Column(db.Float, nullable=False)

    cholesterol = db.Column(db.Float, nullable=False)

    remarks = db.Column(db.String(300), nullable=False)


# AI Prediction Logic
def generate_remarks(glucose, hb, cholesterol):

    remarks = []

    if glucose > 140:
        remarks.append("High glucose risk")

    if hb < 12:
        remarks.append("Low haemoglobin")

    if cholesterol > 200:
        remarks.append("High cholesterol")

    if not remarks:
        return "Patient values appear normal"

    return ", ".join(remarks)


# Home Page
@app.route('/')
def index():

    patients = Patient.query.all()

    return render_template('index.html', patients=patients)


# Add Patient
@app.route('/add', methods=['GET', 'POST'])
def add_patient():

    if request.method == 'POST':

        full_name = request.form['full_name']

        dob = request.form['dob']

        email = request.form['email']

        glucose = float(request.form['glucose'])

        haemoglobin = float(request.form['haemoglobin'])

        cholesterol = float(request.form['cholesterol'])

        remarks = generate_remarks(
            glucose,
            haemoglobin,
            cholesterol
        )

        patient = Patient(
            full_name=full_name,
            dob=dob,
            email=email,
            glucose=glucose,
            haemoglobin=haemoglobin,
            cholesterol=cholesterol,
            remarks=remarks
        )

        db.session.add(patient)

        db.session.commit()

        return redirect('/')

    return render_template('add.html')


# Edit Patient
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_patient(id):

    patient = Patient.query.get_or_404(id)

    if request.method == 'POST':

        patient.full_name = request.form['full_name']

        patient.dob = request.form['dob']

        patient.email = request.form['email']

        patient.glucose = float(request.form['glucose'])

        patient.haemoglobin = float(request.form['haemoglobin'])

        patient.cholesterol = float(request.form['cholesterol'])

        patient.remarks = generate_remarks(
            patient.glucose,
            patient.haemoglobin,
            patient.cholesterol
        )

        db.session.commit()

        return redirect('/')

    return render_template('edit.html', patient=patient)


# Delete Patient
@app.route('/delete/<int:id>')
def delete_patient(id):

    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)

    db.session.commit()

    return redirect('/')


# Create Database Automatically
with app.app_context():

    db.drop_all()

    db.create_all()


# Run App
if __name__ == '__main__':

    app.run(debug=True)