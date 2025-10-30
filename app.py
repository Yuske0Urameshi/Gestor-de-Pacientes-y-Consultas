import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Obtiene la ruta absoluta de la carpeta donde está app.py
basedir = os.path.abspath(os.path.dirname(__file__))

# Define la ruta completa de la base de datos
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'gestor.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelos
class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    edad = db.Column(db.Integer, nullable=False)
    sexo = db.Column(db.String(10), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    consultas = db.relationship('Consulta', backref='paciente', lazy=True)

class Medico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    especialidad = db.Column(db.String(100), nullable=False)
    consultas = db.relationship('Consulta', backref='medico', lazy=True)

class Consulta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_paciente = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    id_medico = db.Column(db.Integer, db.ForeignKey('medico.id'), nullable=False)
    fecha = db.Column(db.String(20), nullable=False)
    diagnostico = db.Column(db.String(200), nullable=False)

# Crear la base de datos
with app.app_context():
    db.create_all()

# Rutas
@app.route('/')
def index():
    return render_template('index.html')

# Pacientes
@app.route('/pacientes', methods=['GET', 'POST'])
def gestion_pacientes():
    if request.method == 'POST':
        paciente = Paciente(
            nombre=request.form['nombre'],
            edad=request.form['edad'],
            sexo=request.form['sexo'],
            telefono=request.form['telefono']
        )
        db.session.add(paciente)
        db.session.commit()
        return redirect(url_for('gestion_pacientes'))
    pacientes = Paciente.query.all()
    return render_template('pacientes.html', pacientes=pacientes)

# Médicos
@app.route('/medicos', methods=['GET', 'POST'])
def gestion_medicos():
    if request.method == 'POST':
        medico = Medico(
            nombre=request.form['nombre'],
            especialidad=request.form['especialidad']
        )
        db.session.add(medico)
        db.session.commit()
        return redirect(url_for('gestion_medicos'))
    medicos = Medico.query.all()
    return render_template('medicos.html', medicos=medicos)

# Consultas
@app.route('/consultas', methods=['GET', 'POST'])
def gestion_consultas():
    if request.method == 'POST':
        consulta = Consulta(
            id_paciente=int(request.form['id_paciente']),
            id_medico=int(request.form['id_medico']),
            fecha=request.form['fecha'],
            diagnostico=request.form['diagnostico']
        )
        db.session.add(consulta)
        db.session.commit()
        return redirect(url_for('gestion_consultas'))

    # Filtrado
    filtro_medico = request.args.get('medico', type=int)
    filtro_fecha = request.args.get('fecha', type=str)

    consultas_query = Consulta.query
    if filtro_medico:
        consultas_query = consultas_query.filter_by(id_medico=filtro_medico)
    if filtro_fecha:
        consultas_query = consultas_query.filter_by(fecha=filtro_fecha)

    consultas = consultas_query.all()
    pacientes = Paciente.query.all()
    medicos = Medico.query.all()
    return render_template('consultas.html', consultas=consultas, pacientes=pacientes, medicos=medicos)

# Historial por paciente
@app.route('/historial/<int:id_paciente>')
def historial(id_paciente):
    historial = Consulta.query.filter_by(id_paciente=id_paciente).all()
    paciente = Paciente.query.get_or_404(id_paciente)
    medicos = Medico.query.all()
    return render_template('historial.html', historial=historial, paciente=paciente, medicos=medicos)

if __name__ == '__main__':
    app.run(debug=True)
