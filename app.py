from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---------- FUNCIONES BASE DE DATOS ----------
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS registros (
                        id TEXT PRIMARY KEY,
                        ip TEXT,
                        marca TEXT,
                        modelo TEXT,
                        software TEXT,
                        fecha_hasta TEXT,
                        usuario_actual TEXT,
                        estado TEXT)''')
    conn.commit()
    conn.close()

def get_registros():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM registros")
    datos = cursor.fetchall()
    conn.close()
    return datos

# ---------- RUTAS ----------
@app.route('/')
def index():  # Renombrado de 'home' a 'index'
    return render_template('index.html')  # Página principal con botones

@app.route('/abm')
def abm():
    registros = get_registros()
    return render_template('index-abm.html', registros=registros)

@app.route('/reserva')
def reserva():
    registros = get_registros()
    return render_template('reserva.html', registros=registros)

@app.route('/tarjetas')
def tarjetas():
    registros = get_registros()
    return render_template('tarjetas.html', registros=registros)

@app.route('/agregar', methods=['POST'])
def agregar():
    data = request.json
    fecha_actual = datetime.now().strftime('%Y-%m-%d')
    estado = "DISPONIBLE" if data['fecha_hasta'] < fecha_actual else "OCUPADO"

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO registros VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                       (data['id'], data['ip'], data['marca'], data['modelo'],
                        data['software'], data['fecha_hasta'], data['usuario_actual'], estado))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"success": False, "error": "El ID ya existe. Ingrese uno diferente."})
    conn.close()
    return jsonify({"success": True, "estado": estado})

@app.route('/editar', methods=['POST'])
def editar():
    data = request.json
    fecha_actual = datetime.now().strftime('%Y-%m-%d')
    estado = "DISPONIBLE" if data['fecha_hasta'] < fecha_actual else "OCUPADO"

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE registros SET ip=?, marca=?, modelo=?, software=?, fecha_hasta=?, usuario_actual=?, estado=? WHERE id=?",
                   (data['ip'], data['marca'], data['modelo'], data['software'],
                    data['fecha_hasta'], data['usuario_actual'], estado, data['id']))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "estado": estado})

@app.route('/eliminar', methods=['POST'])
def eliminar():
    data = request.json
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM registros WHERE id=?", (data['id'],))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

