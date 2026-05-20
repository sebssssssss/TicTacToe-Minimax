"""
╔══════════════════════════════════════════════════════════════════╗
║         PRÁCTICA 3 — AGENTE TIC-TAC-TOE CON MINIMAX             ║
║         Búsqueda Adversaria con Poda Alfa-Beta                   ║
╚══════════════════════════════════════════════════════════════════╝

ACTIVIDAD 1 — FORMULACIÓN DEL PROBLEMA
───────────────────────────────────────
  Problema       : Tic-Tac-Toe (3 en raya) en tablero 3×3.
  Espacio estados: Cada celda puede ser X, O o vacía → 3^9 = 19,683
                   configuraciones posibles (no todas alcanzables).
                   Estados legales alcanzables ≈ 5,478.
                   Estados terminales: 255,168 hojas en el árbol de juego.
  Estado inicial : Tablero vacío, turno del agente (X).
  Acciones       : Colocar ficha (X u O) en cualquier celda vacía.
  Transición     : El tablero pasa al siguiente estado tras cada acción.
  Prueba terminal: Tres fichas iguales en línea O tablero lleno (empate).
  Utilidad       : +1 si X gana, -1 si O gana, 0 si empate.
  Jugadores      : MAX = agente (X), MIN = oponente (O).
  Alumno         : Gonzalo Sebastian Perez Moncayo

ACTIVIDADES 2-6 → implementadas en las funciones a continuación.
"""

import time
import random
import math

def tablero_inicial():
    """Tablero vacío: lista de 9 posiciones (índices 0-8), None = vacía."""
    return [None] * 9


def celdas_libres(tablero):
    """Devuelve los índices de las celdas vacías (acciones disponibles)."""
    return [i for i, v in enumerate(tablero) if v is None]


def hacer_movimiento(tablero, pos, jugador):
    """Retorna un nuevo tablero con la ficha del jugador en pos."""
    nuevo = tablero[:]
    nuevo[pos] = jugador
    return nuevo


def ganador(tablero):
    """Retorna 'X', 'O' o None según quién haya ganado."""
    lineas = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6),
    ]
    for a, b, c in lineas:
        if tablero[a] and tablero[a] == tablero[b] == tablero[c]:
            return tablero[a]
    return None


def es_terminal(tablero):
    """True si el juego terminó (alguien ganó o tablero lleno)."""
    return ganador(tablero) is not None or not celdas_libres(tablero)


def mostrar_tablero(tablero):
    """Imprime el tablero en consola."""
    simbolos = {None: '.', 'X': 'X', 'O': 'O'}
    print()
    for fila in range(3):
        print(" | ".join(simbolos[tablero[fila * 3 + col]] for col in range(3)))
        if fila < 2:
            print("---------")
    print()

_nodos_visitados = 0


def minimax(tablero, es_maximizador, alfa, beta):
    """
    Algoritmo Minimax con poda Alfa-Beta.

    Parámetros:
        tablero        : estado actual del juego.
        es_maximizador : True si es el turno del agente (X), False si es O.
        alfa           : mejor valor garantizado para MAX hasta ahora.
        beta           : mejor valor garantizado para MIN hasta ahora.

    Función de evaluación:
        +1  →  agente X gana
         0  →  empate
        -1  →  oponente O gana
    """
    global _nodos_visitados
    _nodos_visitados += 1

    w = ganador(tablero)
    if w == 'X':
        return 1
    if w == 'O':
        return -1
    if not celdas_libres(tablero):
        return 0

    if es_maximizador:
        mejor = -math.inf
        for pos in celdas_libres(tablero):
            val = minimax(hacer_movimiento(tablero, pos, 'X'), False, alfa, beta)
            mejor = max(mejor, val)
            alfa = max(alfa, mejor)
            if beta <= alfa:          # poda beta
                break
        return mejor
    else:
        mejor = math.inf
        for pos in celdas_libres(tablero):
            val = minimax(hacer_movimiento(tablero, pos, 'O'), True, alfa, beta)
            mejor = min(mejor, val)
            beta = min(beta, mejor)
            if beta <= alfa:          # poda alfa
                break
        return mejor


