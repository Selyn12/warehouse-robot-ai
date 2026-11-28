import pygame
import time
import subprocess
import sys
import csv
import tkinter as tk

from tkinter import messagebox
from pathlib import Path

from main import ROWS, COLS, warehouse, robot, pickup, delivery
from main import bfs, greedy, astar, transport_cargo
from main import reset_warehouse
from benchmark import evaluate_scenario


# ============================================================
# 1. CONFIGURACIÓN DE PYGAME
# ============================================================

pygame.init()

WIDTH = 1000
HEIGHT = 780

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Warehouse Robot AI")

CELL_SIZE = 30
OFFSET_X = 30
OFFSET_Y = 50

clock = pygame.time.Clock()

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "experiment_results.csv"


# ============================================================
# 2. DISEÑO VISUAL
# ============================================================

BACKGROUND = (241, 245, 249)
WHITE = (255, 255, 255)
GRID = (226, 232, 240)
SHELF = (51, 65, 85)

ROBOT_COLOR = (37, 99, 235)
CARGO_COLOR = (245, 158, 11)
DELIVERY_COLOR = (16, 185, 129)
EXPLORED_COLOR = (254, 243, 199)
OBSTACLE_COLOR = (220, 70, 70)
PATH_COLOR = (147, 197, 253)

TEXT_COLOR = (30, 41, 59)
SECONDARY_TEXT = (100, 116, 139)
PANEL_COLOR = (255, 255, 255)
RESET_COLOR = (100, 85, 160)

font = pygame.font.SysFont("Segoe UI", 20)
title_font = pygame.font.SysFont("Segoe UI", 24, bold=True)
small_font = pygame.font.SysFont("Segoe UI", 16)
header_font = pygame.font.SysFont("Segoe UI", 26, bold=True)


# ============================================================
# 3. ALGORITMOS Y BOTONES
# ============================================================

algorithms = {
    "BFS": bfs,
    "Greedy": greedy,
    "A*": astar
}

# Botones de algoritmos
buttons = {
    "BFS": pygame.Rect(670, 100, 280, 45),
    "Greedy": pygame.Rect(670, 160, 280, 45),
    "A*": pygame.Rect(670, 220, 280, 45)
}

# Restaurar almacén
reset_button = pygame.Rect(670, 35, 280, 45)

# Botones de personalización
position_buttons = {
    "robot": pygame.Rect(30, 655, 190, 35),
    "pickup": pygame.Rect(235, 655, 190, 35),
    "delivery": pygame.Rect(440, 655, 190, 35)
}

position_labels = {
    "robot": "Mover robot",
    "pickup": "Mover mercancía",
    "delivery": "Mover destino"
}

# Botones experimentales
evaluate_button = pygame.Rect(30, 705, 240, 35)
charts_button = pygame.Rect(280, 705, 190, 35)
clear_button = pygame.Rect(480, 705, 150, 35)


# ============================================================
# 4. VARIABLES DE SIMULACIÓN
# ============================================================

selected_algorithm = None

path = None
explored = []

execution_time = 0
custom_obstacles = set()

replans = 0
total_movements = 0
mission_completed = False

# Posiciones personalizables
initial_robot = robot
pickup_position = pickup
delivery_position = delivery

edit_mode = None

# Estado del robot
robot_position = initial_robot
path_index = 0

carrying_cargo = False
cargo_collected = False

# Velocidad de movimiento
MOVE_DELAY = 150
last_move = pygame.time.get_ticks()

# Estado experimental
experiment_message = ""


# ============================================================
# 5. CONTROL DE LA MISIÓN
# ============================================================

