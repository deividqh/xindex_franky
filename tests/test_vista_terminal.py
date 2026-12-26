"""Compara la terminal con salidas capturadas antes de extraer VistaTerminal."""

import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_contrato_indice import crear_indice
from XindeX.classXindeX import Over_Main, XindeX


REFERENCIA = Path(__file__).with_name("referencias") / "terminal_fase_4.json"
RAIZ = Path(__file__).resolve().parents[1]


def capturar_terminal(comandos, *, clase=Over_Main, tipo_index="a",
                      b_mode_all=True, cabecera="Prueba de terminal", ruta=(),
                      respuestas_datos=()):
    """Abre el motor real y captura salida, prompts y datos visibles.

    Ejemplo: capturar_terminal(["?", "<<<"], b_mode_all=False).
    """
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        menu, ejecuciones = crear_indice(
            clase=clase, tipo_index=tipo_index, b_mode_all=b_mode_all,
        )
        menu.ruta_presentacion = ruta
        with patch("XindeX.vista_terminal.limpiar_terminal"):
            with patch("XindeX.classXindeX.Sdata.get_data",
                       side_effect=respuestas_datos):
                with patch("builtins.input", side_effect=comandos) as entrada:
                    retorno = menu.mystyca(
                        titulo="Principal", head_datapush=cabecera, pad_x=5,
                    )
    return {
        "salida": salida.getvalue(),
        "prompts": [llamada.args[0] for llamada in entrada.call_args_list],
        "matriz": menu.matriz_impresion_xindex,
        "indices": menu.lst_opts_ok,
        "ancho": menu.longitud_max_xindex,
        "ejecuciones": ejecuciones,
        "retorno": retorno,
    }


CASOS = {
    "principal_a": {},
    "principal_A": {"tipo_index": "A", "cabecera": None},
    "principal_1": {"tipo_index": "1", "cabecera": [["Primera"], ["Segunda"]]},
    "definiciones_todos": {"comandos": ["?", "<<<"]},
    "definiciones_hijos": {"comandos": ["?", "#", "?", "<<<"], "b_mode_all": False},
    "repetir": {"comandos": ["<", "<<<"]},
    "filtros": {"comandos": ["=a", "1-2", "2-1", "<<<"]},
    "busquedas": {"comandos": ['"UNO"', "<<<"]},
    "ayudas": {"comandos": ["??", "help", "<<<"]},
    "estilo_color": {
        "comandos": ["@", "$", "<", "?", "<<<"],
        "respuestas_datos": [{"S": "doble"}, {"S": "lcyan"}],
    },
    "cancelar_estilo_color": {
        "comandos": ["@", "$", "<<<"], "respuestas_datos": [None, None],
    },
    "submenus": {"comandos": ["**a", "?", "<<<", "<", "<<<"]},
    "ruta": {"ruta": ("Asignaturas", "Ciencias", "IA")},
    "xindex_base": {"clase": XindeX},
}


def ejecutar_caso(nombre):
    """Ejecuta un caso de referencia. Ejemplo: ejecutar_caso('busquedas')."""
    parametros = {"comandos": ["<<<"], **CASOS[nombre]}
    return capturar_terminal(**parametros)


