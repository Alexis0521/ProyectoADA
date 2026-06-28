"""
algoritmos.py

Cada tablón Ti = (ts, tr, p, rp)
  ts : tiempo de supervivencia (días máximos sin riego)
  tr : tiempo de regado (días que tarda regarlo)
  p  : prioridad (1–4, siendo 4 la más alta)
  rp : tiempo de riego perfecto (instante ideal de inicio)

Una programación es una permutación Π que indica el orden de riego.
El costo CR_F[i] de cada tablón depende de si se riega en tiempo perfecto,
antes o después de su umbral de supervivencia.
"""

import itertools


# ──────────────────────────────────────────────────────────────────
# Funciones auxiliares
# ──────────────────────────────────────────────────────────────────

def calcular_tiempos(perm, tablones):
    """
    Dado el orden de riego (perm) y la lista de tablones,
    devuelve un vector t donde t[i] es el tiempo de inicio
    del riego del tablón i.
    El primer tablón siempre empieza en t=0.
    """
    n = len(perm)
    t = [0] * n
    for j in range(1, n):
        prev = perm[j - 1]
        t[perm[j]] = t[prev] + tablones[prev][1]  # t_anterior + tr_anterior
    return t


def costo_tablon(i, t_inicio, tablones):
    """
    Costo de riego del tablón i cuando su riego comienza en t_inicio.

    Caso 1 (riego perfecto):  t_inicio == rp
        CR = ts - (t_inicio + tr)

    Caso 2 (sin daño, termina antes):  ts - tr >= t_inicio
        CR = 2 * (ts - (t_inicio + tr))

    Caso 3 (retraso, ya dañado):  en otro caso
        CR = 2 * p * ((t_inicio + tr) - ts)
    """
    ts, tr, p, rp = tablones[i]
    t = t_inicio
    if t == rp:
        return ts - (t + tr)
    elif ts - tr >= t:
        return 2 * (ts - (t + tr))
    else:
        return 2 * p * ((t + tr) - ts)


def costo_total(perm, tablones):
    """Costo total de la finca para una permutación dada."""
    t = calcular_tiempos(perm, tablones)
    return sum(costo_tablon(i, t[i], tablones) for i in range(len(tablones)))


# ──────────────────────────────────────────────────────────────────
# 1. FUERZA BRUTA  —  O(n! · n)
# ──────────────────────────────────────────────────────────────────

def roFB(tablones):
    """
    Genera todas las n! permutaciones posibles y devuelve la de menor costo.

    Complejidad temporal : O(n! · n)
    Complejidad espacial : O(n)  (solo guardamos la mejor solución)
    Corrección           : siempre óptima (explora el espacio completo)

    Retorna: (permutacion_optima, costo_minimo)
    """
    n = len(tablones)
    mejor_costo = None
    mejor_perm = None
    for perm in itertools.permutations(range(n)):
        c = costo_total(perm, tablones)
        if mejor_costo is None or c < mejor_costo:
            mejor_costo = c
            mejor_perm = list(perm)
    return mejor_perm, mejor_costo


# ──────────────────────────────────────────────────────────────────
# 2. ALGORITMO VORAZ  —  O(n log n)
# ──────────────────────────────────────────────────────────────────

def roV(tablones):
    """
    Estrategia voraz: ordena tablones de mayor prioridad a menor.
    En caso de empate en prioridad, prefiere el tablón más urgente
    (menor ts). Si hay doble empate, prefiere mayor rp.

    Criterio de selección local:
      1° mayor p (prioridad)
      2° menor ts (más urgente)
      3° mayor rp (más cercano al tiempo perfecto)

    Complejidad temporal : O(n log n)
    Complejidad espacial : O(n)
    Corrección           : NO siempre óptima (heurística)

    Retorna: (permutacion, costo)
    """
    n = len(tablones)
    orden = sorted(range(n),
                   key=lambda i: (-tablones[i][2], tablones[i][0], -tablones[i][3]))
    c = costo_total(orden, tablones)
    return orden, c


# ──────────────────────────────────────────────────────────────────
# 3. PROGRAMACIÓN DINÁMICA  —  O(n² · 2ⁿ) tiempo, O(n · 2ⁿ) espacio
# ──────────────────────────────────────────────────────────────────