def start_mission(name):

    global selected_algorithm, path, explored
    global robot_position, path_index
    global carrying_cargo, cargo_collected
    global execution_time, last_move
    global replans, total_movements, mission_completed

    selected_algorithm = name

    start_time = time.perf_counter()

    path, explored = transport_cargo(
        algorithms[name],
        start=initial_robot,
        pickup_position=pickup_position,
        delivery_position=delivery_position
    )

    execution_time = (
        time.perf_counter() - start_time
    ) * 1000

    robot_position = initial_robot
    path_index = 0

    carrying_cargo = False
    cargo_collected = False

    last_move = pygame.time.get_ticks()

    replans = 0
    total_movements = 0
    mission_completed = False


# Recalcular ruta desde la posición actual
def replan_mission():

    global path, explored, path_index
    global execution_time, last_move, replans

    if selected_algorithm is None or mission_completed:
        return

    start_time = time.perf_counter()

    path, new_explored = transport_cargo(
        algorithms[selected_algorithm],
        start=robot_position,
        collected=cargo_collected,
        pickup_position=pickup_position,
        delivery_position=delivery_position
    )

    execution_time += (
        time.perf_counter() - start_time
    ) * 1000

    explored = new_explored

    path_index = 0
    replans += 1

    last_move = pygame.time.get_ticks()


# Reiniciar misión
def reset_mission():

    global selected_algorithm, path, explored
    global robot_position, path_index
    global carrying_cargo, cargo_collected
    global execution_time
    global replans, total_movements, mission_completed

    selected_algorithm = None

    path = None
    explored = []

    execution_time = 0

    robot_position = initial_robot
    path_index = 0

    carrying_cargo = False
    cargo_collected = False

    replans = 0
    total_movements = 0
    mission_completed = False


# ============================================================
# 6. PERSONALIZACIÓN DEL ALMACÉN
# ============================================================

# Cambiar posición de un elemento
def move_element(mouse_position):

    global initial_robot, pickup_position
    global delivery_position, edit_mode

    x, y = mouse_position

    col = (x - OFFSET_X) // CELL_SIZE
    row = (y - OFFSET_Y) // CELL_SIZE

    if not (0 <= row < ROWS and 0 <= col < COLS):
        return

    position = (row, col)

    # Evitar obstáculos
    if warehouse[row][col] == 1:
        return

    # Evitar superposición de elementos
    if position in [
        initial_robot,
        pickup_position,
        delivery_position
    ]:
        return

    if edit_mode == "robot":

        initial_robot = position

    elif edit_mode == "pickup":

        pickup_position = position

    elif edit_mode == "delivery":

        delivery_position = position

    edit_mode = None

    reset_mission()


# Agregar o eliminar obstáculos
def edit_warehouse(mouse_position, mouse_button):

    x, y = mouse_position

    col = (x - OFFSET_X) // CELL_SIZE
    row = (y - OFFSET_Y) // CELL_SIZE

    if not (0 <= row < ROWS and 0 <= col < COLS):
        return

    position = (row, col)

    # Proteger posiciones importantes
    if position in [
        initial_robot,
        pickup_position,
        delivery_position,
        robot_position
    ]:
        return

    # Agregar obstáculo
    if mouse_button == 1 and warehouse[row][col] == 0:

        warehouse[row][col] = 1
        custom_obstacles.add(position)

        if mission_completed:
            reset_mission()
        else:
            replan_mission()

    # Eliminar obstáculo personalizado
    elif mouse_button == 3 and position in custom_obstacles:

        warehouse[row][col] = 0
        custom_obstacles.remove(position)

        if mission_completed:
            reset_mission()
        else:
            replan_mission()


# ============================================================
# 7. REPRESENTACIÓN GRÁFICA DEL ALMACÉN
# ============================================================

def draw_header():

    title = header_font.render(
        "Warehouse Robot AI",
        True,
        TEXT_COLOR
    )

    subtitle = small_font.render(
        "Navegación autónoma",
        True,
        SECONDARY_TEXT
    )

    screen.blit(title, (30, 5))
    screen.blit(subtitle, (310, 17))


