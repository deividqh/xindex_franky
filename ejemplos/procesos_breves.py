"""Demostracion manual: ejecutar desde la raiz con python -m ejemplos.procesos_breves."""

import multiprocessing
import time

from XindeX.classXindeX import Over_Main


def tarea_cinco_segundos():
    """Espera cinco segundos. Ejemplo: seleccionar =>a o [a] en el menu."""
    time.sleep(5)


def tarea_ocho_segundos():
    """Espera ocho segundos. Ejemplo: seleccionar =>b o [b] en el menu."""
    time.sleep(8)


def main():
    """Abre la demostracion. Ejemplo: main(), desde el bloque protegido."""
    menu = Over_Main(b_mode_all=True)
    menu.addX(
        titulo="Procesos breves", padre=None,
        lst_items=[
            ("Tarea de cinco segundos", tarea_cinco_segundos),
            ("Tarea de ocho segundos", tarea_ocho_segundos),
        ],
    )
    print("Prueba =>a, =>b y list. Para detener: stop NOMBRE o stop PID.")
    print("Prueba [a] para modo demonio; stop solicita detener todos.")
    print("Las tareas acaban solas en 5 u 8 segundos. <<< sale del menu.")
    try:
        menu.mystyca(titulo="Procesos breves", head_datapush="Prueba de procesos", pad_x=5)
    finally:
        # La demostracion no deja trabajadores sin recoger al terminar.
        for proceso in menu.dicc_procesos.values():
            proceso.join(timeout=10)
            if proceso.is_alive():
                proceso.terminate()
                proceso.join(timeout=5)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
