import multiprocessing
import os
from pathlib import Path
from typing import Any

from .classXindeX import Over_Main
from .prep_menu import ErrorMenu, Preparador_Menu


class Many_Menus:
    """
    Gestiona secciones independientes mediante composicion de Over_Main.

    Cada seccion dispone de su propio objeto Over_Main. Un menu puede abrir
    otros desde cualquiera de sus niveles; al regresar se restaura el
    contexto anterior. La primera seccion del TXT es el menu principal.

    Ejemplo de creacion y arranque, desde la carpeta del proyecto:
        from XindeX.many_menus import Many_Menus
        import funciones_over_main as ACCIONES

        if __name__ == "__main__":
            gestor = Many_Menus(
                tipo_index="a",
                b_mode_all=True,
                b_loop=True,
                pad_x=5,
            )
            gestor.ejecutar_menu(
                archivo_menu="menu_interactivo.txt",
                acciones=ACCIONES,
            )

    Para consultar sin abrir la interfaz:
        gestor = Many_Menus(tipo_index="a", b_mode_all=True, b_loop=True, pad_x=5)
        gestor.cargar_menus(archivo_menu="menu_interactivo.txt", acciones=ACCIONES)
        padres = gestor.get_padres(nombre="IA", todos=True)
        # Resultado con el archivo de ejemplo: ["Ciencias", "Asignaturas"].

    Los ejemplos de los metodos usan este gestor y el modulo ACCIONES.
    Las funciones que empiezan por _ son auxiliares internos.
    """

    def __init__(
        self,
        tipo_index: str = "a",
        b_mode_all: bool = True,
        b_loop: bool = True,
        pad_x: int = 5,
    ) -> None:
        """
        Inicializa un gestor vacio y la configuracion comun de sus menus.

        Parametros:
            tipo_index: formato de indices, por ejemplo "a", "A" o "1".
            b_mode_all: True permite ejecutar tambien opciones que tienen hijos.
            b_loop: True mantiene cada menu abierto hasta introducir <<<.
            pad_x: espacio horizontal empleado al mostrar los menus.

        Ejemplo (se invoca al construir la clase, sin llamar a __init__ directamente):
            gestor = Many_Menus(
                tipo_index="a", b_mode_all=True, b_loop=True, pad_x=5
            )
        """
        self.configuracion = {"tipo_index": tipo_index, "b_mode_all": b_mode_all, "b_loop": b_loop, }
        self.pad_x = pad_x
        
        self.menus: dict[str, Over_Main] = {}

        self.padres: dict[str, list[str]] = {}
        self.relaciones: list[dict[str, Any]] = []
        self.principal: str | None = None
        self.ruta_actual: list[str] = []
        self.avisos: list[str] = []
        self.ruta_menu: Path | None = None
        self.acciones: Any = None

    @property
    def menu_actual(self) -> str | None:
        """
        Devuelve el nombre de la seccion activa o None fuera de la navegacion.

        Es una propiedad: se consulta sin parentesis y no recibe parametros.

        Ejemplo, dentro de una accion o durante la navegacion:
            nombre_actual = gestor.menu_actual
            # Por ejemplo, "Ciencias" si esa seccion esta abierta.
        """
        return self.ruta_actual[-1] if self.ruta_actual else None

    def cargar_menus( self, archivo_menu: str | Path, acciones: Any = None ) -> dict[str, Over_Main]:
        """
        Prepara el TXT, asocia acciones y registra un Over_Main por seccion.

        Parametros:
            archivo_menu: ruta str o Path del documento UTF-8.
            acciones: modulo con las funciones; None si no se proporciona uno.

        Devuelve el diccionario seccion -> Over_Main, sin abrir la interfaz.
        Las acciones ausentes se avisan y quedan como None. Los errores del
        documento, los ciclos o un fallo de construccion generan ErrorMenu.
        No permite recargar mientras haya un menu activo.

        Ejemplo:
            registrados = gestor.cargar_menus( archivo_menu="menu_interactivo.txt", acciones=ACCIONES )
            principal   = registrados[gestor.principal]
        """
        if self.ruta_actual:
            raise ErrorMenu("No se pueden recargar los menus durante su ejecucion.")
        preparador = Preparador_Menu(archivo_menu)
        secciones = preparador.cargar()
        self.ruta_menu = preparador.ruta_menu
        self.acciones = acciones
        self.avisos = list(preparador.avisos)
        self.menus = {}
        self.principal = next(iter(secciones))
        self.padres = {nombre: [] for nombre in secciones}
        self.relaciones = []
        nombres = {nombre.casefold(): nombre for nombre in secciones}
        definiciones: dict[str, list[dict[str, Any]]] = {}

        # Se resuelven las referencias y se validan los ciclos antes del primer addX().
        for nombre, seccion in secciones.items():
            definiciones[nombre] = []
            for nivel in seccion["niveles"]:
                items = [
                    (titulo, self._resolver_accion(accion, acciones, nombres, nombre, nivel["titulo"], titulo, linea),)
                    for (titulo, accion), linea in zip(nivel["lst_items"], nivel["lineas"])
                ]
                if not items:
                    items = [(
                        f"AVISO: Seccion [{nombre}] sin contenido "
                        f"({self.ruta_menu.name}, linea {seccion['linea']})",
                        None,
                    )]
                definiciones[nombre].append({
                    "titulo": nivel["titulo"],
                    "padre": nivel["padre"],
                    "ipadre": nivel["ipadre"],
                    "lst_items": items,
                })

        self._validar_relaciones(secciones)
        menus = {}
        for nombre, niveles in definiciones.items():
            menu = Over_Main(**self.configuracion)
            for nivel in niveles:
                if not menu.addX(**nivel):
                    raise ErrorMenu(
                        f"Archivo: {self.ruta_menu}\n"
                        f"XindeX no pudo crear el nivel {nivel['titulo']!r} de [{nombre}]."
                    )
            menus[nombre] = menu
        self.menus = menus
        self._mostrar_avisos()
        return self.menus

    def _resolver_accion(
        self,
        accion: str | None,
        acciones: Any,
        nombres: dict[str, str],
        origen: str,
        nivel: str,
        opcion: str,
        linea: int,
    ) -> Any:
        """
        Asocia un nombre con una funcion, un abridor de seccion o None.

        Parametros:
            accion: nombre de funcion, referencia como "[IA]" o None.
            acciones: modulo en el que buscar las funciones.
            nombres: nombres de seccion normalizados -> nombres originales.
            origen: seccion que contiene la opcion.
            nivel: identificador interno del nivel donde aparece la opcion.
            opcion: titulo visible de la opcion.
            linea: numero de linea original del TXT, empezando en 1.

        Para referencias registra tambien el enlace y su padre directo.
        Si no encuentra la accion, acumula el aviso y devuelve None.
        cargar_menus() prepara la ruta y los diccionarios antes de llamarlo.

        Ejemplo interno para una funcion del modulo de ejemplo:
            funcion = gestor._resolver_accion(
                accion="exe_fisica",
                acciones=ACCIONES,
                nombres={"ciencias": "Ciencias"},
                origen="Ciencias",
                nivel="Ciencias",
                opcion="Fisica",
                linea=25,
            )
        """
        if accion is None:
            return None
        if accion.startswith("["):
            destino = nombres.get(accion[1:-1].strip().casefold())
            if destino is None:
                self._avisar_accion(linea, accion, "la seccion de destino no existe")
                return None
            self.relaciones.append({
                "origen": origen,
                "destino": destino,
                "nivel": nivel,
                "opcion": opcion,
                "linea": linea,
            })
            if origen not in self.padres[destino]:
                self.padres[destino].append(origen)
            return self._crear_abridor(destino)

        if acciones is None:
            self._avisar_accion(linea, accion, "no se proporciono un modulo de acciones")
            return None
        no_encontrado = object()
        funcion = getattr(acciones, accion, no_encontrado)
        if funcion is no_encontrado:
            self._avisar_accion(linea, accion, "la funcion no existe")
            return None
        if not callable(funcion):
            self._avisar_accion(
                linea, accion, f"el atributo no es ejecutable ({type(funcion).__name__})"
            )
            return None
        return funcion

    def _crear_abridor(self, nombre: str) -> Any:
        """
        Devuelve una funcion sin argumentos que abrira la seccion indicada.

        Parametros:
            nombre: nombre registrado de la seccion de destino.

        Crear el abridor no muestra el menu; este se abre cuando se llama a la
        funcion devuelta. La seccion debe estar cargada antes de ejecutarla.

        Ejemplo, despues de cargar menu_interactivo.txt:
            abrir_ia = gestor._crear_abridor(nombre="IA")
            resultado = abrir_ia()
        """
        def abrir_seccion() -> Any:
            """
            Abre la seccion capturada por _crear_abridor() y devuelve su resultado.

            No recibe parametros: nombre procede del ambito de la funcion exterior.
            Se accede a ella mediante el abridor devuelto, no como metodo del gestor.

            Ejemplo, con la seccion IA ya cargada:
                abrir_ia = gestor._crear_abridor(nombre="IA")
                resultado = abrir_ia()
            """
            return self.abrir_menu(nombre)

        identificador = "".join(caracter if caracter.isalnum() else "_" for caracter in nombre)
        abrir_seccion.__name__ = f"abrir_{identificador}"
        return abrir_seccion

    def _validar_relaciones(self, secciones: dict[str, dict[str, Any]]) -> None:
        """
        Rechaza ciclos entre secciones y avisa de las que son inaccesibles.

        Parametros:
            secciones: definiciones devueltas por Preparador_Menu.cargar().

        Utiliza las relaciones ya resueltas y el principal del gestor.
        Lanza ErrorMenu si detecta un ciclo; los menus inaccesibles solo
        generan avisos. cargar_menus() lo llama antes de construir los objetos.

        Ejemplo para revisar de nuevo un documento ya cargado en el gestor:
            from XindeX.prep_menu import Preparador_Menu

            secciones = Preparador_Menu("menu_interactivo.txt").cargar()
            gestor._validar_relaciones(secciones=secciones)
        """
        salidas: dict[str, list[dict[str, Any]]] = {nombre: [] for nombre in secciones}
        for relacion in self.relaciones:
            salidas[relacion["origen"]].append(relacion)
        visitando: list[str] = []
        visitadas: set[str] = set()

        def visitar(nombre: str) -> None:
            """
            Recorre una seccion y sus destinos para detectar referencias circulares.

            Parametros:
                nombre: nombre de una seccion incluida en el diccionario local salidas.

            Funcion local de _validar_relaciones(): utiliza visitando y visitadas
            para distinguir un ciclo de un destino que ya se ha comprobado.

            Ejemplo de llamada dentro de _validar_relaciones():
                visitar(nombre="Asignaturas")
            """
            if nombre in visitadas:
                return
            visitando.append(nombre)
            for relacion in salidas[nombre]:
                destino = relacion["destino"]
                if destino in visitando:
                    ciclo = visitando[visitando.index(destino):] + [destino]
                    raise ErrorMenu(
                        f"Archivo: {self.ruta_menu}\nLinea: {relacion['linea']} | "
                        f"Error: referencia circular: {' -> '.join(ciclo)}."
                    )
                visitar(destino)
            visitando.pop()
            visitadas.add(nombre)

        for nombre in secciones:
            visitar(nombre)
        accesibles: set[str] = set()
        pendientes = [self.principal]
        while pendientes:
            nombre = pendientes.pop()
            if nombre not in accesibles:
                accesibles.add(nombre)
                pendientes.extend(relacion["destino"] for relacion in salidas[nombre])
        for nombre, seccion in secciones.items():
            if nombre not in accesibles:
                self.avisos.append(
                    f"Archivo: {self.ruta_menu} | Linea: {seccion['linea']} | "
                    f"Aviso: la seccion [{nombre}] no es accesible desde la principal."
                )

    def get_padres(self, nombre: str, todos: bool = False) -> list[str]:
        """
        Devuelve padres directos o todos los antecesores, sin duplicados.

        Parametros:
            nombre: seccion registrada; admite diferencias de mayusculas.
            todos: False devuelve padres directos; True incluye sus antecesores.

        Devuelve una lista nueva. Con todos=True aparecen primero los padres
        directos y despues sus antecesores. Una seccion desconocida genera ErrorMenu.

        Ejemplos, con menu_interactivo.txt cargado:
            directos = gestor.get_padres(nombre="IA", todos=False)
            # ["Ciencias"]
            antecesores = gestor.get_padres(nombre="IA", todos=True)
            # ["Ciencias", "Asignaturas"]
        """
        nombre = self._nombre_menu(nombre)
        pendientes = list(self.padres[nombre])
        if not todos:
            return pendientes
        resultado: list[str] = []
        vistos: set[str] = set()
        for padre in pendientes:
            if padre not in vistos:
                vistos.add(padre)
                resultado.append(padre)
                pendientes.extend(self.padres[padre])
        return resultado

    def _nombre_menu(self, nombre: str) -> str:
        """
        Obtiene el nombre registrado sin distinguir mayusculas de minusculas.

        Parametros:
            nombre: nombre de seccion que se desea buscar.

        Devuelve la escritura original de la clave. Lanza ErrorMenu si no existe.

        Ejemplo, con la seccion IA cargada:
            nombre_registrado = gestor._nombre_menu(nombre="ia")
            # "IA"
        """
        for registrado in self.menus:
            if registrado.casefold() == nombre.casefold():
                return registrado
        raise ErrorMenu(f"La seccion {nombre!r} no existe entre los menus cargados.")

    def abrir_menu(self, nombre: str | None = None) -> Any:
        """
        Abre una seccion cargada y restaura el contexto anterior al regresar.

        Parametros:
            nombre: seccion que se va a abrir; None selecciona el principal.

        Actualiza ruta_actual, la ruta de presentacion del menu y ACCIONES.The_X_Men.
        Restaura el contexto incluso si ocurre una excepcion. Devuelve el resultado
        de mystyca(). Lanza ErrorMenu si faltan menus, no existe el destino o
        la seccion solicitada ya esta activa en la ruta actual.

        Ejemplos, despues de cargar los menus:
            resultado = gestor.abrir_menu(nombre="Humanidades")
            # Tambien se puede abrir el principal de forma explicita:
            resultado_principal = gestor.abrir_menu(nombre=None)
        """
        if not self.menus:
            raise ErrorMenu("No hay menus cargados. Usa cargar_menus() primero.")
        nombre = self._nombre_menu(self.principal if nombre is None else nombre)
        if nombre in self.ruta_actual:
            raise ErrorMenu(f"La seccion {nombre!r} ya esta activa en esta ruta.")
        sin_atributo = object()
        anterior = getattr(self.acciones, "The_X_Men", sin_atributo)
        menu = self.menus[nombre]
        ruta_anterior = menu.ruta_presentacion
        self.ruta_actual.append(nombre)
        try:
            menu.ruta_presentacion = tuple(self.ruta_actual)
            if self.acciones is not None:
                self.acciones.The_X_Men = menu
            return menu.mystyca(
                titulo=nombre, head_datapush=nombre, pad_x=self.pad_x
            )
        finally:
            menu.ruta_presentacion = ruta_anterior
            self.ruta_actual.pop()
            if self.acciones is not None:
                if anterior is sin_atributo:
                    delattr(self.acciones, "The_X_Men")
                else:
                    self.acciones.The_X_Men = anterior

    def ejecutar_menu(self, archivo_menu: str | Path, acciones: Any = None) -> Any:
        """
        Realiza el arranque completo: carga las secciones y abre el principal.

        Parametros:
            archivo_menu: ruta str o Path del documento UTF-8.
            acciones: modulo de funciones o None para omitirlo.

        Prepara multiprocessing, limpia la consola y llama a cargar_menus().
        Los errores de carga se presentan mediante SystemExit; los avisos de
        acciones permiten continuar. Devuelve el resultado de abrir_menu().
        Debe invocarse desde el bloque de proteccion del punto de entrada.

        Ejemplo:
            if __name__ == "__main__":
                gestor = Many_Menus(
                    tipo_index="a", b_mode_all=True, b_loop=True, pad_x=5
                )
                resultado = gestor.ejecutar_menu(
                    archivo_menu="menu_interactivo.txt", acciones=ACCIONES
                )
        """
        multiprocessing.freeze_support()
        os.system("cls" if os.name == "nt" else "clear")
        try:
            self.cargar_menus(archivo_menu, acciones)
        except ErrorMenu as error:
            raise SystemExit(f"\nERROR AL CARGAR EL MENU\n{error}") from None
        return self.abrir_menu()

    def _avisar_accion(self, linea: int, accion: str, error: str) -> None:
        """
        Acumula un aviso de accion con archivo, linea, error y nombre escrito.

        Parametros:
            linea: numero de linea original del TXT, empezando en 1.
            accion: texto de la accion que no pudo asociarse.
            error: explicacion del problema encontrado.

        Este metodo solo guarda el mensaje en avisos. _resolver_accion() es
        quien devuelve None y _mostrar_avisos() se encarga de imprimirlo.
        La ruta del archivo procede de cargar_menus().

        Ejemplo interno, con la ruta del documento ya establecida:
            gestor._avisar_accion(
                linea=8,
                accion="funcion_inexistente",
                error="la funcion no existe",
            )
        """
        self.avisos.append(
            f"Archivo: {self.ruta_menu} | Linea: {linea} | Error: {error} | "
            f"Accion: {accion!r}. Se asocia None."
        )

    def _mostrar_avisos(self) -> None:
        """
        Imprime los avisos acumulados; si no hay avisos, no imprime nada.

        No recibe parametros y no vacia la lista. cargar_menus() lo llama
        despues de construir correctamente todos los menus.

        Ejemplo:
            gestor._mostrar_avisos()
        """
        if self.avisos:
            print("\nAVISOS AL CARGAR EL MENU")
            for aviso in self.avisos:
                print(aviso)
            print()