def draw_panel():

    pygame.draw.rect(
        screen,
        PANEL_COLOR,
        (650, 20, 330, 750),
        border_radius=15
    )


def draw_warehouse():

    for row in range(ROWS):

        for col in range(COLS):

            x = OFFSET_X + col * CELL_SIZE
            y = OFFSET_Y + row * CELL_SIZE

            rect = pygame.Rect(
                x, y, CELL_SIZE, CELL_SIZE
            )

            if (row, col) in custom_obstacles:

                color = OBSTACLE_COLOR

            elif warehouse[row][col] == 1:

                color = SHELF

            else:

                color = WHITE

            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GRID, rect, 1)


# Dibujar nodos explorados
def draw_explored():

    for row, col in set(explored):

        if warehouse[row][col] == 1:
            continue

        x = OFFSET_X + col * CELL_SIZE
        y = OFFSET_Y + row * CELL_SIZE

        rect = pygame.Rect(
            x, y, CELL_SIZE, CELL_SIZE
        )

        pygame.draw.rect(
            screen, EXPLORED_COLOR, rect
        )

        pygame.draw.rect(
            screen, GRID, rect, 1
        )


# Dibujar ruta
def draw_path():

    if path is not None:

        for row, col in path:

            if warehouse[row][col] == 1:
                continue

            x = OFFSET_X + col * CELL_SIZE + CELL_SIZE // 2
            y = OFFSET_Y + row * CELL_SIZE + CELL_SIZE // 2

            pygame.draw.circle(
                screen,
                PATH_COLOR,
                (x, y),
                5
            )


# ============================================================
# 8. REPRESENTACIÓN GRÁFICA DE LOS ELEMENTOS
# ============================================================

def draw_robot():

    row, col = robot_position

    x = OFFSET_X + col * CELL_SIZE
    y = OFFSET_Y + row * CELL_SIZE

    # Cuerpo
    pygame.draw.rect(
        screen,
        ROBOT_COLOR,
        (x + 5, y + 5, 20, 20),
        border_radius=5
    )

    # Rueda izquierda
    pygame.draw.rect(
        screen,
        SHELF,
        (x + 2, y + 7, 4, 16),
        border_radius=2
    )

    # Rueda derecha
    pygame.draw.rect(
        screen,
        SHELF,
        (x + 24, y + 7, 4, 16),
        border_radius=2
    )

    # Sensores
    pygame.draw.circle(
        screen,
        WHITE,
        (x + 11, y + 10),
        2
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (x + 19, y + 10),
        2
    )

    # Mercancía transportada
    if carrying_cargo:

        pygame.draw.rect(
            screen,
            CARGO_COLOR,
            (x + 10, y + 14, 10, 9),
            border_radius=2
        )

        pygame.draw.line(
            screen,
            (255, 225, 160),
            (x + 15, y + 14),
            (x + 15, y + 22),
            2
        )


def draw_cargo():

    row, col = pickup_position

    x = OFFSET_X + col * CELL_SIZE
    y = OFFSET_Y + row * CELL_SIZE

    # Caja
    pygame.draw.rect(
        screen,
        CARGO_COLOR,
        (x + 5, y + 5, 20, 20),
        border_radius=3
    )

    # Cinta de embalaje
    pygame.draw.rect(
        screen,
        (255, 225, 160),
        (x + 12, y + 5, 6, 20)
    )

    # Contorno
    pygame.draw.rect(
        screen,
        (180, 110, 30),
        (x + 5, y + 5, 20, 20),
        width=1,
        border_radius=3
    )


def draw_delivery():

    row, col = delivery_position

    x = OFFSET_X + col * CELL_SIZE
    y = OFFSET_Y + row * CELL_SIZE

    pygame.draw.rect(
        screen,
        DELIVERY_COLOR,
        (x + 4, y + 4, 22, 22),
        border_radius=5
    )

    # Símbolo de verificación
    pygame.draw.lines(
        screen,
        WHITE,
        False,
        [
            (x + 9, y + 15),
            (x + 13, y + 19),
            (x + 21, y + 10)
        ],
        3
    )


