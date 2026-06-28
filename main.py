"""
main.py — Interfaz de línea de comandos (CLI)

"""

import sys
from algoritmos import leer_entrada, escribir_salida, roFB, roV, roPD
from algoritmos import calcular_tiempos, costo_tablon


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)

    entrada, salida, metodo = sys.argv[1], sys.argv[2], sys.argv[3].upper()

    # Leer tablones
    try:
        tablones = leer_entrada(entrada)
    except Exception as e:
        print(f"Error leyendo archivo: {e}")
        sys.exit(1)

    n = len(tablones)
    print(f"\n{'='*50}")
    print(f" Plan de Riego Óptimo — {metodo}")
    print(f"{'='*50}")
    print(f" Tablones: {n}")
    print(f" {'Tablón':>7} {'ts':>5} {'tr':>5} {'p':>4} {'rp':>4}")
    print(f" {'-'*30}")
    for i, (ts, tr, p, rp) in enumerate(tablones):
        print(f" {i:>7} {ts:>5} {tr:>5} {p:>4} {rp:>4}")

    # Ejecutar algoritmo
    if metodo == 'FB':
        perm, costo = roFB(tablones)
        nombre = "Fuerza Bruta"
    elif metodo == 'V':
        perm, costo = roV(tablones)
        nombre = "Voraz"
    elif metodo == 'PD':
        perm, costo = roPD(tablones)
        nombre = "Programación Dinámica"
    else:
        print(f"Método desconocido: {metodo}. Use FB, V o PD.")
        sys.exit(1)

    # Mostrar resultado
    tiempos = calcular_tiempos(perm, tablones)
    print(f"\n Algoritmo    : {nombre}")
    print(f" Costo total  : {costo}")
    print(f" Orden de riego: {perm}")
    print(f"\n {'Tablón':>7} {'ts':>5} {'tr':>5} {'p':>4} {'rp':>4} {'t_inicio':>9} {'costo_parcial':>14}")
    print(f" {'-'*55}")
    for idx in perm:
        ts, tr, p, rp = tablones[idx]
        t_i = tiempos[idx]
        c_i = costo_tablon(idx, t_i, tablones)
        print(f" {idx:>7} {ts:>5} {tr:>5} {p:>4} {rp:>4} {t_i:>9} {c_i:>14}")
    print(f"{'='*50}\n")

    # Guardar salida
    try:
        escribir_salida(salida, perm, costo)
        print(f" Resultado guardado en: {salida}")
    except Exception as e:
        print(f"Error guardando archivo: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
