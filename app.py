"""
app.py  —  Interfaz web para el Plan de Riego Óptimo
Ejecutar: python app.py
Abrir:    http://localhost:5000
"""

import os
import traceback
from flask import Flask, render_template, request, jsonify, send_file
from algoritmos import (
    leer_entrada, escribir_salida,
    roFB, roV, roPD,
    calcular_tiempos, costo_tablon
)

# Rutas absolutas — funciona en Windows y Linux
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR   = os.path.join(BASE_DIR, 'uploads')
OUTPUT_DIR   = os.path.join(BASE_DIR, 'outputs')

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2 MB máx

# Estado en memoria (sesión simple de un solo usuario)
estado = {'tablones': [], 'resultados': {}}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/cargar', methods=['POST'])
def cargar():
    if 'archivo' not in request.files:
        return jsonify({'error': 'No se envió ningún archivo'}), 400

    f = request.files['archivo']
    if not f or f.filename == '':
        return jsonify({'error': 'Nombre de archivo vacío'}), 400

    # Guardar con nombre fijo para evitar problemas con caracteres especiales
    path = os.path.join(UPLOAD_DIR, 'entrada.txt')
    try:
        f.save(path)
    except Exception as e:
        return jsonify({'error': f'No se pudo guardar el archivo: {e}'}), 500

    try:
        tablones = leer_entrada(path)
    except Exception as e:
        return jsonify({'error': f'Error al leer el archivo: {e}'}), 500

    estado['tablones'] = tablones
    estado['resultados'] = {}

    datos = [{'id': i, 'ts': t[0], 'tr': t[1], 'p': t[2], 'rp': t[3]}
             for i, t in enumerate(tablones)]
    return jsonify({'ok': True, 'n': len(tablones), 'tablones': datos})


@app.route('/ejecutar/<metodo>', methods=['POST'])
def ejecutar(metodo):
    tablones = estado.get('tablones', [])
    if not tablones:
        return jsonify({'error': 'Primero carga un archivo de entrada'}), 400

    metodo = metodo.upper()
    try:
        if metodo == 'FB':
            perm, costo = roFB(tablones)
        elif metodo == 'V':
            perm, costo = roV(tablones)
        elif metodo == 'PD':
            perm, costo = roPD(tablones)
        else:
            return jsonify({'error': f'Método desconocido: {metodo}'}), 400

        tiempos = calcular_tiempos(perm, tablones)
        detalle = []
        for idx in perm:
            ts, tr, p, rp = tablones[idx]
            t_i = tiempos[idx]
            c_i = costo_tablon(idx, t_i, tablones)
            detalle.append({
                'tablon': idx, 'ts': ts, 'tr': tr,
                'p': p, 'rp': rp, 't_inicio': t_i, 'costo': c_i
            })

        resultado = {'perm': perm, 'costo': costo, 'detalle': detalle}
        estado['resultados'][metodo] = resultado

        # Guardar archivo de salida con ruta absoluta
        out_path = os.path.join(OUTPUT_DIR, f'salida_{metodo}.txt')
        escribir_salida(out_path, perm, costo)

        return jsonify({'ok': True, **resultado})

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/descargar/<metodo>')
def descargar(metodo):
    metodo = metodo.upper()
    out_path = os.path.join(OUTPUT_DIR, f'salida_{metodo}.txt')
    if not os.path.exists(out_path):
        return 'Archivo no encontrado. Ejecuta el algoritmo primero.', 404
    return send_file(out_path, as_attachment=True,
                     download_name=f'salida_{metodo}.txt')


if __name__ == '__main__':
    print("\n  Abre tu navegador en:  http://localhost:5000\n")
    app.run(debug=True, port=5000)