# ============================================================
# 9. BOTONES DE LA INTERFAZ
# ============================================================

# Función general para dibujar botones
def draw_button(rect, label, base_color, active=False):

    mouse_position = pygame.mouse.get_pos()

    if active:

        color = ROBOT_COLOR

    elif rect.collidepoint(mouse_position):

        color = SECONDARY_TEXT

    else:

        color = base_color

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=8
    )

    text = small_font.render(
        label,
        True,
        WHITE
    )

    text_rect = text.get_rect(
        center=rect.center
    )

    screen.blit(text, text_rect)


def draw_buttons():

    for name, rect in buttons.items():

        draw_button(
            rect,
            name,
            SHELF,
            active=(name == selected_algorithm)
        )


def draw_reset_button():

    draw_button(
        reset_button,
        "Restaurar almacén",
        RESET_COLOR
    )


def draw_position_buttons():

    for name, rect in position_buttons.items():

        draw_button(
            rect,
            position_labels[name],
            SHELF,
            active=(name == edit_mode)
        )


# ============================================================
# 10. PANEL DE RESULTADOS
# ============================================================

def draw_results():

    pygame.draw.line(
        screen,
        GRID,
        (670, 285),
        (950, 285),
        2
    )

    title = title_font.render(
        "Resultados",
        True,
        TEXT_COLOR
    )

    screen.blit(title, (670, 300))

    # Sin algoritmo seleccionado
    if selected_algorithm is None:

        lines = [
            "Selecciona un algoritmo",
            "para iniciar la misión."
        ]

        status = "En espera"
        status_color = SECONDARY_TEXT

    # No existe ruta
    elif path is None:

        lines = [
            f"Algoritmo: {selected_algorithm}",
            "Movimientos previstos: —",
            f"Movimientos realizados: {total_movements}",
            f"Replanificaciones: {replans}",
            f"Nodos explorados: {len(explored)}",
            f"Tiempo: {execution_time:.4f} ms"
        ]

        status = "No existe una ruta"
        status_color = OBSTACLE_COLOR

    # Existe ruta
    else:

        if mission_completed:

            status = "Entrega completada"
            status_color = DELIVERY_COLOR

        elif carrying_cargo:

            status = "Transportando mercancía"
            status_color = CARGO_COLOR

        else:

            status = "Buscando mercancía"
            status_color = ROBOT_COLOR

        remaining_movements = len(path) - 1 - path_index

        expected_movements = (
            total_movements + remaining_movements
        )

        lines = [
            f"Algoritmo: {selected_algorithm}",
            f"Movimientos previstos: {expected_movements}",
            f"Movimientos realizados: {total_movements}",
            f"Replanificaciones: {replans}",
            f"Nodos explorados: {len(explored)}",
            f"Tiempo: {execution_time:.4f} ms"
        ]

    # Mostrar métricas
    for i, line in enumerate(lines):

        text = small_font.render(
            line,
            True,
            TEXT_COLOR
        )

        screen.blit(
            text,
            (670, 345 + i * 27)
        )

    # Estado de la misión
    status_label = small_font.render(
        "Estado de la misión",
        True,
        SECONDARY_TEXT
    )

    screen.blit(status_label, (670, 515))

    pygame.draw.circle(
        screen,
        status_color,
        (680, 550),
        6
    )

    status_text = small_font.render(
        status,
        True,
        TEXT_COLOR
    )

    screen.blit(status_text, (695, 539))


# ============================================================
# 11. LEYENDA E INSTRUCCIONES
# ============================================================

