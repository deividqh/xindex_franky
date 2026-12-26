"""Referencia de entrada anterior a extraer el interprete de comandos."""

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


RAIZ = Path(__file__).resolve().parents[1]
REFERENCIA = Path(__file__).with_name("referencias") / "comandos_fase_5.json"
ENTRADAS = {
    "avanzado": [
        "a", "a1", "a.1", "a.1.", "a 1", "a-1", "a:1", "A", "sin valor",
        "", "   ", "  a1  ", "?", "??", "help", "<", "#", "@", "$", "<<<",
        "**a", "**a1", "**", "**sin", "=>a1", "=>a999", "=a1", "=z", "= a1",
        "[a1]", "[a.1]", "[ a1 ]", "[]", "[a1", "[a1]x",
        '"uno"', '"1-3"', '""', '"', '"uno',
        "list", "listar", "listado", "LIST", "stop 1234", "stopx", "kill 99",
        "►", "■ 99", "1-3", "3-1", "-1-3", "texto 2-5 fin", "1-2-3",
        "1--3", "1 - 3", "1-", "0-0",
    ],
    "numerico": ["1", "1.1", "1.1.", "1 1", "1:1", "1-1", "1-2", "=1.1", "[1.1]"],
    "mayusculas": ["A", "a", "A1", "A.1", "=>A1", "[A1]"],
    "basico": ["a1", "a-1", "1-3", "?", "??", "help", "#", "", "<<<", "=>a1"],
    # Se altera solo el orden de tokens ya existentes: no se amplia la sintaxis.
    "procesos_reordenados": ["list", "listar", "listado", "stop 12"],
}


def capturar_lectura(perfil, texto):
    """Lee una entrada sin ejecutar acciones. Ejemplo: capturar_lectura('avanzado', '=a1')."""
    clase = XindeX if perfil == "basico" else Over_Main
    formato = {"numerico": "1", "mayusculas": "A"}.get(perfil, "a")
    salida = io.StringIO()
    consultas = []
    with contextlib.redirect_stdout(salida):
        menu, ejecuciones = crear_indice(clase=clase, tipo_index=formato)
        menu.load_modulo_gentico_x(titulo="Principal")
        if perfil == "procesos_reordenados":
            menu.RESP_PROCESOS = ["listar", "list", "stop", "kill", "►", "■"]
        resolver = menu.get_xindex

        def resolver_y_anotar(**kwargs):
            consultas.append(dict(kwargs["dicc_respuesta"]))
            return resolver(**kwargs)

        with patch.object(menu, "get_xindex", side_effect=resolver_y_anotar):
            with patch("builtins.input", side_effect=[texto, "<<<"]) as entrada:
                resultado = menu.xavier_get_dicc_respuesta(
                    menu.get_menudvd(titulo="Principal"),
                    menu.lst__men_itm_lev_ape_name_padr_ipadr_func,
                )
    assert not ejecuciones
    return {"resultado": resultado, "salida": salida.getvalue(),
            "lecturas": entrada.call_count, "consultas": consultas}


