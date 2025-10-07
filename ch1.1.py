import heapq
import time
import os
import random
import threading

# Emojis y costos por terreno
EMOJIS = {0: "⬜", 1: "🏢", 2: "🌊", 3: "⏳"}  # Tipos de terreno
COSTOS = {0: 1, 2: 3}  # Costos de movimiento (🏢 y ⏳ intransitables)

# Función para imprimir el mapa
def imprimir_mapa(mapa, inicio=None, destino=None, ruta=None, visitados=None):
    for fila_mapa in range(len(mapa)):
        fila_str = ""
        for col_mapa in range(len(mapa[0])):
            posicion = (fila_mapa, col_mapa)
            if inicio and posicion == inicio:
                fila_str += "🟩"
            elif destino and posicion == destino:
                fila_str += "🟥"
            elif mapa[fila_mapa][col_mapa] == 1:
                fila_str += "🏢"
            elif mapa[fila_mapa][col_mapa] == 2:
                fila_str += "🌊"
            elif mapa[fila_mapa][col_mapa] == 3:
                fila_str += "⏳"
            elif ruta and posicion in ruta:
                fila_str += "⭐"
            elif visitados and posicion in visitados:
                fila_str += "✨"
            else:
                fila_str += "⬜"
        print(fila_str)
    print()

# Heurística: distancia Manhattan
def heuristica_manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# Función A* con animación
def a_estrella_animado(mapa, inicio, destino):
    frontera = [(0, 0, inicio)]
    g_costos = {inicio: 0}
    padre = {inicio: None}
    visitados = set()

    while frontera:
        f_actual, g_actual, nodo_actual = heapq.heappop(frontera)
        if nodo_actual in visitados:
            continue
        visitados.add(nodo_actual)

        os.system("cls" if os.name == "nt" else "clear")
        imprimir_mapa(mapa, inicio, destino, visitados=visitados)
        time.sleep(0.05)

        if nodo_actual == destino:
            ruta_final = []
            nodo = nodo_actual
            while nodo:
                ruta_final.append(nodo)
                nodo = padre[nodo]
            ruta_final.reverse()

            for paso in ruta_final:
                os.system("cls" if os.name == "nt" else "clear")
                imprimir_mapa(mapa, inicio, destino, ruta=ruta_final[:ruta_final.index(paso)+1], visitados=visitados)
                time.sleep(0.2)
            return ruta_final

        fila, col = nodo_actual
        for delta_fila, delta_col in [(-1,0),(1,0),(0,-1),(0,1)]:
            vecino = (fila + delta_fila, col + delta_col)
            fila_v, col_v = vecino
            if 0 <= fila_v < len(mapa) and 0 <= col_v < len(mapa[0]):
                tipo_terreno = mapa[fila_v][col_v]
                if tipo_terreno not in (1, 3):  # edificios y temporales bloquean
                    g_vecino = g_actual + COSTOS.get(tipo_terreno, 1)
                    h_vecino = heuristica_manhattan(vecino, destino)
                    f_vecino = g_vecino + h_vecino
                    if vecino not in g_costos or g_vecino < g_costos[vecino]:
                        g_costos[vecino] = g_vecino
                        padre[vecino] = nodo_actual
                        heapq.heappush(frontera, (f_vecino, g_vecino, vecino))
    return None

# Generar obstáculos aleatorios
def generar_obstaculos_random(mapa, inicio, destino, num_fijos=15, num_temporales=8):
    filas = len(mapa)
    columnas = len(mapa[0])
    for _ in range(num_fijos):
        x, y = random.randint(0, filas-1), random.randint(0, columnas-1)
        if (x, y) not in [inicio, destino]:
            mapa[x][y] = 1
    for _ in range(num_temporales):
        x, y = random.randint(0, filas-1), random.randint(0, columnas-1)
        if (x, y) not in [inicio, destino] and mapa[x][y] == 0:
            mapa[x][y] = 3

