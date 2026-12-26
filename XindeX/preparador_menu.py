from pathlib import Path
from typing import Any


class ErrorMenu(Exception):
    """Error al leer, preparar o construir un menu."""


class Preparador_Menu:
    """Convierte un TXT en secciones y niveles para addX(), sin crear menus."""

    def __init__(
        self,
        ruta_menu: str | Path,
        titulo_raiz: str = "Menu",
        espacios_por_nivel: int = 4,
        separador: str = ">>>",
    ) -> None:
        self.ruta_menu = Path(ruta_menu).resolve()
        self.titulo_raiz = titulo_raiz
        self.espacios_por_nivel = espacios_por_nivel
        self.separador = separador
        self.secciones: dict[str, dict[str, Any]] = {}
        self.avisos: list[str] = []
        self._pila: list[dict[str, Any]] = []
        self._titulos_nivel: dict[str, dict[str, int]] = {}
        self._sangria_bloqueada: int | None = None

        if not isinstance(titulo_raiz, str) or not titulo_raiz.strip():
            raise ErrorMenu("El titulo del menu implicito no puede estar vacio.")
        if not isinstance(espacios_por_nivel, int) or espacios_por_nivel <= 0:
            raise ErrorMenu("Los espacios por nivel deben ser un entero mayor que cero.")
        if not isinstance(separador, str) or not separador:
            raise ErrorMenu("El separador de acciones no puede estar vacio.")

    def cargar(self) -> dict[str, dict[str, Any]]:
        """Lee linea a linea y conserva el orden y los acronimos opcionales AS.

        No elige el menu principal. Cada seccion incluye acronimo=None cuando
        AS falta o esta vacio. Ejemplo: secciones = preparador.cargar().
        """
        self.secciones = {}
        self.avisos = []
        self._pila = []
        self._titulos_nivel = {}
        self._sangria_bloqueada = None
        seccion_actual = None
        nombres: dict[str, int] = {}

        if not self.ruta_menu.is_file():
            raise ErrorMenu(
                f"Archivo: {self.ruta_menu}\n"
                f"No se encontro el archivo {self.ruta_menu.name}."
            )
        try:
            with self.ruta_menu.open(encoding="utf-8") as archivo:
                for numero, linea in enumerate(archivo, start=1):
                    linea = linea.rstrip("\r\n")
                    if not linea.strip():
                        continue
                    if linea.strip().startswith("["):
                        nombre, acronimo = self._leer_encabezado(linea, numero)
                        seccion_actual = self._crear_seccion(
                            nombre, numero, nombres, acronimo=acronimo
                        )
                        continue
                    if seccion_actual is None:
                        seccion_actual = self._crear_seccion(
                            self.titulo_raiz.strip(), numero, nombres
                        )
                    self._agregar_linea(seccion_actual, linea, numero)
        except (OSError, UnicodeError) as error:
            raise ErrorMenu(
                f"Archivo: {self.ruta_menu}\nNo se pudo leer el archivo: {error}"
            ) from error

        if not self.secciones:
            raise ErrorMenu(f"Archivo: {self.ruta_menu}\nEl archivo de menu esta vacio.")
        for nombre, seccion in self.secciones.items():
            if not seccion["niveles"][0]["lst_items"]:
                self._avisar(seccion["linea"], f"la seccion [{nombre}] no contiene elementos")
        return self.secciones

    def _crear_seccion(
        self, nombre: str, numero: int, nombres: dict[str, int],
        acronimo: str | None = None,
    ) -> dict[str, Any]:
        """Registra el nombre real y su acronimo visual opcional.

        Ejemplo: prep._crear_seccion('Ciencias', 10, {}, acronimo='Cien').
        """
        clave = nombre.casefold()
        if clave in nombres:
            raise self._error(
                numero,
                f"seccion repetida {nombre!r}; primera aparicion en linea {nombres[clave]}",
            )
        nombres[clave] = numero
        seccion = {
            "linea": numero,
            "acronimo": acronimo,
            "niveles": [self._nuevo_nivel(nombre)],
        }
        self.secciones[nombre] = seccion
        self._pila = []
        self._titulos_nivel = {nombre: {}}
        self._sangria_bloqueada = None
        return seccion

    @staticmethod
    def _nuevo_nivel(titulo: str, padre: str | None = None, ipadre: str | None = None    ) -> dict[str, Any]:
        return {
            "titulo": titulo,
            "padre": padre,
            "ipadre": ipadre,
            "lst_items": [],
            "lineas": [],
        }

    def _leer_encabezado(self, linea: str, numero: int) -> tuple[str, str | None]:
        """Separa [Nombre] y AS sin distinguir el caso de la palabra clave.

        Todo el texto posterior a AS es el acronimo, recortado en los extremos.
        AS ausente o vacio devuelve None. No modifica el nombre real.

        Ejemplo: prep._leer_encabezado('[Tema] as as', 1) == ('Tema', 'as').
        """
        contenido = linea.strip()
        if linea != linea.lstrip(" \t"):
            raise self._error(numero, "los encabezados no pueden tener indentacion")
        nombre, cierre, resto = contenido[1:].partition("]")
        if not cierre:
            raise self._error(numero, "encabezado de seccion incompleto")
        nombre = nombre.strip()
        if not nombre or "[" in nombre or "]" in nombre:
            raise self._error(numero, f"nombre de seccion no valido: {nombre!r}")
        acronimo = None
        if resto.strip():
            partes = resto.split(maxsplit=1)
            if partes[0].casefold() != "as":
                raise self._error(numero, "solo se admite AS despues del encabezado de seccion")
            if len(partes) == 2:
                acronimo = partes[1].strip() or None
        return nombre, acronimo

    def _agregar_linea(
        self, seccion: dict[str, Any], linea: str, numero: int
    ) -> None:
        prefijo = linea[: len(linea) - len(linea.lstrip(" \t"))]
        sangria = sum(
            self.espacios_por_nivel if caracter == "\t" else 1
            for caracter in prefijo
        )
        if self._sangria_bloqueada is not None:
            if sangria > self._sangria_bloqueada:
                self._avisar(numero, "se ignora una rama sin padre valido")
                return
            self._sangria_bloqueada = None
        if sangria % self.espacios_por_nivel:
            self._avisar(
                numero,
                f"la indentacion debe ser multiplo de {self.espacios_por_nivel} espacios",
            )
            self._sangria_bloqueada = sangria
            return
        profundidad = sangria // self.espacios_por_nivel
        if profundidad > len(self._pila):
            self._avisar(numero, f"no se puede saltar directamente al nivel {profundidad}")
            self._sangria_bloqueada = sangria
            return

        contenido = linea[len(prefijo):].expandtabs(self.espacios_por_nivel).strip()
        titulo, accion = self._separar_accion(contenido, numero)
        nivel = seccion["niveles"][0]
        if profundidad:
            padre = self._pila[profundidad - 1]
            if padre["accion"] and padre["accion"].startswith("["):
                raise self._error(
                    numero, "una referencia de seccion no puede tener hijos locales"
                )
            if padre["submenu"] is None:
                raiz = seccion["niveles"][0]["titulo"]
                nombre = f"{raiz}__submenu_{len(seccion['niveles'])}"
                padre["submenu"] = self._nuevo_nivel(
                    nombre, padre["nivel"]["titulo"], padre["titulo"]
                )
                seccion["niveles"].append(padre["submenu"])
                self._titulos_nivel[nombre] = {}
            nivel = padre["submenu"]

        vistos = self._titulos_nivel[nivel["titulo"]]
        clave = titulo.casefold()
        if clave in vistos:
            raise self._error(
                numero,
                f"titulo hermano repetido {titulo!r}; primera aparicion en linea {vistos[clave]}",
            )
        vistos[clave] = numero
        nivel["lst_items"].append((titulo, accion))
        nivel["lineas"].append(numero)
        self._pila = self._pila[:profundidad]
        self._pila.append({
            "titulo": titulo,
            "accion": accion,
            "nivel": nivel,
            "submenu": None,
        })

    def _separar_accion(self, contenido: str, numero: int) -> tuple[str, str | None]:
        titulo, _, accion = contenido.partition(self.separador)
        titulo = titulo.strip()
        accion = accion.strip() or None
        if not titulo:
            raise self._error(numero, "el titulo esta vacio")
        if accion and accion.startswith("["):
            if not accion.endswith("]"):
                raise self._error(numero, f"referencia de seccion incompleta: {accion!r}")
            destino = accion[1:-1].strip()
            if not destino or "[" in destino or "]" in destino:
                raise self._error(numero, f"referencia de seccion no valida: {accion!r}")
        return titulo, accion

    def _avisar(self, numero: int, mensaje: str) -> None:
        self.avisos.append(f"Archivo: {self.ruta_menu} | Linea: {numero} | Aviso: {mensaje}.")

    def _error(self, numero: int, mensaje: str) -> ErrorMenu:
        return ErrorMenu(f"Archivo: {self.ruta_menu}\nLinea: {numero} | Error: {mensaje}.")
