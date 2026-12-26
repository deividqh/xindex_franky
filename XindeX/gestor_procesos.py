"""Gestion de procesos sin entrada por teclado ni presentacion de terminal."""

import multiprocessing
from typing import Any


class GestorProcesos:
    """Conserva el registro y las operaciones de procesos de un solo menu.

    Ejemplo, dentro del bloque de arranque y con tarea definida en un modulo:
        gestor = GestorProcesos()
        proceso = gestor.lanzar(tarea, False, 5)
        estados = gestor.listar()
        resultado = gestor.detener(proceso.pid)

    Los procesos terminados permanecen registrados, como en la API original.
    """

    def __init__(self) -> None:
        """Crea un registro independiente. Ejemplo: gestor = GestorProcesos()."""
        self.procesos: dict[str, Any] = {}

    def lanzar(self, proceso, demonio: bool = False, *args, **kwargs):
        """Arranca el callable original y devuelve su Process.

        proceso: funcion de trabajo, conservada como target sin envoltorios.
        demonio: flag daemon de multiprocessing.
        args y kwargs: argumentos de la funcion de trabajo.
        Devuelve None si ya hay un proceso vivo con el mismo nombre.
        Los errores de arranque se propagan para que el llamador los gestione.

        Ejemplo:
            p = gestor.lanzar(tarea, False, 5, mensaje="prueba")
        """
        nombre = proceso.__name__
        anterior = self.procesos.get(nombre)
        if anterior is not None and anterior.is_alive():
            return None
        nuevo = multiprocessing.Process(
            target=proceso, daemon=demonio, args=args or (), kwargs=kwargs or {}
        )
        nuevo.start()
        self.procesos[nombre] = nuevo
        return nuevo

    def listar(self) -> list[dict[str, Any]]:
        """Devuelve nombre, PID, flag demonio y estado vivo de cada registrado.

        No imprime ni elimina los procesos terminados.
        Ejemplo: estados = gestor.listar().
        """
        return [
            {
                "nombre": nombre,
                "pid": proceso.pid,
                "demonio": proceso.daemon,
                "vivo": proceso.is_alive(),
            }
            for nombre, proceso in self.procesos.items()
        ]

    def detener(self, identificador: str | int) -> dict[str, Any]:
        """Detiene y espera un proceso identificado por nombre o PID.

        Devuelve un registro con estado detenido, terminado o ausente.
        No borra la entrada del registro ni solicita confirmacion.

        Ejemplos:
            resultado = gestor.detener(identificador="tarea")
            resultado = gestor.detener(identificador=1234)
        """
        nombre = identificador
        if str(identificador).isdigit():
            nombre = next(
                (clave for clave, proceso in self.procesos.items()
                 if proceso.pid == int(identificador)),
                None,
            )
        proceso = self.procesos.get(nombre)
        if proceso is None:
            return {"estado": "ausente", "nombre": identificador, "pid": None}
        if not proceso.is_alive():
            return {"estado": "terminado", "nombre": nombre, "pid": proceso.pid}
        proceso.terminate()
        proceso.join()
        return {"estado": "detenido", "nombre": nombre, "pid": proceso.pid}
