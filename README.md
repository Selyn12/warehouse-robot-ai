# Warehouse Robot AI

Simulador interactivo de navegación autónoma de un robot
en un almacén, utilizando los algoritmos de búsqueda BFS,
Greedy Best-First Search y A*.

## Requisitos

- Python 3
- pip
- Tkinter

## Instalación

Descargar el repositorio, abrir una terminal dentro de la
carpeta del proyecto e instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

## Ejecución

Para iniciar el simulador:

```bash
python simulation.py
```

## Instrucciones de uso

- Seleccionar BFS, Greedy o A* para iniciar la navegación.
- Clic izquierdo para agregar obstáculos.
- Clic derecho para eliminar obstáculos personalizados.
- Utilizar los botones de movimiento para modificar las
  posiciones del robot, la mercancía y el destino.
- Presionar "Guardar experimento" para evaluar los tres
  algoritmos bajo la configuración actual del almacén.
- Presionar "Ver resultados" para visualizar el dashboard
  comparativo.
- Presionar "Borrar historial" para eliminar los experimentos
  guardados.
- Presionar "Restaurar almacén" para recuperar la
  configuración original.

## Interfaz del simulador

![Simulador](images/simulation.png)

## Dashboard de resultados

![Dashboard](images/dashboard.png)

---