def mejor_movimiento(tablero):
    """
    Determina la mejor acción para el agente X usando Minimax.
    Retorna: (posición óptima, nodos visitados, tiempo en segundos)
    """
    global _nodos_visitados
    _nodos_visitados = 0

    inicio = time.perf_counter()
    mejor_val = -math.inf
    mejor_pos = None

    for pos in celdas_libres(tablero):
        val = minimax(hacer_movimiento(tablero, pos, 'X'), False, -math.inf, math.inf)
        if val > mejor_val:
            mejor_val = val
            mejor_pos = pos

    tiempo = time.perf_counter() - inicio
    return mejor_pos, _nodos_visitados, tiempo

def jugar_vs_humano():
    """Partida interactiva: Agente (X) vs Humano (O)."""
    tablero = tablero_inicial()
    turno = 'X'
    print("\n=== Tic-Tac-Toe: Agente (X) vs Humano (O) ===")
    print("Referencia de posiciones:")
    print(" 0 | 1 | 2\n---------\n 3 | 4 | 5\n---------\n 6 | 7 | 8\n")

    while not es_terminal(tablero):
        mostrar_tablero(tablero)
        if turno == 'X':
            pos, nodos, t = mejor_movimiento(tablero)
            print(f"[Agente X] → posición {pos}  "
                  f"(nodos evaluados={nodos}, tiempo={t * 1000:.2f} ms)")
            tablero = hacer_movimiento(tablero, pos, 'X')
            turno = 'O'
        else:
            libres = celdas_libres(tablero)
            while True:
                try:
                    pos = int(input(f"Tu turno (O). Elige posición {libres}: "))
                    if pos in libres:
                        break
                    print("  Posición no válida, intenta de nuevo.")
                except ValueError:
                    print("  Ingresa un número entero.")
            tablero = hacer_movimiento(tablero, pos, 'O')
            turno = 'X'

    mostrar_tablero(tablero)
    w = ganador(tablero)
    if w == 'X':
        print("Resultado: ¡El agente ganó!")
    elif w == 'O':
        print("Resultado: ¡Ganaste!")
    else:
        print("Resultado: ¡Empate!")


def jugar_vs_predefinido():
    """
    Partida Agente (X) vs oponente con movimientos predefinidos (O).
    El oponente sigue una secuencia fija de posiciones conocida de antemano.
    Se prueban 3 secuencias distintas para evaluar el comportamiento del agente.
    """
    secuencias = [
        {
            "nombre": "Secuencia 1 — oponente intenta fila superior (0→1→2)",
            "movimientos": [0, 1, 2, 3, 4],
        },
        {
            "nombre": "Secuencia 2 — oponente intenta diagonal (0→4→8)",
            "movimientos": [0, 4, 8, 2, 6],
        },
        {
            "nombre": "Secuencia 3 — oponente intenta columna izquierda (0→3→6)",
            "movimientos": [0, 3, 6, 1, 2],
        },
    ]

    print("\n=== Agente Minimax (X) vs Oponente Predefinido (O) ===\n")

    for seq in secuencias:
        print(f"  {seq['nombre']}")
        print(f"  Movimientos previstos del oponente: {seq['movimientos']}")
        tablero = tablero_inicial()
        turno = 'X'
        idx_oponente = 0
        total_nodos = 0

        while not es_terminal(tablero):
            if turno == 'X':
                pos, nodos, t = mejor_movimiento(tablero)
                total_nodos += nodos
                print(f"    [Agente X]    → posición {pos}  (nodos={nodos}, tiempo={t*1000:.2f} ms)")
                tablero = hacer_movimiento(tablero, pos, 'X')
                turno = 'O'
            else:
                movimiento_aplicado = False
                while idx_oponente < len(seq['movimientos']):
                    pos = seq['movimientos'][idx_oponente]
                    idx_oponente += 1
                    if tablero[pos] is None:
                        print(f"    [Oponente O]  → posición {pos} (predefinida)")
                        tablero = hacer_movimiento(tablero, pos, 'O')
                        movimiento_aplicado = True
                        break
                if not movimiento_aplicado:
                    pos = random.choice(celdas_libres(tablero))
                    print(f"    [Oponente O]  → posición {pos} (aleatorio, secuencia agotada)")
                    tablero = hacer_movimiento(tablero, pos, 'O')
                turno = 'X'

        mostrar_tablero(tablero)
        w = ganador(tablero)
        if w == 'X':
            print(f"  Resultado: Agente ganó ✓  (total nodos={total_nodos:,})\n")
        elif w == 'O':
            print(f"  Resultado: Oponente ganó  (total nodos={total_nodos:,})\n")
        else:
            print(f"  Resultado: Empate         (total nodos={total_nodos:,})\n")


