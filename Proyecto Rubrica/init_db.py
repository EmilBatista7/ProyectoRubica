import sqlite3

conn = sqlite3.connect("colegio.db")
cursor = conn.cursor()

# 👶 ESTUDIANTES
cursor.execute("""
CREATE TABLE IF NOT EXISTS estudiantes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
)
""")

# 📊 EVALUACIONES
cursor.execute("""
CREATE TABLE IF NOT EXISTS evaluaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    estudiante_id INTEGER,
    participacion TEXT,
    comportamiento TEXT,
    tareas TEXT,
    comentario TEXT
)
""")

conn.commit()
conn.close()

print("Base de datos creada correctamente")