from pathlib import Path
from typing import Any


class ErrorMenu(Exception):
    """Error controlado al leer o construir el menu externo."""


class PreparadorMenu:
    """Lee un menu normal o por secciones y construye los objetos XindeX."""

    def __init__(
        self,
        ruta_menu: str | Path,
        xindex: Any,
        acciones: Any = None,
        titulo_raiz: str = "Menu",
        espacios_por_nivel: int = 4,
        separador: str = ">>>",
        pad_x: int = 5,
    ) -> None:
        # ■ LA RUTA ABSOLUTA FACILITA LOCALIZAR CUALQUIER ERROR DEL TXT.
        self.ruta_menu = Path(ruta_menu).resolve()
        self.xindex = xindex
        self.acciones = acciones
        self.titulo_raiz = titulo_raiz
        self.espacios_por_nivel = espacios_por_nivel
        self.separador = separador
        self.pad_x = pad_x

        self.avisos: list[str] = []
        self.seccion_principal: str | None = None
        self.secciones: dict[str, dict[str, Any]] = {}
        self._lineas_sin_acciones: list[int] = []

        if not callable(getattr(self.xindex, "addX", None)):
            raise ErrorMenu("El objeto XindeX debe contener un metodo addX().")
        if not isinstance(self.titulo_raiz, str) or not self.titulo_raiz.strip():
            raise ErrorMenu("El titulo del menu implicito no puede estar vacio.")
        if not isinstance(self.espacios_por_nivel, int) or self.espacios_por_nivel <= 0:
            raise ErrorMenu("Los espacios por nivel deben ser un entero mayor que cero.")
        if not isinstance(self.separador, str) or not self.separador:
            raise ErrorMenu("El separador de funciones no puede estar vacio.")

    def cargar_estructura_menu(self) -> list[dict[str, Any]]:
        """Carga todo el archivo y devuelve la estructura del menu principal."""
        self.avisos = []
        self._lineas_sin_acciones = []
        texto = self._leer_archivo()
        self._texto_a_secciones(texto)
        return self.secciones[self._get_seccion_principal()]["estructura"]

    def cargar_y_crear_menu(self) -> Any:
        """Valida el archivo completo antes de crear el primer menu XindeX.
        API con el menu principal y devuelve el objeto XindeX creado.
        """
        self.cargar_estructura_menu()
        self._mostrar_avisos()

        nombre_principal = self._get_seccion_principal()
        self._crear_menu_xindex(
            xindex=self.xindex,
            estructura=self._estructura_para_crear(nombre_principal),
            titulo_raiz=nombre_principal,
        )
        return self.xindex

    def crear_xindex_seccion(self, nombre_seccion: str) -> Any:
        """Crea un Over_Main independiente para una seccion ya validada."""
        if nombre_seccion not in self.secciones:
            raise ErrorMenu(f"La seccion {nombre_seccion!r} no existe.")

        clase_xindex = type(self.xindex)
        nuevo_xindex = clase_xindex(
            tipo_index="a",
            b_mode_all=True,
            b_loop=True,
        )
        self._crear_menu_xindex(
            xindex=nuevo_xindex,
            estructura=self._estructura_para_crear(nombre_seccion),
            titulo_raiz=nombre_seccion,
        )
        return nuevo_xindex

    def _texto_a_secciones(self, texto: str) -> None:
        """Crea una seccion implicita Menu o usa el primer encabezado del TXT."""
        lineas = list(enumerate(texto.splitlines(), start=1))
        primera_linea = next(
            (
                (numero, linea)
                for numero, linea in lineas
                if linea.strip()
            ),
            None,
        )
        if primera_linea is None:
            raise ErrorMenu(
                f"Archivo: {self.ruta_menu}\n"
                "El archivo de menu esta vacio."
            )

        secciones_raw: list[dict[str, Any]] = []
        nombres_vistos: dict[str, dict[str, Any]] = {}
        seccion_actual: dict[str, Any] | None = None

        # ■ SI EL PRIMER ELEMENTO NO ES UN ENCABEZADO, CREO [Menu] EN MEMORIA.
        if not primera_linea[1].strip().startswith("["):
            seccion_actual = self._crear_seccion_raw(
                nombre=self.titulo_raiz.strip(),
                numero_linea=primera_linea[0],
                implicita=True,
            )
            secciones_raw.append(seccion_actual)
            nombres_vistos[self.titulo_raiz.strip().casefold()] = seccion_actual

        for numero_linea, linea in lineas:
            contenido = linea.strip()
            if not contenido:
                if seccion_actual is not None:
                    seccion_actual["lineas"].append((numero_linea, linea))
                continue

            if contenido.startswith("["):
                nombre_seccion = self._leer_encabezado_seccion(
                    linea,
                    numero_linea,
                )
                clave_nombre = nombre_seccion.casefold()

                if clave_nombre in nombres_vistos:
                    primera = nombres_vistos[clave_nombre]["linea"]
                    validos = ", ".join(
                        repr(seccion["nombre"])
                        for seccion in secciones_raw
                    )
                    raise self._crear_error_linea(
                        numero_linea,
                        (
                            f"seccion repetida {nombre_seccion!r}. "
                            f"Primera aparicion en la linea {primera}. "
                            f"Secciones validas hasta ahora: {validos}"
                        ),
                    )

                seccion_actual = self._crear_seccion_raw(
                    nombre=nombre_seccion,
                    numero_linea=numero_linea,
                    implicita=False,
                )
                secciones_raw.append(seccion_actual)
                nombres_vistos[clave_nombre] = seccion_actual
                continue

            if seccion_actual is None:
                raise self._crear_error_linea(
                    numero_linea,
                    "no se pudo determinar el menu principal",
                )

            seccion_actual["lineas"].append((numero_linea, linea))

        self.seccion_principal = secciones_raw[0]["nombre"]
        self.secciones = {}

        # ■ TODAS LAS SECCIONES SE VALIDAN ANTES DE LLAMAR A addX().
        for seccion in secciones_raw:
            estructura = self._lineas_a_estructura(seccion["lineas"])
            self._validar_titulos_repetidos(
                estructura,
                seccion["nombre"],
            )
            self.secciones[seccion["nombre"]] = {
                "linea": seccion["linea"],
                "implicita": seccion["implicita"],
                "estructura": estructura,
            }

            if not estructura:
                self._agregar_aviso(
                    seccion["linea"],
                    f"la seccion [{seccion['nombre']}] no contiene elementos",
                )

        mapa_secciones = {
            nombre.casefold(): nombre
            for nombre in self.secciones
        }
        for datos in self.secciones.values():
            self._resolver_acciones(
                datos["estructura"],
                mapa_secciones,
            )

        if self.acciones is None and self._lineas_sin_acciones:
            lineas_txt = ", ".join(
                str(numero)
                for numero in self._lineas_sin_acciones
            )
            self.avisos.append(
                f"Archivo: {self.ruta_menu} | Lineas {lineas_txt}: "
                "no se proporciono un modulo de acciones; "
                "las funciones quedan como None."
            )

        self._validar_referencias_circulares()
        self._avisar_secciones_no_accesibles()

    @staticmethod
    def _crear_seccion_raw(
        nombre: str,
        numero_linea: int,
        implicita: bool,
    ) -> dict[str, Any]:
        """Crea la estructura temporal usada durante la lectura del archivo."""
        return {
            "nombre": nombre,
            "linea": numero_linea,
            "implicita": implicita,
            "lineas": [],
        }

    def _leer_encabezado_seccion(self, linea: str, numero_linea: int) -> str:
        """Valida y devuelve el nombre contenido entre corchetes."""
        contenido = linea.strip()
        if not contenido.endswith("]"):
            raise self._crear_error_linea(
                numero_linea,
                "encabezado de seccion incompleto",
            )
        if linea != linea.lstrip(" \t"):
            raise self._crear_error_linea(
                numero_linea,
                "los encabezados de seccion no pueden tener indentacion",
            )

        nombre = contenido[1:-1].strip()
        if not nombre:
            raise self._crear_error_linea(
                numero_linea,
                "el nombre de la seccion esta vacio",
            )
        if "[" in nombre or "]" in nombre:
            raise self._crear_error_linea(
                numero_linea,
                f"nombre de seccion no valido: {nombre!r}",
            )
        return nombre

    def _lineas_a_estructura(
        self,
        lineas: list[tuple[int, str]],
    ) -> list[dict[str, Any]]:
        """Convierte lineas indentadas en elementos anidados."""
        raiz: list[dict[str, Any]] = []
        pila: list[dict[str, Any]] = []
        sangria_bloqueada: int | None = None

        for numero_linea, linea in lineas:
            if not linea.strip():
                continue

            # ■ UN TABULADOR INICIAL EQUIVALE EXACTAMENTE A CUATRO ESPACIOS.
            prefijo = linea[: len(linea) - len(linea.lstrip(" \t"))]
            sangria = sum(
                self.espacios_por_nivel if caracter == "\t" else 1
                for caracter in prefijo
            )
            contenido_original = linea[len(prefijo):]

            # ■ UNA RAMA INVALIDA NO SE CONECTA AL ULTIMO PADRE VALIDO.
            if sangria_bloqueada is not None:
                if sangria > sangria_bloqueada:
                    self._agregar_aviso(
                        numero_linea,
                        "se ignora porque pertenece a una rama sin padre valido",
                    )
                    continue
                sangria_bloqueada = None

            if sangria % self.espacios_por_nivel != 0:
                self._agregar_aviso(
                    numero_linea,
                    (
                        "la indentacion debe ser multiplo de "
                        f"{self.espacios_por_nivel} espacios"
                    ),
                )
                sangria_bloqueada = sangria
                continue

            nivel = sangria // self.espacios_por_nivel
            if nivel > len(pila):
                self._agregar_aviso(
                    numero_linea,
                    f"no se puede saltar directamente al nivel {nivel}",
                )
                sangria_bloqueada = sangria
                continue

            # ■ LOS TABULADORES INTERNOS SON SOLO ALINEACION VISUAL.
            contenido = contenido_original.expandtabs(
                self.espacios_por_nivel
            ).strip()
            titulo, nombre_accion = self._separar_titulo_accion(
                contenido,
                numero_linea,
            )

            nuevo_item = {
                "titulo": titulo,
                "accion": nombre_accion,
                "funcion": None,
                "destino_seccion": None,
                "submenus": [],
                "linea": numero_linea,
            }

            if nivel == 0:
                raiz.append(nuevo_item)
            else:
                pila[nivel - 1]["submenus"].append(nuevo_item)

            pila = pila[:nivel]
            pila.append(nuevo_item)

        return raiz

    def _separar_titulo_accion(
        self,
        contenido: str,
        numero_linea: int,
    ) -> tuple[str, str | None]:
        """Separa el titulo visible de una funcion o referencia de seccion."""
        if self.separador not in contenido:
            titulo = contenido.strip()
            nombre_accion = None
        else:
            titulo, nombre_accion = contenido.split(self.separador, maxsplit=1)
            titulo = titulo.strip()
            nombre_accion = nombre_accion.strip()

            if not nombre_accion:
                raise self._crear_error_linea(
                    numero_linea,
                    f"falta la accion despues de {self.separador!r}",
                )

        if not titulo:
            raise self._crear_error_linea(numero_linea, "el titulo esta vacio")
        return titulo, nombre_accion

    def _validar_titulos_repetidos(
        self,
        elementos: list[dict[str, Any]],
        ruta_padre: str,
    ) -> None:
        """Impide titulos repetidos dentro de un mismo nivel."""
        vistos: dict[str, dict[str, Any]] = {}
        titulos_validos: list[str] = []

        for item in elementos:
            titulo = item["titulo"]
            clave_titulo = titulo.casefold()

            if clave_titulo in vistos:
                primera_linea = vistos[clave_titulo]["linea"]
                validos = ", ".join(repr(valor) for valor in titulos_validos)
                raise self._crear_error_linea(
                    item["linea"],
                    (
                        f"titulo hermano repetido {titulo!r} dentro de {ruta_padre!r}. "
                        f"Primera aparicion en la linea {primera_linea}. "
                        f"Titulos validos hasta ahora: {validos}"
                    ),
                )

            vistos[clave_titulo] = item
            titulos_validos.append(titulo)
            self._validar_titulos_repetidos(
                item["submenus"],
                f"{ruta_padre} > {titulo}",
            )

    def _resolver_acciones(self,elementos: list[dict[str, Any]],mapa_secciones: dict[str, str],) -> None:
        """
        Resuelve funciones opcionales y referencias entre secciones.
        Si no hay modulo de acciones, las funciones quedan como None.
        """
        for item in elementos:
            nombre_accion = item["accion"]

            if nombre_accion is not None and nombre_accion.startswith("["):
                self._resolver_referencia_seccion(item, mapa_secciones)
            elif nombre_accion is not None:
                self._validar_nombre_funcion(nombre_accion, item["linea"])
                if self.acciones is None:
                    self._lineas_sin_acciones.append(item["linea"])
                else:
                    item["funcion"] = self._get_funcion(
                        nombre_accion,
                        item["linea"],
                    )

            self._resolver_acciones(item["submenus"], mapa_secciones)

    def _resolver_referencia_seccion(self, item: dict[str, Any], mapa_secciones: dict[str, str], ) -> None:
        """
        Asocia una seccion o deja la accion a None si todavia no existe.
        """
        referencia = item["accion"]
        if not referencia.endswith("]"):
            raise self._crear_error_linea(
                item["linea"],
                f"referencia de seccion incompleta: {referencia!r}",
            )
        if item["submenus"]:
            raise self._crear_error_linea(
                item["linea"],
                "una referencia de seccion no puede tener hijos locales",
            )

        nombre_destino = referencia[1:-1].strip()
        if not nombre_destino:
            raise self._crear_error_linea(
                item["linea"],
                "la referencia de seccion esta vacia",
            )

        destino = mapa_secciones.get(nombre_destino.casefold())
        if destino is None:
            self._agregar_aviso(
                item["linea"],
                (
                    f"la seccion [{nombre_destino}] no existe; "
                    f"el item {item['titulo']!r} queda sin accion"
                ),
            )
            return

        item["destino_seccion"] = destino
        item["funcion"] = self._crear_abridor_seccion(destino)

    def _validar_nombre_funcion(self, nombre: str, numero_linea: int) -> None:
        """
        La sintaxis de funcion es obligatoria aunque no haya modulo de acciones.
        """
        if not nombre.isidentifier():
            raise self._crear_error_linea(
                numero_linea,
                f"nombre de funcion no valido: {nombre!r}",
            )

    def _get_funcion(self, nombre: str, numero_linea: int) -> Any:
        """
        Busca una funcion cuando over_main ha proporcionado un modulo.
        """
        no_encontrado = object()
        funcion = getattr(self.acciones, nombre, no_encontrado)
        if funcion is no_encontrado:
            raise self._crear_error_linea(
                numero_linea,
                f"no existe la funcion {nombre!r}",
            )
        if not callable(funcion):
            raise self._crear_error_linea(
                numero_linea,
                (
                    f"el atributo {nombre!r} no es ejecutable. "
                    f"Tipo encontrado: {type(funcion).__name__}"
                ),
            )
        return funcion

    def _crear_abridor_seccion(self, nombre_seccion: str) -> Any:
        """
        Crea una accion con nombre legible, nunca una lambda.
        """
        def abrir_seccion() -> None:
            self._abrir_seccion(nombre_seccion)

        nombre_limpio = "".join(
            caracter if caracter.isalnum() else "_"
            for caracter in nombre_seccion
        ).strip("_")
        abrir_seccion.__name__ = f"abrir_{nombre_limpio or 'seccion'}"
        return abrir_seccion

    def _abrir_seccion(self, nombre_seccion: str) -> None:
        """
        Abre un Over_Main nuevo y al salir restaura el menu anterior.
        """
        nuevo_xindex = self.crear_xindex_seccion(nombre_seccion)
        sin_atributo = object()
        menu_anterior = sin_atributo

        if self.acciones is not None:
            menu_anterior = getattr(
                self.acciones,
                "The_X_Men",
                sin_atributo,
            )
            setattr(self.acciones, "The_X_Men", nuevo_xindex)

        try:
            nuevo_xindex.mystyca( titulo=nombre_seccion, head_datapush=nombre_seccion, pad_x=self.pad_x, )
        finally:
            if self.acciones is not None:
                if menu_anterior is sin_atributo:
                    delattr(self.acciones, "The_X_Men")
                else:
                    setattr(self.acciones, "The_X_Men", menu_anterior)

    def _estructura_para_crear(self, nombre_seccion: str, ) -> list[dict[str, Any]]:
        """
        Devuelve el arbol o un elemento de aviso para una seccion vacia.
        """
        datos = self.secciones[nombre_seccion]
        if datos["estructura"]:
            return datos["estructura"]

        return [
            {
                "titulo": (
                    f"AVISO: Seccion [{nombre_seccion}] sin contenido "
                    f"({self.ruta_menu.name}, linea {datos['linea']})"
                ),
                "accion": None,
                "funcion": None,
                "destino_seccion": None,
                "submenus": [],
                "linea": datos["linea"],
            }
        ]

    def _crear_menu_xindex(self, xindex: Any, estructura: list[dict[str, Any]], titulo_raiz: str,) -> None:
        """
        Crea un arbol completo usando addX() recursivamente.
        """
        contador_submenus = [0]
        self._crear_nivel_xindex(
            xindex=xindex,
            elementos=estructura,
            titulo_menu=titulo_raiz,
            titulo_raiz=titulo_raiz,
            padre=None,
            ipadre=None,
            contador_submenus=contador_submenus,
        )

    def _crear_nivel_xindex(
        self,
        xindex: Any,
        elementos: list[dict[str, Any]],
        titulo_menu: str,
        titulo_raiz: str,
        padre: str | None,
        ipadre: str | None,
        contador_submenus: list[int],
    ) -> None:
        """Crea un nivel y continua con todos sus descendientes."""
        items_xindex = [
            (item["titulo"], item["funcion"])
            for item in elementos
        ]
        menu_creado = xindex.addX(
            titulo=titulo_menu,
            padre=padre,
            ipadre=ipadre,
            lst_items=items_xindex,
        )
        if not menu_creado:
            lineas = ", ".join(str(item["linea"]) for item in elementos)
            raise ErrorMenu(
                f"Archivo: {self.ruta_menu}\n"
                f"XindeX no pudo crear el menu {titulo_menu!r}. "
                f"Lineas relacionadas: {lineas}."
            )

        for item in elementos:
            if not item["submenus"]:
                continue

            contador_submenus[0] += 1
            titulo_submenu = (
                f"{titulo_raiz}__submenu_{contador_submenus[0]}"
            )
            self._crear_nivel_xindex(
                xindex=xindex,
                elementos=item["submenus"],
                titulo_menu=titulo_submenu,
                titulo_raiz=titulo_raiz,
                padre=titulo_menu,
                ipadre=item["titulo"],
                contador_submenus=contador_submenus,
            )

    def _validar_referencias_circulares(self) -> None:
        """Impide cadenas de secciones que puedan abrirse indefinidamente."""
        visitando: list[str] = []
        visitadas: set[str] = set()

        def visitar(nombre_seccion: str) -> None:
            if nombre_seccion in visitadas:
                return
            visitando.append(nombre_seccion)

            for destino, numero_linea in self._referencias_de(nombre_seccion):
                if destino in visitando:
                    inicio = visitando.index(destino)
                    ciclo = visitando[inicio:] + [destino]
                    raise self._crear_error_linea(
                        numero_linea,
                        f"referencia circular: {' -> '.join(ciclo)}",
                    )
                visitar(destino)

            visitando.pop()
            visitadas.add(nombre_seccion)

        for nombre_seccion in self.secciones:
            visitar(nombre_seccion)

    def _avisar_secciones_no_accesibles(self) -> None:
        """Avisa de secciones validas que no parten del menu principal."""
        accesibles: set[str] = set()

        def recorrer(nombre_seccion: str) -> None:
            if nombre_seccion in accesibles:
                return
            accesibles.add(nombre_seccion)
            for destino, _ in self._referencias_de(nombre_seccion):
                recorrer(destino)

        recorrer(self._get_seccion_principal())
        for nombre, datos in self.secciones.items():
            if nombre not in accesibles:
                self._agregar_aviso(
                    datos["linea"],
                    f"la seccion [{nombre}] no es accesible desde la principal",
                )

    def _referencias_de(self, nombre_seccion: str) -> list[tuple[str, int]]:
        """Obtiene recursivamente las referencias usadas por una seccion."""
        referencias: list[tuple[str, int]] = []

        def recorrer(elementos: list[dict[str, Any]]) -> None:
            for item in elementos:
                destino = item.get("destino_seccion")
                if destino is not None:
                    referencias.append((destino, item["linea"]))
                recorrer(item["submenus"])

        recorrer(self.secciones[nombre_seccion]["estructura"])
        return referencias

    def _get_seccion_principal(self) -> str:
        """Devuelve el nombre principal despues de validar su existencia."""
        if self.seccion_principal is None:
            raise ErrorMenu("El menu principal todavia no esta preparado.")
        return self.seccion_principal

    def _leer_archivo(self) -> str:
        """Lee el archivo externo usando siempre codificacion UTF-8."""
        if not self.ruta_menu.is_file():
            raise ErrorMenu(
                f"Archivo: {self.ruta_menu}\n"
                f"No se encontro el archivo {self.ruta_menu.name}."
            )

        try:
            return self.ruta_menu.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise ErrorMenu(
                f"Archivo: {self.ruta_menu}\n"
                f"No se pudo leer {self.ruta_menu.name}: {error}"
            ) from error

    def _agregar_aviso(self, numero_linea: int, mensaje: str) -> None:
        """Registra un problema recuperable sin detener la carga."""
        self.avisos.append(
            f"Archivo: {self.ruta_menu} | Linea {numero_linea}: {mensaje}."
        )

    def _mostrar_avisos(self) -> None:
        """Muestra todos los problemas recuperables antes de iniciar XindeX."""
        if not self.avisos:
            return

        print(f"\nAVISOS AL CARGAR {self.ruta_menu.name}")
        for aviso in self.avisos:
            print(f"• {aviso}")
        print()

    def _crear_error_linea(self, numero_linea: int, mensaje: str) -> ErrorMenu:
        """Crea un error uniforme con archivo y numero de linea."""
        return ErrorMenu(
            f"Archivo: {self.ruta_menu}\n"
            f"Linea {numero_linea}: {mensaje}."
        )