def _una_partida_simulada():
    """
    Una partida: Agente Minimax (X) vs oponente aleatorio (O).
    Retorna: (ganador 'X'/'O'/None, nodos totales del agente, tiempo total)
    """
    tablero = tablero_inicial()
    turno = 'X'
    total_nodos = 0
    total_tiempo = 0.0

    while not es_terminal(tablero):
        if turno == 'X':
            pos, nodos, t = mejor_movimiento(tablero)
            total_nodos += nodos
            total_tiempo += t
        else:
            pos = random.choice(celdas_libres(tablero))

        tablero = hacer_movimiento(tablero, pos, turno)
        turno = 'O' if turno == 'X' else 'X'

    return ganador(tablero), total_nodos, total_tiempo


def ejecutar_100_simulaciones():
    """100 partidas Agente Minimax (X) vs oponente aleatorio (O)."""
    print("\n" + "═" * 60)
    print("  ACTIVIDAD 5 — 100 SIMULACIONES")
    print("  Agente Minimax (X) vs Oponente Aleatorio (O)")
    print("═" * 60)

    victorias = empates = derrotas = 0
    lista_nodos = []
    lista_tiempos = []

    for i in range(100):
        resultado, nodos, tiempo = _una_partida_simulada()
        lista_nodos.append(nodos)
        lista_tiempos.append(tiempo * 1000)
        if resultado == 'X':
            victorias += 1
        elif resultado == 'O':
            derrotas += 1
        else:
            empates += 1

    print(f"\n  {'Resultado':<25} {'Partidas':>8} {'Porcentaje':>12}")
    print("  " + "-" * 47)
    print(f"  {'Victorias del agente (X)':<25} {victorias:>8} {victorias:>11}%")
    print(f"  {'Empates':<25} {empates:>8} {empates:>11}%")
    print(f"  {'Derrotas del agente (O)':<25} {derrotas:>8} {derrotas:>11}%")
    print("  " + "-" * 47)
    print(f"  {'TOTAL':<25} {100:>8} {'100':>11}%")

    prom_nodos = sum(lista_nodos) / len(lista_nodos)
    print(f"\n  Nodos evaluados por el agente (por partida):")
    print(f"    Mínimo  : {min(lista_nodos):>10,}")
    print(f"    Máximo  : {max(lista_nodos):>10,}")
    print(f"    Promedio: {prom_nodos:>10,.1f}")

    prom_t = sum(lista_tiempos) / len(lista_tiempos)
    print(f"\n  Tiempo de decisión del agente (ms por partida):")
    print(f"    Mínimo  : {min(lista_tiempos):>10.3f} ms")
    print(f"    Máximo  : {max(lista_tiempos):>10.3f} ms")
    print(f"    Promedio: {prom_t:>10.3f} ms")

    print(f"\n  {'─'*47}")
    if derrotas == 0:
        print("  ✓ El agente Minimax NUNCA pierde (0 derrotas en 100 partidas).")
        print("    Confirma que el algoritmo garantiza juego óptimo.")
    else:
        print(f"  ⚠ El agente perdió {derrotas} partidas.")
    print(f"  {'─'*47}\n")