def roPD(tablones):
    """
    Programación dinámica con máscara de bits (variante de TSP hold-out).

    Subestructura óptima:
      Si la permutación óptima Π* = [π₀, π₁, …, πₙ₋₁], entonces
      para cualquier prefijo [π₀, …, πₖ] el costo parcial es mínimo
      entre todas las maneras de regar ese subconjunto terminando en πₖ.

    Estado: dp[mask][i]
      mask  : subconjunto de tablones ya regados (bitmask)
      i     : último tablón regado
      valor : (costo_acumulado_mínimo, tiempo_de_inicio_de_i)

    Recurrencia:
      dp[mask | (1<<j)][j] = min sobre i en mask de:
          dp[mask][i].costo + costo_tablon(j, t_inicio_j)
      donde t_inicio_j = dp[mask][i].t_inicio_i + tr[i]

    Base: dp[1<<i][i] = (costo_tablon(i, 0), 0)  para todo i

    Reconstrucción: tabla parent[mask][i] = tablón anterior a i
    en la solución óptima con subconjunto mask.

    Complejidad temporal : O(n² · 2ⁿ)
    Complejidad espacial : O(n · 2ⁿ)
    Corrección           : siempre óptima

    Retorna: (permutacion_optima, costo_minimo)
    """
    n = len(tablones)
    INF = float('inf')
    total = 1 << n  # 2^n estados de máscara

    # dp[mask][i] = (costo_parcial, tiempo_inicio_de_i)
    dp = [[(INF, -1)] * n for _ in range(total)]
    parent = [[-1] * n for _ in range(total)]

    # Caso base: cada tablón puede ser el primero (comienza en t=0)
    for i in range(n):
        c = costo_tablon(i, 0, tablones)
        dp[1 << i][i] = (c, 0)

    # Llenar la tabla de menor a mayor máscara
    for mask in range(1, total):
        for i in range(n):
            if not (mask & (1 << i)):
                continue  # i no está en este subconjunto
            costo_i, t_i = dp[mask][i]
            if costo_i == INF:
                continue  # estado no alcanzable
            t_siguiente = t_i + tablones[i][1]  # cuando termina i
            for j in range(n):
                if mask & (1 << j):
                    continue  # j ya fue regado
                new_mask = mask | (1 << j)
                c_j = costo_tablon(j, t_siguiente, tablones)
                nuevo_costo = costo_i + c_j
                if nuevo_costo < dp[new_mask][j][0]:
                    dp[new_mask][j] = (nuevo_costo, t_siguiente)
                    parent[new_mask][j] = i

    # Encontrar el último tablón óptimo en la solución completa
    full_mask = total - 1
    mejor_costo = INF
    mejor_ultimo = -1
    for i in range(n):
        if dp[full_mask][i][0] < mejor_costo:
            mejor_costo = dp[full_mask][i][0]
            mejor_ultimo = i

    # Reconstruir la permutación desde el parent
    perm = []
    mask = full_mask
    cur = mejor_ultimo
    while cur != -1:
        perm.append(cur)
        prev = parent[mask][cur]
        mask ^= (1 << cur)
        cur = prev
    perm.reverse()

    return perm, mejor_costo


# ──────────────────────────────────────────────────────────────────
# Lectura / Escritura de archivos
# ──────────────────────────────────────────────────────────────────

def leer_entrada(path):
    """
    Lee un archivo de entrada con formato:
      n
      ts0,tr0,p0,rp0
      ts1,tr1,p1,rp1
      ...
    Retorna lista de tuplas (ts, tr, p, rp).
    Compatible con Windows (\r\n) y Linux (\n).
    """
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        lineas = [l.strip() for l in f if l.strip()]
    n = int(lineas[0])
    tablones = []
    for i in range(1, n + 1):
        # Acepta comas o espacios como separador
        partes = lineas[i].replace(' ', '').replace('\t', '').split(',')
        ts, tr, p, rp = int(partes[0]), int(partes[1]), int(partes[2]), int(partes[3])
        tablones.append((ts, tr, p, rp))
    return tablones


def escribir_salida(path, perm, costo):
    """
    Escribe la salida con formato:
      costo
      pi0
      pi1
      ...
    """
    with open(path, 'w') as f:
        f.write(f"{costo}\n")
        for idx in perm:
            f.write(f"{idx}\n")