class CompatibilidadTerminal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.referencia = json.loads(REFERENCIA.read_text(encoding="utf-8"))

    def comprobar(self, *nombres):
        for nombre in nombres:
            with self.subTest(caso=nombre):
                self.assertEqual(ejecutar_caso(nombre), self.referencia[nombre])

    def test_menu_principal_formatos_cabeceras_y_columnas(self):
        self.comprobar("principal_a", "principal_A", "principal_1", "xindex_base")

    def test_interrogacion_conserva_funciones_y_cambio_de_modo(self):
        self.comprobar("definiciones_todos", "definiciones_hijos")

    def test_repeticion_conserva_la_vista(self):
        self.comprobar("repetir")

    def test_prefijos_y_rangos_conservan_las_filas(self):
        self.comprobar("filtros")

    def test_busquedas_con_y_sin_coincidencias(self):
        self.comprobar("busquedas")
        resultado = capturar_terminal(['"sin coincidencias"', "b", "<<<"])
        self.assertIn("No se encontraron coincidencias para 'sin coincidencias'",
                      resultado["salida"])
        self.assertIn("0 resultado(s) encontrado(s).", resultado["salida"])
        self.assertEqual(resultado["ejecuciones"], ["Libre"])

    def test_ayudas_conservan_el_texto_completo_y_los_colores(self):
        self.comprobar("ayudas")

    def test_estilo_color_y_cancelacion_de_entrada(self):
        self.comprobar("estilo_color", "cancelar_estilo_color")

    def test_submenu_y_regreso_conservan_la_presentacion(self):
        self.comprobar("submenus")

    def test_ruta_conserva_espacios_y_solo_el_actual_en_verde(self):
        self.comprobar("ruta")

    def test_vista_se_importa_y_dibuja_sin_el_motor(self):
        codigo = """
import sys
from XindeX.vista_terminal import VistaTerminal
assert 'XindeX.classXindeX' not in sys.modules
assert 'XindeX.many_menus' not in sys.modules
assert 'XindeX.gestor_procesos' not in sys.modules
vista = VistaTerminal()
tablero = vista.crear_tablero([['a', '.', ' ', 'Prueba']], 'Cabecera', 'Pie', 5)
vista.imprimir_menu(tablero)
"""
        resultado = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-c", codigo],
            cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Prueba", resultado.stdout)

    def test_busqueda_sin_menu_conserva_el_aviso(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            menu = Over_Main()
            self.assertIsNone(menu.api_buscar('"uno"'))
        self.assertEqual(salida.getvalue(), "❌.....No hay menú cargado para buscar.\n")

    def test_tableros_personalizados_y_retorno_publico(self):
        from XindeX.vista_terminal import VistaTerminal

        menu, _ = crear_indice()
        self.assertIsInstance(menu._vista_terminal, VistaTerminal)
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            with patch("builtins.input", return_value="<<<"):
                menu.mystyca("Principal", head_datapush="Cabecera", pad_x=5)
        # Los tableros siguen siendo configurables desde la API existente.
        principal, definiciones = menu.F_RANK_Y, menu.F_RANK_Y_DEF
        menu.set_style(franky=principal, franky_def=definiciones)
        with patch.object(principal, "imprimir") as imprimir:
            with patch("XindeX.vista_terminal.limpiar_terminal"):
                self.assertIsNone(menu.terminator_executor(
                    {"pre": None, "respuesta": "<", "pos": None, "xindex": None},
                    "Principal",
                ))
        imprimir.assert_called_once_with(sp_between=2, ancho_columna=None)
        self.assertIs(menu.F_RANK_Y, principal)
        self.assertIs(menu.F_RANK_Y_DEF, definiciones)

    def test_error_de_dibujo_en_submenu_restaura_el_padre_y_se_propaga(self):
        # 1: tablero del hijo; 2: definiciones del hijo; 3: regreso al padre.
        for llamada_fallida in (1, 2, 3):
            with self.subTest(llamada_fallida=llamada_fallida):
                menu, ejecuciones = crear_indice()
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch("builtins.input", return_value="<<<"):
                        menu.mystyca("Principal", head_datapush="Cabecera", pad_x=5)
                campos = ("menu_dvd", "F_RANK_Y", "F_RANK_Y_DEF",
                          "matriz_impresion_xindex", "lst_opts_ok")
                estado = {campo: getattr(menu, campo) for campo in campos}
                vista = menu._vista_terminal
                crear = vista.crear_tablero
                error = RuntimeError("Fallo de dibujo de prueba")
                llamadas = 0

                def crear_o_fallar(*args, **kwargs):
                    nonlocal llamadas
                    llamadas += 1
                    if llamadas == llamada_fallida:
                        raise error
                    return crear(*args, **kwargs)

                with contextlib.redirect_stdout(io.StringIO()):
                    with patch.object(vista, "crear_tablero", side_effect=crear_o_fallar):
                        with patch("builtins.input", return_value="<<<"):
                            with self.assertRaises(RuntimeError) as capturado:
                                menu.begin_asterisco("Hijo")
                self.assertIs(capturado.exception, error)
                self.assertIs(menu._vista_terminal, vista)
                for campo, valor in estado.items():
                    self.assertIs(getattr(menu, campo), valor, campo)
                # El mismo objeto sigue funcionando despues de restaurarse.
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch("builtins.input", side_effect=["b", "<<<"]):
                        menu.mystyca("Principal", head_datapush="Cabecera", pad_x=5)
                self.assertEqual(ejecuciones, ["Libre"])


class SeleccionEstiloColor(unittest.TestCase):
    def setUp(self):
        self.salida = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.salida))
        self.menu, _ = crear_indice()
        with patch("builtins.input", return_value="<<<"):
            self.menu.mystyca("Principal", head_datapush="Cabecera", pad_x=5)
        self.salida.seek(0)
        self.salida.truncate()

    def responder(self, comando, entradas):
        # Se utiliza Sdata real: solo se sustituye el teclado.
        with patch("builtins.input", side_effect=entradas) as entrada:
            retorno = self.menu.terminator_executor(
                {"pre": None, "respuesta": comando, "pos": None, "xindex": None},
                "Principal",
            )
        self.assertIsNone(retorno)
        return entrada.call_count

    def test_estilo_rechaza_invalido_y_aplica_el_nombre_canonico(self):
        vista = self.menu._vista_terminal
        with patch.object(vista, "cambiar_estilo", wraps=vista.cambiar_estilo) as cambiar:
            self.assertEqual(self.responder("@", ["inventado", "DOBLE"]), 2)
        cambiar.assert_called_once_with(
            self.menu.F_RANK_Y, self.menu.F_RANK_Y_DEF, estilo="doble",
        )
        self.assertIn("ERROR:", self.salida.getvalue())
        for tablero in (self.menu.F_RANK_Y, self.menu.F_RANK_Y_DEF):
            self.assertEqual(tablero.char_marco,
                             tablero.ESTILOS_FRANKY["doble"]["char_marco"])

    def test_color_rechaza_orange_y_aplica_un_color_admitido(self):
        vista = self.menu._vista_terminal
        with patch.object(vista, "cambiar_color", wraps=vista.cambiar_color) as cambiar:
            self.assertEqual(self.responder("$", ["orange", "LCYAN"]), 2)
        cambiar.assert_called_once_with(
            self.menu.F_RANK_Y, self.menu.F_RANK_Y_DEF, color="lcyan",
        )
        self.assertIn("ERROR:", self.salida.getvalue())
        self.assertNotIn("Color no válido", self.salida.getvalue())
        for tablero in (self.menu.F_RANK_Y, self.menu.F_RANK_Y_DEF):
            self.assertTrue(tablero.char_marco.startswith(tablero.COLOR_MAP["lcyan"]))

    def test_cancelar_despues_de_un_valor_invalido_conserva_los_tableros(self):
        campos = ("char_marco", "char_head", "char_pie", "char_up_body",
                  "char_down_body", "x_pad", "pad_x", "margen")
        vista = self.menu._vista_terminal
        for comando, metodo in (("@", "cambiar_estilo"), ("$", "cambiar_color")):
            with self.subTest(comando=comando):
                tableros = (self.menu.F_RANK_Y, self.menu.F_RANK_Y_DEF)
                anterior = [tuple(getattr(t, c) for c in campos) for t in tableros]
                with patch.object(vista, metodo) as cambiar:
                    self.assertEqual(self.responder(comando, ["inventado", "<<<"]), 2)
                cambiar.assert_not_called()
                self.assertEqual(
                    [tuple(getattr(t, c) for c in campos) for t in tableros], anterior,
                )


if __name__ == "__main__":
    unittest.main()