def draw_legend():

    pygame.draw.line(
        screen,
        GRID,
        (670, 575),
        (950, 575),
        2
    )

    title = font.render(
        "Leyenda",
        True,
        TEXT_COLOR
    )

    screen.blit(title, (670, 585))

    items = [
        (ROBOT_COLOR, "Robot"),
        (CARGO_COLOR, "Mercancía"),
        (DELIVERY_COLOR, "Destino"),
        (SHELF, "Estanterías"),
        (EXPLORED_COLOR, "Explorados"),
        (PATH_COLOR, "Ruta"),
        (OBSTACLE_COLOR, "Obstáculos")
    ]

    for i, (color, label) in enumerate(items):

        x = 670 + (i // 4) * 155
        y = 615 + (i % 4) * 25

        pygame.draw.rect(
            screen,
            color,
            (x, y, 18, 18),
            border_radius=3
        )

        text = small_font.render(
            label,
            True,
            TEXT_COLOR
        )

        screen.blit(text, (x + 23, y - 2))


def draw_instructions():

    if edit_mode is not None:

        message = (
            "Selecciona una casilla libre. "
            "Clic derecho para cancelar."
        )

        color = ROBOT_COLOR

    else:

        message = (
            "Clic izquierdo: agregar obstáculo | "
            "Clic derecho: eliminar"
        )

        color = SECONDARY_TEXT

    text = small_font.render(
        message,
        True,
        color
    )

    screen.blit(text, (30, 748))


# ============================================================
# 12. EVALUACIÓN EXPERIMENTAL
# ============================================================

# Contar escenarios guardados
def count_experiments():

    if not CSV_FILE.exists():
        return 0

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        scenarios = {
            row["scenario"]
            for row in reader
        }

    return len(scenarios)


# Evaluar configuración actual
def run_experiment():

    global experiment_message

    try:

        scenario_id, results = evaluate_scenario(
            initial_robot,
            pickup_position,
            delivery_position,
            custom_obstacles
        )

        experiment_message = (
            f"Experimentos guardados: {count_experiments()}"
        )

    except Exception as error:

        experiment_message = "Error al guardar experimento."
        print("Error:", error)
        return

    print("\n" + "=" * 50)
    print(f"ESCENARIO {scenario_id}")
    print("=" * 50)

    print(f"Obstáculos adicionales: {len(custom_obstacles)}")
    print(f"Posición inicial: {initial_robot}")
    print(f"Mercancía: {pickup_position}")
    print(f"Destino: {delivery_position}")

    for result in results:

        print("\nAlgoritmo:", result["algorithm"])
        print("Misión exitosa:", result["success"])
        print("Movimientos:", result["movements"])
        print("Nodos explorados:", result["explored"])
        print(f"Tiempo promedio: {result['mean_time']:.4f} ms")
        print(f"Desviación estándar: {result['std_time']:.4f} ms")


# Abrir resultados experimentales
def open_charts():

    global experiment_message

    try:

        if count_experiments() == 0:

            experiment_message = "Primero guarda un experimento."
            return

        subprocess.Popen([
            sys.executable,
            str(BASE_DIR / "results.py")
        ])

        experiment_message = (
            f"Experimentos guardados: {count_experiments()}"
        )

    except Exception as error:

        experiment_message = "Error al abrir resultados."
        print("Error:", error)


# Eliminar historial experimental
def clear_experiments():

    global experiment_message

    if not CSV_FILE.exists():

        experiment_message = "No hay experimentos guardados."
        return

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    try:

        confirm = messagebox.askyesno(
            "Borrar historial",
            "¿Deseas eliminar todos los experimentos guardados?\n\n"
            "Esta acción no se puede deshacer.",
            parent=root
        )

    finally:

        root.destroy()

    if confirm:

        try:

            CSV_FILE.unlink()

            experiment_message = "Experimentos guardados: 0"

            print("Historial experimental eliminado.")

        except OSError as error:

            experiment_message = "Error al borrar historial."
            print("Error:", error)


# Dibujar botones experimentales
def draw_experiment_panel():

    draw_button(
        evaluate_button,
        "Guardar experimento",
        DELIVERY_COLOR
    )

    draw_button(
        charts_button,
        "Ver resultados",
        ROBOT_COLOR
    )

    draw_button(
        clear_button,
        "Borrar historial",
        RESET_COLOR
    )

    # Separador del panel lateral
    pygame.draw.line(
        screen,
        GRID,
        (670, 715),
        (950, 715),
        2
    )

    message = small_font.render(
        experiment_message,
        True,
        SECONDARY_TEXT
    )

    screen.blit(message, (670, 735))


# Cargar contador al iniciar
try:

    experiment_message = (
        f"Experimentos guardados: {count_experiments()}"
    )

except Exception as error:

    experiment_message = "Error al leer historial."
    print("Error:", error)


# ============================================================
# 13. BUCLE PRINCIPAL
# ============================================================

running = True

while running:

    # --------------------------------------------------------
    # Procesar eventos
    # --------------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            # Guardar experimento
            if (
                event.button == 1
                and evaluate_button.collidepoint(event.pos)
            ):

                run_experiment()

            # Ver resultados
            elif (
                event.button == 1
                and charts_button.collidepoint(event.pos)
            ):

                open_charts()

            # Borrar historial
            elif (
                event.button == 1
                and clear_button.collidepoint(event.pos)
            ):

                clear_experiments()

            # Restaurar almacén
            elif (
                event.button == 1
                and reset_button.collidepoint(event.pos)
            ):

                reset_warehouse()
                custom_obstacles.clear()

                initial_robot = robot
                pickup_position = pickup
                delivery_position = delivery

                edit_mode = None

                reset_mission()

            # Seleccionar elemento para mover
            elif event.button == 1 and any(
                rect.collidepoint(event.pos)
                for rect in position_buttons.values()
            ):

                for name, rect in position_buttons.items():

                    if rect.collidepoint(event.pos):

                        edit_mode = name

                        reset_mission()

            # Seleccionar algoritmo
            elif event.button == 1 and any(
                rect.collidepoint(event.pos)
                for rect in buttons.values()
            ):

                for name, rect in buttons.items():

                    if rect.collidepoint(event.pos):

                        edit_mode = None

                        start_mission(name)

            # Mover elemento
            elif edit_mode is not None:

                if event.button == 1:

                    move_element(event.pos)

                elif event.button == 3:

                    edit_mode = None

            # Agregar o eliminar obstáculos
            else:

                edit_warehouse(
                    event.pos,
                    event.button
                )

    # --------------------------------------------------------
    # Actualizar posición del robot
    # --------------------------------------------------------

    current_time = pygame.time.get_ticks()

    if path is not None:

        if current_time - last_move >= MOVE_DELAY:

            if path_index < len(path) - 1:

                path_index += 1

                robot_position = path[path_index]

                total_movements += 1

                last_move = current_time

                # Recoger mercancía
                if (
                    robot_position == pickup_position
                    and not cargo_collected
                ):

                    carrying_cargo = True
                    cargo_collected = True

                # Entregar mercancía
                if (
                    robot_position == delivery_position
                    and carrying_cargo
                ):

                    carrying_cargo = False
                    mission_completed = True

    # --------------------------------------------------------
    # Dibujar interfaz
    # --------------------------------------------------------

    screen.fill(BACKGROUND)

    draw_panel()
    draw_header()

    draw_warehouse()
    draw_explored()
    draw_path()

    draw_buttons()
    draw_reset_button()
    draw_position_buttons()

    draw_results()
    draw_legend()
    draw_instructions()

    draw_experiment_panel()

    # Dibujar destino
    draw_delivery()

    # Dibujar mercancía
    if not cargo_collected:

        draw_cargo()

    # Dibujar robot
    draw_robot()

    pygame.display.flip()

    clock.tick(60)


# Cerrar Pygame
pygame.quit()