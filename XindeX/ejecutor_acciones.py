"""Ejecucion directa de una accion con la politica actual de errores."""

import traceback


class EjecutorAcciones:
    """Ejecuta funciones sin parametros, sin conocer el menu ni su navegacion.

    No conserva estado ni decide si una opcion esta permitida. El coordinador
    le entrega la funcion y los nombres que se usaran en los avisos.

    Ejemplo, con saludar definida o importada por la aplicacion:
        ejecutor = EjecutorAcciones()
        ejecutor.ejecutar(saludar, opcion='Saludar', titulo_menu='Principal')
    """

    def ejecutar(self, funcion, opcion: str, titulo_menu: str):
        """Llama una vez a la accion y mantiene el tratamiento de Over_Main.

        None no ejecuta nada. El valor devuelto por la funcion se descarta y
        este metodo devuelve None. Un Exception muestra el contexto en stdout
        y su traceback completo en stderr. Ctrl+C cancela solo la accion.
        Solo captura KeyboardInterrupt y Exception; SystemExit y las otras
        excepciones fuera de esas categorias se propagan.
        Los errores al mostrar avisos o el traceback tambien se propagan.

        Ejemplo:
            ejecutor.ejecutar(calcular, opcion='Calcular', titulo_menu='Ciencias')
            ejecutor.ejecutar(None, opcion='Pendiente', titulo_menu='Ciencias')
        """
        if funcion is None:
            return None
        try:
            funcion()
        except KeyboardInterrupt:
            print('\nOperacion cancelada.')
        except Exception:
            print(f'\nError al ejecutar {opcion!r} en el menu {titulo_menu!r}.', flush=True)
            traceback.print_exc()
