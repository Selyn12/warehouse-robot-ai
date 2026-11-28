# Warehouse Robot AI
from collections import deque
import heapq
import time

# Etapa 1: Construcción del almacén

# Dimensiones del almacén
ROWS = 20
COLS = 20

# Crear el almacén original
def create_warehouse():

    grid = [[0 for col in range(COLS)] for row in range(ROWS)]

    # Estanterías principales
    for row in range(3, 17):
        for col in [3, 4, 7, 8, 11, 12, 15, 16]:
            grid[row][col] = 1

    return grid


# Almacén inicial
warehouse = create_warehouse()


# Restaurar el almacén original
def reset_warehouse():

    warehouse[:] = create_warehouse()

# Posiciones iniciales
robot = (0, 0)
pickup = (10, 5)
delivery = (19, 19)


# Función para mostrar el almacén
def show_warehouse(path=None):

    if path is None:
        path = []

    for row in range(ROWS):
        for col in range(COLS):

            position = (row, col)

            if position == robot:
                print("R", end=" ")

            elif position == pickup:
                print("P", end=" ")

            elif position == delivery:
                print("D", end=" ")

            elif warehouse[row][col] == 1:
                print("#", end=" ")

            elif position in path:
                print("*", end=" ")

            else:
                print(".", end=" ")

        print()


# Movimientos permitidos del robot
MOVEMENTS = [
    (-1, 0),  # Arriba
    (1, 0),   # Abajo
    (0, -1),  # Izquierda
    (0, 1)    # Derecha
]

# Verificar si una posición es válida
def is_valid(position):

    row, col = position

    if 0 <= row < ROWS and 0 <= col < COLS:
        if warehouse[row][col] == 0:
            return True

    return False

# Obtener las posiciones vecinas válidas
def get_neighbors(position):

    neighbors = []

    row, col = position

    for dr, dc in MOVEMENTS:

        new_position = (row + dr, col + dc)

        if is_valid(new_position):
            neighbors.append(new_position)

    return neighbors

# Algoritmo de búsqueda BFS
def bfs(start, goal):

    # Cola de posiciones pendientes por explorar
    queue = deque([start])

    # Posiciones visitadas
    visited = {start}

    # Diccionario para reconstruir la ruta
    parent = {start: None}

    # Posiciones exploradas
    explored = []

    while queue:

        # Obtener la primera posición de la cola
        current = queue.popleft()

        explored.append(current)

        # Verificar si llegamos al objetivo
        if current == goal:

            path = []

            while current is not None:
                path.append(current)
                current = parent[current]

            path.reverse()

            return path, explored

        # Explorar los movimientos válidos
        for neighbor in get_neighbors(current):

            if neighbor not in visited:

                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    # No existe una ruta hacia el objetivo
    return None, explored

# Heurística: distancia Manhattan
def manhattan(position, goal):

    return abs(position[0] - goal[0]) + abs(position[1] - goal[1])

# Algoritmo Greedy Best-First Search
def greedy(start, goal):

    queue = []
    heapq.heappush(queue, (manhattan(start, goal), start))

    visited = {start}
    parent = {start: None}
    explored = []

    while queue:

        priority, current = heapq.heappop(queue)

        explored.append(current)

        if current == goal:

            path = []

            while current is not None:
                path.append(current)
                current = parent[current]

            path.reverse()

            return path, explored

        for neighbor in get_neighbors(current):

            if neighbor not in visited:

                visited.add(neighbor)
                parent[neighbor] = current

                priority = manhattan(neighbor, goal)

                heapq.heappush(queue, (priority, neighbor))

    return None, explored

# Algoritmo de búsqueda A*
def astar(start, goal):

    queue = []
    heapq.heappush(queue, (manhattan(start, goal), start))

    # Costo acumulado
    g_cost = {start: 0}

    parent = {start: None}
    explored = []
    visited = set()

    while queue:

        priority, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        explored.append(current)

        if current == goal:

            path = []

            while current is not None:
                path.append(current)
                current = parent[current]

            path.reverse()

            return path, explored

        for neighbor in get_neighbors(current):

            new_cost = g_cost[current] + 1

            if neighbor not in g_cost or new_cost < g_cost[neighbor]:

                g_cost[neighbor] = new_cost
                parent[neighbor] = current

                priority = new_cost + manhattan(neighbor, goal)

                heapq.heappush(queue, (priority, neighbor))

    return None, explored

# Misión completa del robot
def transport_cargo(
    algorithm,
    start=robot,
    collected=False,
    pickup_position=pickup,
    delivery_position=delivery
):

    # Si ya recogió la mercancía, ir directamente al destino
    if collected:

        return algorithm(start, delivery_position)

    # Primera etapa: recoger la mercancía
    path_pickup, explored_pickup = algorithm(
        start, pickup_position
    )

    if path_pickup is None:
        return None, explored_pickup

    # Segunda etapa: entregar la mercancía
    path_delivery, explored_delivery = algorithm(
        pickup_position, delivery_position
    )

    if path_delivery is None:
        return None, explored_pickup + explored_delivery

    # Unir ambas rutas
    full_path = path_pickup + path_delivery[1:]

    # Unir los nodos explorados
    full_explored = explored_pickup + explored_delivery

    return full_path, full_explored

# Evaluar los tres algoritmos
if __name__ == "__main__":
    algorithms = {
        "BFS": bfs,
        "Greedy": greedy,
        "A*": astar
    }

    for name, algorithm in algorithms.items():

        start_time = time.perf_counter()

        path, explored = transport_cargo(algorithm)

        end_time = time.perf_counter()

        execution_time = (end_time - start_time) * 1000

        print("\nAlgoritmo:", name)

        if path is not None:

            print("Misión completada exitosamente")
            print("Ruta encontrada:", path)
            print("Movimientos necesarios:", len(path) - 1)
            print("Nodos explorados:", len(explored))
            print(f"Tiempo de ejecución: {execution_time:.4f} ms")

            print("\nRuta completa:\n")
            show_warehouse(path)

        else:

            print("No se pudo completar la misión.")