# Desbloquear temporales con recalculo
def desbloquear_temporales(mapa, inicio, destino, delay=10):
    def tarea():
        time.sleep(delay)
        cambios = False
        for i in range(len(mapa)):
            for j in range(len(mapa[0])):
                if mapa[i][j] == 3:
                    mapa[i][j] = 0
                    cambios = True
        if cambios:
            os.system("cls" if os.name == "nt" else "clear")
            print("⏳ -> ✅ Los bloques temporales ahora son transitables.\n")
            imprimir_mapa(mapa, inicio, destino)
            recalcular_y_editar(mapa, inicio, destino)
    threading.Thread(target=tarea, daemon=True).start()

# Función que recalcula ruta y pregunta al usuario qué hacer
def recalcular_y_editar(mapa, inicio, destino):
    while True:
        ruta = a_estrella_animado(mapa, inicio, destino)
        if ruta:
            print("Ruta recalculada:")
            imprimir_mapa(mapa, inicio, destino, ruta)
        else:
            print("No hay ruta posible con el mapa actual.")
        accion = input("¿Quieres (a)gregar, (q)uitar un obstáculo o (s)alir? ").lower()
        if accion == "s":
            break
        elif accion in ("a", "q"):
            try:
                fila = int(input(f"Fila (0-{len(mapa)-1}): "))
                col = int(input(f"Columna (0-{len(mapa[0])-1}): "))
                if 0 <= fila < len(mapa) and 0 <= col < len(mapa[0]):
                    if accion == "a":
                        print("Tipos de obstáculos: 1: 🏢 Edificio, 2: 🌊 Agua, 3: ⏳ Bloque temporal")
                        while True:
                            try:
                                tipo = int(input("Tipo de obstáculo: "))
                                if tipo in (1,2,3):
                                    mapa[fila][col] = tipo
                                    break
                                else:
                                    print("Tipo inválido, elige 1, 2 o 3.")
                            except:
                                print("Entrada inválida, ingresa un número.")
                    elif accion == "q":
                        mapa[fila][col] = 0
                    os.system("cls" if os.name == "nt" else "clear")
                    imprimir_mapa(mapa, inicio, destino)
                else:
                    print("Coordenada fuera del mapa.")
            except:
                print("Entrada inválida.")
        else:
            print("Opción inválida.")

# Menú principal
def menu():
    while True:
        try:
            filas = int(input("Número de filas del mapa: "))
            columnas = int(input("Número de columnas del mapa: "))
            if filas > 0 and columnas > 0:
                break
            else:
                print("Los valores deben ser positivos.")
        except:
            print("Entrada inválida. Usa números enteros.")

    mapa = [[0 for _ in range(columnas)] for _ in range(filas)]

    def pedir_coordenada(mensaje):
        while True:
            try:
                fila = int(input(f"{mensaje} fila (0-{filas-1}): "))
                col = int(input(f"{mensaje} columna (0-{columnas-1}): "))
                if 0 <= fila < filas and 0 <= col < columnas:
                    return (fila, col)
                else:
                    print("Coordenada inválida.")
            except:
                print("Entrada inválida.")

    inicio = pedir_coordenada("Inicio")
    destino = pedir_coordenada("Destino")

    generar_obstaculos_random(mapa, inicio, destino, num_fijos=15, num_temporales=8)
    print("Mapa inicial con obstáculos aleatorios:")
    imprimir_mapa(mapa, inicio, destino)

    ruta = a_estrella_animado(mapa, inicio, destino)
    if ruta:
        print("Ruta final encontrada:")
        imprimir_mapa(mapa, inicio, destino, ruta)
    else:
        print("No hay ruta posible entre inicio y destino.")

    desbloquear_temporales(mapa, inicio, destino)

    recalcular_y_editar(mapa, inicio, destino)

if __name__ == "__main__":
    menu()
