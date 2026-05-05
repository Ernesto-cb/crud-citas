import os
import psycopg2
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for

# Cargar variables de entorno desde el archivo .env
load_dotenv()

app = Flask(__name__)

# Función para obtener la conexión a la base de datos
def get_db_connection():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    return conn

# Función para inicializar la base de datos (crear tabla si no existe)
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS citas (
            id SERIAL PRIMARY KEY,
            texto TEXT NOT NULL,
            autor VARCHAR(255) NOT NULL,
            fecha DATE NULL,
            fuente TEXT NULL
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

# Ruta principal (Read)
@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM citas ORDER BY id DESC;')
    citas = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', citas=citas)

# Ruta para mostrar el formulario de añadir cita
@app.route('/add')
def add_form():
    return render_template('add.html')

# Ruta para procesar la nueva cita (Create)
@app.route('/add', methods=['POST'])
def add_quote():
    texto = request.form['texto']
    autor = request.form['autor']
    fecha = request.form['fecha'] or None  # Permite valores nulos
    fuente = request.form['fuente'] or None  # Permite valores nulos

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO citas (texto, autor, fecha, fuente) VALUES (%s, %s, %s, %s)',
        (texto, autor, fecha, fuente)
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('index'))

# Ruta para mostrar el formulario de edición de cita
@app.route('/edit/<int:id>')
def edit_form(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM citas WHERE id = %s', (id,))
    cita = cur.fetchone()
    cur.close()
    conn.close()
    return render_template('edit.html', cita=cita)

# Ruta para actualizar una cita (Update)
@app.route('/edit/<int:id>', methods=['POST'])
def edit_quote(id):
    texto = request.form['texto']
    autor = request.form['autor']
    fecha = request.form['fecha'] or None
    fuente = request.form['fuente'] or None

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'UPDATE citas SET texto = %s, autor = %s, fecha = %s, fuente = %s WHERE id = %s',
        (texto, autor, fecha, fuente, id)
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('index'))

# Ruta para eliminar una cita (Delete)
@app.route('/delete/<int:id>')
def delete_quote(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM citas WHERE id = %s', (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('index'))

init_db()

if __name__ == '__main__':
    # Esto solo se ejecuta en modo desarrollo local
    app.run(debug=True, host='0.0.0.0', port=5000)
