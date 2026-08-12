from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
from reportlab.pdfgen import canvas

app = Flask(__name__)

# 🔌 BASE DE DATOS

import os

def get_db():
    conn = sqlite3.connect("colegio.db")
    conn.row_factory = sqlite3.Row
    return conn

# 🏠 HOME
@app.route('/')
def home():
    db = get_db()
    estudiantes = db.execute("SELECT * FROM estudiantes").fetchall()
    db.close()

    return render_template("home.html", students=estudiantes)

# ➕ AGREGAR ESTUDIANTE
@app.route('/agregar', methods=['POST'])
def agregar():
    nombre = request.form.get("nombre")

    db = get_db()
    db.execute("INSERT INTO estudiantes (nombre) VALUES (?)", (nombre,))
    db.commit()
    db.close()

    return redirect(url_for("home"))

# ❌ ELIMINAR
@app.route('/eliminar/<int:id>')
def eliminar(id):
    db = get_db()
    db.execute("DELETE FROM estudiantes WHERE id=?", (id,))
    db.commit()
    db.close()

    return redirect(url_for("home"))

# 🧸 EVALUAR
@app.route('/evaluar', methods=['GET', 'POST'])
def evaluar():
    db = get_db()

    if request.method == "POST":
        db.execute("""
            INSERT INTO evaluaciones
            (estudiante_id, participacion, comportamiento, tareas, comentario)
            VALUES (?, ?, ?, ?, ?)
        """, (
            request.form.get("estudiante"),
            request.form.get("participacion"),
            request.form.get("comportamiento"),
            request.form.get("tareas"),
            request.form.get("comentario")
        ))

        db.commit()
        db.close()
        return redirect(url_for("reportes"))

    estudiantes = db.execute("SELECT * FROM estudiantes").fetchall()
    db.close()

    return render_template("evaluar.html", students=estudiantes)

# 📊 REPORTES
@app.route('/reportes')
def reportes():
    db = get_db()

    evaluaciones = db.execute("""
        SELECT e.*, s.nombre
        FROM evaluaciones e
        JOIN estudiantes s ON e.estudiante_id = s.id
    """).fetchall()

    db.close()

    return render_template("reportes.html", evaluaciones=evaluaciones)



# 👶 ESTUDIANTE
@app.route('/estudiante/<int:id>')
def estudiante(id):
    db = get_db()

    estudiante = db.execute(
        "SELECT * FROM estudiantes WHERE id=?", (id,)
    ).fetchone()

    evaluaciones = db.execute(
        "SELECT * FROM evaluaciones WHERE estudiante_id=?", (id,)
    ).fetchall()

    db.close()

    return render_template("estudiante.html",
                        estudiante=estudiante,
                        evaluaciones=evaluaciones)

# 📄 BOLETÍN PDF
@app.route('/boletin/<int:id>')
def boletin(id):
    db = get_db()

    estudiante = db.execute(
        "SELECT * FROM estudiantes WHERE id=?",
        (id,)
    ).fetchone()

    evaluaciones = db.execute(
        "SELECT * FROM evaluaciones WHERE estudiante_id=?",
        (id,)
    ).fetchall()

    db.close()

    archivo = f"boletin_{id}.pdf"
    c = canvas.Canvas(archivo)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 800, f"Boletín Escolar - {estudiante['nombre']}")

    y = 750

    for e in evaluaciones:
        c.setFont("Helvetica", 12)
        c.drawString(100, y, f"Participación: {e['participacion']}")
        c.drawString(100, y-15, f"Comportamiento: {e['comportamiento']}")
        c.drawString(100, y-30, f"Tareas: {e['tareas']}")
        c.drawString(100, y-45, f"Comentario: {e['comentario']}")
        y -= 80

        if y < 100:
            c.showPage()
            y = 750

    c.save()

    return send_file(archivo, as_attachment=True)



# ▶️ EJECUCIÓN LOCAL
if __name__ == "__main__":
    app.run(debug=True, port=5001)