def minimax_sin_poda(tablero, es_maximizador):
    """Minimax puro SIN poda alfa-beta (solo para comparación)."""
    global _nodos_visitados
    _nodos_visitados += 1

    w = ganador(tablero)
    if w == 'X': return 1
    if w == 'O': return -1
    if not celdas_libres(tablero): return 0

    valores = [
        minimax_sin_poda(
            hacer_movimiento(tablero, p, 'X' if es_maximizador else 'O'),
            not es_maximizador
        )
        for p in celdas_libres(tablero)
    ]
    return max(valores) if es_maximizador else min(valores)


def comparacion_y_analisis():
    """
    Actividad 6:
      - Mide nodos visitados y tiempo con/sin poda alfa-beta.
      - Evalúa si el agente evita derrotas innecesarias.
      - Analiza ventajas y limitaciones del algoritmo Minimax.
    """
    print("\n" + "═" * 60)
    print("  ACTIVIDAD 6 — COMPARACIÓN Y ANÁLISIS")
    print("═" * 60)
    print("\n  6.1  Nodos visitados y tiempo: Minimax vs Minimax + poda α-β")
    print(f"\n  {'Escenario':<32} {'Sin poda':>10} {'Con poda':>10} {'Reducción':>10}")
    print("  " + "-" * 64)

    escenarios = [
        ("Tablero vacío (9 libres)",
         tablero_inicial()),
        ("1 mov: X en centro (pos 4)",
         hacer_movimiento(tablero_inicial(), 4, 'X')),
        ("3 movimientos: X:4, O:0, X:2",
         hacer_movimiento(
             hacer_movimiento(
                 hacer_movimiento(tablero_inicial(), 4, 'X'), 0, 'O'), 2, 'X')),
        ("5 movimientos: X:4,O:0,X:8,O:2,X:6",
         hacer_movimiento(
             hacer_movimiento(
                 hacer_movimiento(
                     hacer_movimiento(
                         hacer_movimiento(tablero_inicial(), 4, 'X'),
                         0, 'O'), 8, 'X'), 2, 'O'), 6, 'X')),
    ]

    for nombre, tab in escenarios:
        global _nodos_visitados

        t0 = time.perf_counter()
        _nodos_visitados = 0
        minimax_sin_poda(tab, True)
        n_sin = _nodos_visitados
        t_sin = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        _nodos_visitados = 0
        minimax(tab, True, -math.inf, math.inf)
        n_con = _nodos_visitados
        t_con = (time.perf_counter() - t0) * 1000

        reduccion = (1 - n_con / n_sin) * 100 if n_sin > 0 else 0
        print(f"  {nombre:<32} {n_sin:>10,} {n_con:>10,} {reduccion:>9.1f}%")
        print(f"  {'  Tiempo (ms)':<32} {t_sin:>10.2f} {t_con:>10.2f}")
        print()

    print("\n  6.2  ¿El agente evita derrotas innecesarias?")
    print("       Casos donde el agente debe ganar o bloquear al oponente:\n")

    casos = [
        (
            "X gana: tiene 0,4,6 → debe jugar en 3 o ganar diagonal",
            [('X', 0), ('O', 1), ('X', 4), ('O', 2), ('X', 6)],
            3,
            "ganar (columna izq: 0-3-6)"
        ),
        (
            "X bloquea: O tiene 0,1 → debe jugar en 2",
            [('X', 4), ('O', 0), ('X', 8), ('O', 1)],
            2,
            "bloquear (fila sup: 0-1-2)"
        ),
    ]

    todos_correctos = True
    for desc, movs, pos_esperada, tipo in casos:
        tablero = tablero_inicial()
        for jugador, pos in movs:
            tablero = hacer_movimiento(tablero, pos, jugador)
        mostrar_tablero(tablero)
        pos_ai, nodos, _ = mejor_movimiento(tablero)
        correcto = (pos_ai == pos_esperada)
        if not correcto:
            todos_correctos = False
        print(f"  Caso     : {desc}")
        print(f"  Acción   : el agente debe {tipo} jugando en posición {pos_esperada}")
        print(f"  Agente   : jugó en posición {pos_ai}  (nodos={nodos})")
        print(f"  {'  ✓ CORRECTO' if correcto else '  ✗ INCORRECTO'}\n")

    if todos_correctos:
        print("  → El agente evita TODAS las derrotas innecesarias. ✓\n")

    print("\n  6.3  Ventajas y limitaciones del algoritmo Minimax")
    print("  " + "─" * 56)

    ventajas = [
        "Garantiza juego óptimo: el agente nunca pierde.",
        "Con poda alfa-beta reduce nodos evaluados hasta ~97%.",
        "Completo: siempre encuentra la solución si existe.",
        "Determinista: misma situación → misma decisión.",
        "No requiere aprendizaje previo ni datos de entrenamiento.",
    ]
    limitaciones = [
        "Sin poda: complejidad O(b^m), crece exponencialmente.",
        "No escala a juegos complejos (ajedrez, Go) sin heurísticas.",
        "Requiere información completa del estado del juego.",
        "En espacios grandes, necesita límite de profundidad.",
        "La poda óptima depende del orden en que se evalúan ramas.",
    ]

    print("\n  VENTAJAS:")
    for v in ventajas:
        print(f"    ✓ {v}")
    print("\n  LIMITACIONES:")
    for l in limitaciones:
        print(f"    ✗ {l}")

    print("\n  CONCLUSIÓN:")
    print("  Minimax con poda alfa-beta es la solución óptima para Tic-Tac-Toe.")
    print("  El espacio de estados pequeño (~5,478 estados legales) permite")
    print("  exploración completa. La poda reduce los nodos evaluados de")
    print("  ~549,946 a ~18,297 en tablero vacío (reducción del 96.7%),")
    print("  manteniendo garantía de juego perfecto en todos los casos.")
    print("\n" + "═" * 60)

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════╗")
    print("║        PRÁCTICA 3 — AGENTE TIC-TAC-TOE                  ║")
    print("║        Algoritmo Minimax con Poda Alfa-Beta              ║")
    print("╚══════════════════════════════════════════════════════════╝")

    print("\n─── ACTIVIDAD 1: FORMULACIÓN DEL PROBLEMA ───────────────")
    print("  Espacio de estados : 3^9 = 19,683 configuraciones posibles")
    print("  Estados legales    : ~5,478 alcanzables")
    print("  Estados terminales : ~958 posiciones finales del juego")
    print("  Jugador MAX        : Agente (X) → maximiza utilidad")
    print("  Jugador MIN        : Oponente (O) → minimiza utilidad")
    print("  Función utilidad   : +1 gana X  |  0 empate  |  -1 gana O")
    print("  Percepción         : estado completo del tablero (3×3)")
    print("  Acciones           : colocar ficha en celda vacía (0-8)")

    while True:
        print("\n" + "─" * 55)
        print("  1. Jugar contra el agente (Humano vs IA)     [Act. 5]")
        print("  2. Agente vs oponente predefinido            [Act. 5]")
        print("  3. Ejecutar 100 simulaciones (IA vs Aleatorio)[Act. 5]")
        print("  4. Comparación y análisis del algoritmo       [Act. 6]")
        print("  5. Salir")
        print("─" * 55)
        opcion = input("  Elige una opción [1-5]: ").strip()

        if opcion == "1":
            jugar_vs_humano()
        elif opcion == "2":
            jugar_vs_predefinido()
        elif opcion == "3":
            ejecutar_100_simulaciones()
        elif opcion == "4":
            comparacion_y_analisis()
        elif opcion == "5":
            print("¡Hasta luego!")
            break
        else:
            print("  Opción no válida, elige entre 1 y 5.")