class CompatibilidadComandos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.referencia = json.loads(REFERENCIA.read_text(encoding="utf-8"))

    def comprobar_perfil(self, perfil):
        for texto in ENTRADAS[perfil]:
            with self.subTest(texto=texto):
                self.assertEqual(capturar_lectura(perfil, texto),
                                 self.referencia[perfil][texto])

    def test_sintaxis_avisos_reintentos_y_consultas_al_motor(self):
        self.comprobar_perfil("avanzado")

    def test_indices_numericos_y_ambiguedad_con_rangos(self):
        self.comprobar_perfil("numerico")

    def test_indices_en_mayusculas_no_cambian_su_normalizacion(self):
        self.comprobar_perfil("mayusculas")

    def test_clase_base_conserva_su_interpretacion_simple(self):
        self.comprobar_perfil("basico")

    def test_orden_de_prefijos_configurado_en_cada_instancia(self):
        self.comprobar_perfil("procesos_reordenados")

    def test_configuracion_modificada_despues_de_la_primera_lectura(self):
        menu, _ = crear_indice()
        menu.load_modulo_gentico_x(titulo="Principal")
        with patch("builtins.input", return_value="listar"):
            primero = menu.xavier_get_dicc_respuesta(menu.get_menudvd("Principal"))
        menu.RESP_PROCESOS = ["listar", "list"]
        with patch("builtins.input", return_value="listar"):
            segundo = menu.xavier_get_dicc_respuesta(menu.get_menudvd("Principal"))
        self.assertEqual((primero["pre"], primero["respuesta"]), ("list", "ar"))
        self.assertEqual((segundo["pre"], segundo["respuesta"]), ("listar", ""))

    def test_resolver_sobrescrito_recibe_el_diccionario_original_y_acepta_cero(self):
        for clase in (XindeX, Over_Main):
            with self.subTest(clase=clase.__name__):
                menu, _ = crear_indice(clase=clase)
                with patch.object(menu, "get_xindex", return_value=0) as resolver:
                    with patch("builtins.input", return_value="fuera del ejemplo"):
                        resultado = menu.xavier_get_dicc_respuesta(
                            menu.get_menudvd("Principal"), [],
                        )
                self.assertEqual(resultado, {"pre": None, "respuesta": "fuera del ejemplo",
                                              "pos": None, "xindex": 0})
                self.assertIs(resolver.call_args.kwargs["dicc_respuesta"], resultado)
                self.assertEqual(set(resultado), {"pre", "respuesta", "pos", "xindex"})

    def test_descomposicion_sobrescrita_se_sigue_utilizando(self):
        menu, _ = crear_indice()
        with patch.object(menu, "descomponer_cadena_guion", return_value=(2, 5)) as rango:
            with patch("builtins.input", return_value="1-3"):
                resultado = menu.xavier_get_dicc_respuesta(menu.get_menudvd("Principal"))
        self.assertEqual(resultado, {"pre": 2, "respuesta": "-", "pos": 5, "xindex": None})
        # La consulta doble ya existia; se preserva el contrato del metodo sobrescribible.
        self.assertEqual(rango.call_count, 2)

    def test_fallos_del_resolver_y_del_interprete_no_se_ocultan(self):
        menu, _ = crear_indice()
        for metodo, texto, error in (
            ("get_xindex", "a", RuntimeError("fallo del resolver")),
            ("descomponer_cadena_guion", "1-3", KeyboardInterrupt()),
        ):
            with self.subTest(metodo=metodo):
                with patch.object(menu, metodo, side_effect=error):
                    with patch("builtins.input", return_value=texto):
                        with self.assertRaises(type(error)) as capturado:
                            menu.xavier_get_dicc_respuesta(menu.get_menudvd("Principal"))
                self.assertIs(capturado.exception, error)

    def test_conversion_de_rango_conserva_el_aviso_y_los_errores_de_tipo(self):
        menu, _ = crear_indice()
        limite = sys.get_int_max_str_digits()
        if limite:
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                self.assertIsNone(menu.descomponer_cadena_guion("9" * (limite + 1) + "-1"))
            self.assertTrue(salida.getvalue().startswith("Error: "))
        with self.assertRaises(TypeError):
            menu.descomponer_cadena_guion(None)

    def test_interprete_independiente_no_carga_ni_utiliza_terminal_o_motor(self):
        codigo = """
import contextlib
import io
import sys
from unittest.mock import patch
from XindeX.interprete_comandos import InterpreteComandos
assert 'XindeX.classXindeX' not in sys.modules
assert 'XindeX.Franky' not in sys.modules
assert 'XindeX.gestor_procesos' not in sys.modules
salida = io.StringIO()
with contextlib.redirect_stdout(salida), patch('builtins.input', side_effect=AssertionError):
    interprete = InterpreteComandos()
    tipo, datos = interprete.interpretar_simple('a1', ['?', '<<<'])
assert tipo == 'indice'
assert datos == {'pre': None, 'respuesta': 'a1', 'pos': None, 'xindex': None}
assert salida.getvalue() == ''
"""
        resultado = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-c", codigo], cwd=RAIZ,
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)


if __name__ == "__main__":
    unittest.main()
