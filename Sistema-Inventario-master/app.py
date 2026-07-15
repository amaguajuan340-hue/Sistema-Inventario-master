import os
import shutil
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, send_file
import sqlite3
import pandas as pd
import io
from werkzeug.security import generate_password_hash, check_password_hash

# Obtener la ruta absoluta del directorio del proyecto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def realizar_respaldo_automatico():
    db_path = os.path.join(BASE_DIR, "inventario_general.db")
    carpeta_respaldos = os.path.join(BASE_DIR, "respaldos")
    
    if not os.path.exists(carpeta_respaldos):
        os.makedirs(carpeta_respaldos)

    if os.path.exists(db_path):
        fecha_hora = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_respaldo = f"respaldo_{fecha_hora}.db"
        ruta_final = os.path.join(carpeta_respaldos, nombre_respaldo)
        shutil.copy2(db_path, ruta_final)
        archivos = [os.path.join(carpeta_respaldos, f) for f in os.listdir(carpeta_respaldos) if f.startswith("respaldo_") and f.endswith(".db")]
        archivos.sort(key=os.path.getmtime)
        while len(archivos) > 5:
            archivo_viejo = archivos.pop(0)
            os.remove(archivo_viejo)

# ==========================================================
# CONFIGURACIÓN E INICIALIZACIÓN
# ==========================================================
app = Flask(__name__)
app.secret_key = 'clave_secreta_institucion_inventarios_2026'

COLUMNAS_OFICIALES = [
    "Código del Bien", "Código Anterior", "Identificador", "Nro de Acta/ Nro de Matriz",
    "(BLD) o (BCA)", "Bien", "Serie/ Identificación", "Modelo/ Características",
    "Marca/ Otros", "Crítico", "Moneda", "Valor de Compra", "Recompra", "Color",
    "Material", "Dimensiones", "Condición del Bien", "Habilitado", "Estado Bien",
    "Id Bodega", "Bodega", "Id Ubicación", "Ubicación de Bodega", "Nro de Cédula/ RUC",
    "Custodio Actual", "Custodio Activo", "Origen del Ingreso", "Tipo de Ingreso",
    "Nro de Compromiso", "Estado del Acta", "Contabilizado del Acta", 
    "Contabilizado del Bien", "Descripción", "Item/ Renglón", "Cuenta Contable",
    "Depreciable", "Fecha de Creación", "Fecha de Ingreso", "Fecha Última Depreciación",
    "Vida Útil", "Fecha Término Depreciación", "Valor Contable", "Valor Residual",
    "Valor en Libros", "Valor Depreciación Acumulada", "Comodato"
]

