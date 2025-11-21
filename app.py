from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from contextlib import closing

app = Flask(__name__)

def init_db():
    """Inicializa la base de datos si no existe"""
    with closing(sqlite3.connect('ESCUELA.db')) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tb_alumnos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                edad INTEGER NOT NULL,
                correo TEXT NOT NULL UNIQUE
            )
        ''')
        conn.commit()

def correo_existe(correo, id_alumno=None):
    """Verifica si el correo ya está registrado"""
    with closing(sqlite3.connect('ESCUELA.db')) as conn:
        cursor = conn.cursor()
        if id_alumno:
            cursor.execute("SELECT COUNT(*) FROM tb_alumnos WHERE correo = ? AND id != ?", (correo, id_alumno))
        else:
            cursor.execute("SELECT COUNT(*) FROM tb_alumnos WHERE correo = ?", (correo,))
        return cursor.fetchone()[0] > 0

@app.route("/")
def inicio():
    """Muestra la lista de alumnos"""
    with closing(sqlite3.connect('ESCUELA.db')) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tb_alumnos ORDER BY id DESC")
        alumnos = cursor.fetchall()
    return render_template("index.html", alumnos=alumnos)

@app.route("/crear", methods=["GET", "POST"])
def crear():
    """Crea un nuevo alumno"""
    mensaje = ""
    
    if request.method == 'POST':
        try:
            nombre = request.form.get('nombre', '').strip()
            edad = request.form.get('edad', type=int)
            correo = request.form.get('correo', '').strip()
            
            # Validaciones
            if not nombre or not correo:
                mensaje = "Error: Todos los campos son obligatorios"
            elif edad is None or edad < 0 or edad > 150:
                mensaje = "Error: Edad inválida"
            elif correo_existe(correo):
                mensaje = "Error: El correo ya está registrado"
            else:
                with closing(sqlite3.connect('ESCUELA.db')) as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO tb_alumnos (nombre, edad, correo) VALUES (?, ?, ?)",
                        (nombre, edad, correo)
                    )
                    conn.commit()
                return redirect(url_for('inicio'))
                
        except Exception as e:
            mensaje = f"Error: {str(e)}"
    
    return render_template("crear.html", mensaje=mensaje)

@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    """Edita un alumno existente"""
    mensaje = ""
    
    if request.method == 'POST':
        try:
            nombre = request.form.get('nombre', '').strip()
            edad = request.form.get('edad', type=int)
            correo = request.form.get('correo', '').strip()
            
            # Validaciones
            if not nombre or not correo:
                mensaje = "Error: Todos los campos son obligatorios"
            elif edad is None or edad < 0 or edad > 150:
                mensaje = "Error: Edad inválida"
            elif correo_existe(correo, id):
                mensaje = "Error: El correo ya está registrado"
            else:
                with closing(sqlite3.connect('ESCUELA.db')) as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "UPDATE tb_alumnos SET nombre=?, edad=?, correo=? WHERE id=?",
                        (nombre, edad, correo, id)
                    )
                    conn.commit()
                return redirect(url_for('inicio'))
                
        except Exception as e:
            mensaje = f"Error: {str(e)}"
    
    # Obtener datos del alumno
    with closing(sqlite3.connect('ESCUELA.db')) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tb_alumnos WHERE id=?", (id,))
        alumno = cursor.fetchone()
    
    if not alumno:
        return redirect(url_for('inicio'))
    
    return render_template("editar.html", alumno=alumno, mensaje=mensaje)

@app.route("/eliminar/<int:id>")
def eliminar(id):
    """Elimina un alumno"""
    try:
        with closing(sqlite3.connect('ESCUELA.db')) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tb_alumnos WHERE id=?", (id,))
            conn.commit()
    except Exception as e:
        print(f"Error al eliminar: {e}")
    
    return redirect(url_for('inicio'))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
