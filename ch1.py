import heapq
import time
import os
import random

# Emojis y costos por terreno
EMOJIS = {0: "⬜", 1: "🏢", 2: "🌊", 3: "⏳", 11: "🧱"}  # Tipos de terreno
COSTOS = {0: 1, 2: 3, 3: 1}  # Costos de movimiento (🏢 intransitable)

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
            elif ruta and posicion in ruta:
                fila_str += "⭐"
            elif visitados and posicion in visitados:
                fila_str += "✨"
            else:
                fila_str += EMOJIS.get(mapa[fila_mapa][col_mapa], "⬜")
        print(fila_str)
    print()

# Heurística Manhattan
def heuristica_manhattan(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

# Función A* animada
def a_estrella_animado(mapa, inicio, destino):
    frontera = [(0, 0, inicio)]
    g_costos = {inicio: 0}
    padre = {inicio: None}
    visitados = set()
    ruta_encontrada = None

    while frontera:
        f_actual, g_actual, nodo_actual = heapq.heappop(frontera)
        if nodo_actual in visitados:
            continue
        visitados.add(nodo_actual)

        os.system("cls" if os.name == "nt" else "clear")
        imprimir_mapa(mapa, inicio, destino, visitados=visitados)
        time.sleep(0.02)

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
                time.sleep(0.05)

            ruta_encontrada = ruta_final
            break

        fila, col = nodo_actual
        for delta_fila, delta_col in [(-1,0),(1,0),(0,-1),(0,1)]:
            vecino = (fila + delta_fila, col + delta_col)
            fila_v, col_v = vecino
            if 0<=fila_v<len(mapa) and 0<=col_v<len(mapa[0]):
                tipo = mapa[fila_v][col_v]
                if tipo != 1 and tipo != 11:  # edificios y paredes intransitables
                    g_vecino = g_actual + COSTOS.get(tipo,1)
                    h_vecino = heuristica_manhattan(vecino, destino)
                    f_vecino = g_vecino + h_vecino
                    if vecino not in g_costos or g_vecino < g_costos[vecino]:
                        g_costos[vecino] = g_vecino
                        padre[vecino] = nodo_actual
                        heapq.heappush(frontera,(f_vecino,g_vecino,vecino))
    return ruta_encontrada

# Función para pedir coordenadas válidas
def pedir_coordenada(mapa, mensaje):
    filas = len(mapa)
    columnas = len(mapa[0])
    while True:
        try:
            fila = int(input(f"{mensaje} fila (0-{filas-1}): "))
            col = int(input(f"{mensaje} columna (0-{columnas-1}): "))
            if 0<=fila<filas and 0<=col<columnas and mapa[fila][col]==0:
                return (fila,col)
            else:
                print("Coordenada inválida o ya ocupada.")
        except:
            print("Entrada inválida.")

# Función para agregar obstáculos aleatorios iniciales
def agregar_obstaculos_aleatorios(mapa, inicio, destino):
    filas = len(mapa)
    columnas = len(mapa[0])
    while True:
        try:
            cantidad = int(input("¿Cuántos obstáculos (🏢 y 🌊) quieres agregar inicialmente? "))
            if cantidad >= 0:
                break
            else:
                print("Debe ser un número positivo.")
        except:
            print("Entrada inválida.")
    for _ in range(cantidad):
        while True:
            f = random.randint(0, filas-1)
            c = random.randint(0, columnas-1)
            if (f,c)!=inicio and (f,c)!=destino and mapa[f][c]==0:
                tipo = random.choice([1,2])
                mapa[f][c] = tipo
                break

# Función para agregar o quitar obstáculos manualmente
def modificar_obstaculos(mapa, inicio, destino):
    while True:
        accion = input("¿Quieres (a)gregar 🧱, (q)uitar un obstáculo o (s)alir?: ").lower()
        if accion == "s":
            return False
        elif accion == "a":
            while True:
                try:
                    f = int(input(f"Fila (0-{len(mapa)-1}): "))
                    c = int(input(f"Columna (0-{len(mapa[0])-1}): "))
                    if (f,c)==inicio or (f,c)==destino:
                        print("No se puede agregar sobre inicio o destino.")
                        continue
                    if mapa[f][c]!=0:
                        print("Ya hay un obstáculo en esa posición.")
                        continue
                    mapa[f][c] = 11
                    break
                except:
                    print("Entrada inválida.")
            return True
        elif accion == "q":
            while True:
                tipo = input("¿Qué obstáculo deseas quitar? (1: 🏢, 2: 🌊, 11: 🧱): ")
                if tipo in ("1","2","11"):
                    tipo=int(tipo)
                    break
                else:
                    print("Tipo inválido.")
            while True:
                try:
                    f = int(input(f"Fila del obstáculo a quitar (0-{len(mapa)-1}): "))
                    c = int(input(f"Columna del obstáculo a quitar (0-{len(mapa[0])-1}): "))
                    if (f,c)==inicio or (f,c)==destino:
                        print("No se puede quitar inicio o destino.")
                        continue
                    if 0<=f<len(mapa) and 0<=c<len(mapa[0]):
                        if mapa[f][c]!=tipo:
                            print("En esa posición no hay ese tipo de obstáculo.")
                            continue
                        mapa[f][c]=0
                        break
                    else:
                        print("Coordenada fuera del mapa.")
                except:
                    print("Entrada inválida.")
            return True
        else:
            print("Opción inválida.")

# Menú principal
def menu():
    while True:
        try:
            filas = int(input("Número de filas del mapa: "))
            columnas = int(input("Número de columnas del mapa: "))
            if filas>0 and columnas>0:
                break
            else:
                print("Los valores deben ser positivos.")
        except:
            print("Entrada inválida.")

    mapa = [[0 for _ in range(columnas)] for _ in range(filas)]
    inicio = pedir_coordenada(mapa,"Inicio")
    destino = pedir_coordenada(mapa,"Destino")

    agregar_obstaculos_aleatorios(mapa,inicio,destino)

    while True:
        os.system("cls" if os.name=="nt" else "clear")
        imprimir_mapa(mapa,inicio,destino)

        ruta = a_estrella_animado(mapa,inicio,destino)
        if ruta:
            print("Ruta final encontrada:")
            imprimir_mapa(mapa,inicio,destino,ruta)
        else:
            print("No hay ruta posible actualmente.")

        # Preguntar al usuario si desea modificar obstáculos
        if not modificar_obstaculos(mapa,inicio,destino):
            break

if __name__=="__main__":
    menu()
