import time
import statistics
import csv
import json
from pathlib import Path

from main import bfs, greedy, astar
from main import transport_cargo

# Algoritmos disponibles
algorithms = {
    "BFS": bfs,
    "Greedy": greedy,
    "A*": astar
}

# Configuración experimental
REPETITIONS = 100

CSV_FILE = Path(__file__).resolve().parent / "experiment_results.csv"

FIELDS = [
    "scenario",
    "algorithm",
    "obstacle_count",
    "obstacles",
    "robot",
    "pickup",
    "delivery",
    "success",
    "movements",
    "explored",
    "mean_time",
    "std_time",
    "repetitions"
]


# Obtener el identificador del siguiente escenario
def get_next_scenario():

    if not CSV_FILE.exists():
        return 1

    with open(CSV_FILE, "r", encoding="utf-8", newline="") as file:

        reader = csv.DictReader(file)

        scenarios = [
            int(row["scenario"])
            for row in reader
        ]

    return max(scenarios, default=0) + 1


# Evaluar un algoritmo
def evaluate_algorithm(
    algorithm,
    initial_robot,
    pickup_position,
    delivery_position
):

    execution_times = []

    for _ in range(REPETITIONS):

        start_time = time.perf_counter()

        path, explored = transport_cargo(
            algorithm,
            start=initial_robot,
            pickup_position=pickup_position,
            delivery_position=delivery_position
        )

        end_time = time.perf_counter()

        execution_times.append(
            (end_time - start_time) * 1000
        )

    return {
        "success": path is not None,
        "movements": len(path) - 1 if path is not None else None,
        "explored": len(explored),
        "mean_time": statistics.mean(execution_times),
        "std_time": statistics.stdev(execution_times)
    }


# Evaluar la configuración actual del almacén
def evaluate_scenario(
    initial_robot,
    pickup_position,
    delivery_position,
    custom_obstacles
):

    scenario_id = get_next_scenario()

    results = []

    for name, algorithm in algorithms.items():

        metrics = evaluate_algorithm(
            algorithm,
            initial_robot,
            pickup_position,
            delivery_position
        )

        results.append({
            "scenario": scenario_id,
            "algorithm": name,
            "obstacle_count": len(custom_obstacles),
            "obstacles": json.dumps(sorted(custom_obstacles)),
            "robot": json.dumps(initial_robot),
            "pickup": json.dumps(pickup_position),
            "delivery": json.dumps(delivery_position),
            **metrics,
            "repetitions": REPETITIONS
        })

    save_results(results)

    return scenario_id, results


# Guardar los resultados en CSV
def save_results(results):

    write_header = (
        not CSV_FILE.exists()
        or CSV_FILE.stat().st_size == 0
    )

    with open(
        CSV_FILE,
        "a",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDS
        )

        if write_header:
            writer.writeheader()

        writer.writerows(results)