def conectar_db():
    ruta_db = os.path.join(BASE_DIR, 'inventario_general.db')
    conn = sqlite3.connect(ruta_db)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    ruta_db = os.path.join(BASE_DIR, 'inventario_general.db')
    conn = sqlite3.connect(ruta_db)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            rol TEXT NOT NULL
        )
    ''')
    
    # Asegurar que la columna Usuario Registro exista en inventario
    cursor.execute("PRAGMA table_info(inventario)")
    columnas_db = [info[1] for info in cursor.fetchall()]
    if "Usuario Registro" not in columnas_db:
        cursor.execute('ALTER TABLE inventario ADD COLUMN "Usuario Registro" TEXT')
    
    cursor.execute('SELECT * FROM usuarios WHERE username = ?', ('admin',))
    if not cursor.fetchone():
        password_encriptada = generate_password_hash('inamhi2026')
        cursor.execute('INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)', ('admin', password_encriptada, 'Administrador'))
    
    conn.commit()
    conn.close()

init_db()

# ==========================================================
# RUTAS DEL SISTEMA
# ==========================================================
@app.route('/')
def home():
    if 'usuario' in session: return redirect(url_for('inventario'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_input = request.form['username'].strip()
        password_input = request.form['password'].strip()
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM usuarios WHERE username = ?', (user_input,))
        usuario_encontrado = cursor.fetchone()
        conn.close()
        if usuario_encontrado and check_password_hash(usuario_encontrado['password'], password_input):
            session['usuario'] = usuario_encontrado['username']
            session['rol'] = usuario_encontrado['rol'].strip().lower()
            return redirect(url_for('inventario'))
        else:
            return render_template('login.html', error="Usuario o contraseña incorrectos.")
    return render_template('login.html')

@app.route('/inventario', methods=['GET', 'POST'])
def inventario():
    if 'usuario' not in session: return redirect(url_for('login'))
    conn = conectar_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        # Recopilar datos y añadir usuario de sesión
        datos_form = [request.form.get(col, "") for col in COLUMNAS_OFICIALES]
        datos_form.append(session['usuario']) # Añadir el nombre del usuario
        
        columnas_db = COLUMNAS_OFICIALES + ["Usuario Registro"]
        query_insert = f'INSERT INTO inventario ("' + '", "'.join(columnas_db) + '") VALUES (' + ', '.join(['?'] * len(columnas_db)) + ')'

        try:
            cursor.execute(query_insert, tuple(datos_form))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "<h3>Error: El Código del Bien ya existe.</h3><a href='/inventario'>Volver</a>"

    cursor.execute('SELECT * FROM inventario')
    bienes_guardados = cursor.fetchall()
    conn.close()

    return render_template('inventario.html', usuario=session['usuario'], rol=session.get('rol'), bienes=bienes_guardados, columnas_totales=COLUMNAS_OFICIALES)

@app.route('/editar/<path:codigo_activo>', methods=['GET', 'POST'])
def editar_bien(codigo_activo):
    codigo_activo = codigo_activo.strip()
    if 'usuario' not in session or session.get('rol', '') != 'administrador': return "Acceso denegado", 403
    conn = conectar_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        datos_bien = list(request.form.get(col, "") for col in COLUMNAS_OFICIALES)
        set_clause = ", ".join([f'"{col}" = ?' for col in COLUMNAS_OFICIALES])
        query_update = f'UPDATE inventario SET {set_clause} WHERE "Código del Bien" = ?'
        datos_bien.append(codigo_activo)
        cursor.execute(query_update, tuple(datos_bien))
        conn.commit()
        conn.close()
        return redirect(url_for('inventario'))
    cursor.execute('SELECT * FROM inventario WHERE "Código del Bien" = ?', (codigo_activo,))
    bien = cursor.fetchone()
    conn.close()
    return render_template('editar.html', bien=bien, columnas=COLUMNAS_OFICIALES)

@app.route('/inventario/eliminar', methods=['POST'], strict_slashes=False)
def eliminar_bien():
    codigo_activo = request.form.get('codigo_activo', '').strip()
    if 'usuario' not in session or session.get('rol', '') != 'administrador': return "Acceso denegado", 403
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM inventario WHERE "Código del Bien" = ?', (codigo_activo,))
    conn.commit()
    conn.close()
    return redirect(url_for('inventario'))

@app.route('/usuarios', methods=['GET', 'POST'])
def gestionar_usuarios():
    if 'usuario' not in session or session.get('rol', '') != 'administrador': return "Acceso denegado", 403
    conn = conectar_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        try:
            cursor.execute('INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)', (request.form['username'].strip(), generate_password_hash(request.form['password'].strip()), request.form['rol']))
            conn.commit()
        except: return "Error: Usuario ya existe."
    cursor.execute('SELECT id, username, rol FROM usuarios ORDER BY id ASC')
    usuarios = cursor.fetchall()
    conn.close()
    return render_template('usuarios.html', usuario=session['usuario'], usuarios=usuarios)

@app.route('/exportar')
def exportar():
    if 'usuario' not in session: return redirect(url_for('login'))
    conn = conectar_db()
    df = pd.read_sql_query('SELECT * FROM inventario', conn)
    conn.close()
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer: df.to_excel(writer, index=False)
    output.seek(0)
    return send_file(output, download_name='Reporte.xlsx', as_attachment=True)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    from waitress import serve
    realizar_respaldo_automatico()
    serve(app, host='0.0.0.0', port=5050)