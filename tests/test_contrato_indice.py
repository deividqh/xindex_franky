"""Referencia del motor con acciones propias, independiente de los ejemplos del usuario."""

import contextlib
import io
import re
import unittest
from unittest.mock import patch

from XindeX.classXindeX import Over_Main, XindeX


def crear_indice(clase=Over_Main, tipo_index="a", b_mode_all=True, b_loop=True):
    ejecuciones = []

    def grupo():
        ejecuciones.append("Grupo")

    def uno():
        ejecuciones.append("Uno")

    def dos():
        ejecuciones.append("Dos")

    def libre():
        ejecuciones.append("Libre")

    menu = clase(tipo_index=tipo_index, b_mode_all=b_mode_all, b_loop=b_loop)
    menu.addX(
        titulo="Principal", padre=None,
        lst_items=[("Grupo", grupo), ("Libre", libre)],
    )
    menu.addX(
        titulo="Hijo", padre="Principal", ipadre="Grupo",
        lst_items=[("Uno", uno), ("Dos", dos)],
    )
    return menu, ejecuciones


class ContratoIndice(unittest.TestCase):
    def test_indices_actuales_por_formato(self):
        formatos = {
            "a": ["a", "a.1", "a.2", "b"],
            "A": ["A", "A.1", "A.2", "B"],
            "1": ["1", "1.1", "1.2", "2"],
            # Se registra el comportamiento actual, sin reinterpretar estos valores.
            "a1": ["A", "A.1", "A.2", "B"],
            "1a": ["A", "A.1", "A.2", "B"],
            "A1": ["A", "A.1", "A.2", "B"],
            "1A": ["A", "A.1", "A.2", "B"],
        }
        for tipo, esperado in formatos.items():
            with self.subTest(tipo=tipo):
                menu, _ = crear_indice(tipo_index=tipo)
                menu.load_modulo_gentico_x(titulo="Principal")
                self.assertEqual(menu.lst_opts_ok, esperado)

    def test_sintaxis_actual_devuelve_las_mismas_respuestas(self):
        casos = [
            ("a1", None, "a1", None, 1),
            ("a.1", None, "a.1", None, 1),
            ("**a", "**", "a", None, 0),
            ("=>a1", "=>", "a1", None, 1),
            ("[a1]", "[", "a1", "]", 1),
            ("=a1", "=", "a1", None, 1),
            ("1-3", 1, "-", 3, None),
            ('"uno"', '"', "uno", '"', None),
            ("list", "list", "", None, None),
            ("stop 1234", "stop", " 1234", None, None),
        ]
        casos.extend((control, None, control, None, None)
                     for control in ("?", "??", "help", "<", "#", "@", "$"))
        menu, _ = crear_indice()
        menu.load_modulo_gentico_x(titulo="Principal")
        for texto, pre, respuesta, pos, indice in casos:
            with self.subTest(texto=texto):
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch("builtins.input", side_effect=[texto, "<<<"]):
                        resultado = menu.xavier_get_dicc_respuesta(
                            menu_dvd=menu.menu_dvd,
                            lista_m_i_l_a_n_p_i_f=menu.lst__men_itm_lev_ape_name_padr_ipadr_func,
                        )
                self.assertEqual(resultado, {
                    "pre": pre, "respuesta": respuesta, "pos": pos, "xindex": indice,
                })

    def test_loop_false_devuelve_indice_sin_ejecutar_la_accion(self):
        for clase in (XindeX, Over_Main):
            with self.subTest(clase=clase.__name__):
                menu, ejecuciones = crear_indice(clase=clase, b_loop=False)
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch("builtins.input", return_value="a1"):
                        resultado = menu.mystyca(titulo="Principal")
                self.assertEqual(resultado, 1)
                self.assertEqual(ejecuciones, [])

    def test_loop_true_ejecuta_y_devuelve_true_al_salir(self):
        menu, ejecuciones = crear_indice()
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", side_effect=["a1", "b", "<<<"]):
                resultado = menu.mystyca(titulo="Principal")
        self.assertIs(resultado, True)
        self.assertEqual(ejecuciones, ["Uno", "Libre"])

    def test_modo_directorio_solo_impide_la_accion_del_padre(self):
        for modo, esperado in ((True, ["Grupo", "Uno"]), (False, ["Uno"])):
            with self.subTest(b_mode_all=modo):
                menu, ejecuciones = crear_indice(b_mode_all=modo)
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch("builtins.input", side_effect=["a", "a1", "<<<"]):
                        menu.mystyca(titulo="Principal")
                self.assertEqual(ejecuciones, esperado)

    def test_mystyca_utiliza_los_metodos_del_objeto_over_main(self):
        menu, ejecuciones = crear_indice()
        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(menu, "xavier_get_dicc_respuesta",
                              wraps=menu.xavier_get_dicc_respuesta) as leer:
                with patch.object(menu, "terminator_executor",
                                  wraps=menu.terminator_executor) as ejecutar:
                    with patch("builtins.input", side_effect=["b", "<<<"]):
                        menu.mystyca(titulo="Principal")
        self.assertEqual(leer.call_count, 2)
        self.assertEqual(ejecutar.call_count, 1)
        self.assertEqual(ejecuciones, ["Libre"])

    def test_predeterminados_de_las_clases_se_conservan(self):
        self.assertTrue(XindeX().get_b_mode_all())
        self.assertFalse(Over_Main().get_b_mode_all())


class RestauracionSubmenus(unittest.TestCase):
    def preparar(self):
        menu, ejecuciones = crear_indice()
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", return_value="<<<"):
                menu.mystyca(titulo="Principal", head_datapush="Cabecera padre", pad_x=4)
        return menu, ejecuciones

    def comprobar_padre(self, menu):
        self.assertEqual(menu.menu_dvd.titulo, "Principal")
        self.assertEqual(menu.head_datapush, "Cabecera padre")
        self.assertEqual(menu.pad_x, 4)
        self.assertEqual(menu.lst_opts_ok, ["a", "a.1", "a.2", "b"])
        self.assertEqual(menu.lst_keys, ["Grupo", "Uno", "Dos", "Libre"])

    def test_salida_normal_recompone_y_redibuja_el_padre(self):
        menu, _ = self.preparar()
        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(menu, "load_modulo_impresion_x",
                              wraps=menu.load_modulo_impresion_x) as dibujar:
                with patch("builtins.input", return_value="<<<"):
                    self.assertIsNone(menu.begin_asterisco(titulo_menu="Hijo"))
        self.comprobar_padre(menu)
        self.assertEqual(
            [llamada.kwargs["menu_dvd"].titulo for llamada in dibujar.call_args_list],
            ["Hijo", "Principal"],
        )

    def test_submenus_anidados_recuperan_su_nivel_y_ejecutan_la_opcion_correcta(self):
        menu, ejecuciones = crear_indice()
        menu.addX(
            titulo="Nieto", padre="Hijo", ipadre="Uno", lst_items=[("Final", None)]
        )
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", side_effect=[
                "**a", "**a", "<<<", "<<<", "b", "<<<"
            ]) as entrada:
                menu.mystyca(titulo="Principal", head_datapush="Cabecera padre", pad_x=4)
        titulos = [
            re.search(r"\(([^()]*)\)", llamada.args[0]).group(1)
            for llamada in entrada.call_args_list
        ]
        self.assertEqual(titulos, [
            "Principal", "Hijo", "Nieto", "Hijo", "Principal", "Principal"
        ])
        self.assertEqual(ejecuciones, ["Libre"])
        self.assertEqual(menu.menu_dvd.titulo, "Principal")
        self.assertEqual(menu.head_datapush, "Cabecera padre")

    def test_ctrl_c_en_la_entrada_del_submenu_regresa_al_padre(self):
        menu, _ = self.preparar()
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", side_effect=KeyboardInterrupt()):
                menu.begin_asterisco(titulo_menu="Hijo")
        self.comprobar_padre(menu)

    def test_error_al_abrir_restaura_el_estado_sin_ocultar_la_excepcion(self):
        for error in (RuntimeError("dibujo fallido"), KeyboardInterrupt(), SystemExit(3)):
            with self.subTest(error=type(error).__name__):
                menu, _ = self.preparar()
                tablero, definiciones = menu.F_RANK_Y, menu.F_RANK_Y_DEF
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch.object(menu, "load_modulo_impresion_x",
                                      side_effect=error) as dibujar:
                        with self.assertRaises(type(error)) as capturado:
                            menu.begin_asterisco(titulo_menu="Hijo")
                self.assertIs(capturado.exception, error)
                self.comprobar_padre(menu)
                self.assertIs(menu.F_RANK_Y, tablero)
                self.assertIs(menu.F_RANK_Y_DEF, definiciones)
                self.assertEqual(dibujar.call_count, 1)

    def test_error_despues_de_abrir_conserva_los_procesos_y_permite_reutilizar_el_menu(self):
        menu, ejecuciones = self.preparar()
        abrir = menu.mystyca
        trabajo = object()
        error = ValueError("fallo despues de abrir")

        def abrir_y_fallar(**parametros):
            with patch("builtins.input", return_value="<<<"):
                abrir(**parametros)
            menu.pad_x = 99
            menu.dicc_procesos["trabajo"] = trabajo
            raise error

        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(menu, "mystyca", side_effect=abrir_y_fallar):
                with self.assertRaises(ValueError) as capturado:
                    menu.begin_asterisco(titulo_menu="Hijo")
        self.assertIs(capturado.exception, error)
        self.comprobar_padre(menu)
        self.assertIs(menu.dicc_procesos["trabajo"], trabajo)
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", side_effect=["b", "<<<"]):
                menu.mystyca(titulo="Principal")
        self.assertEqual(ejecuciones, ["Libre"])

    def test_fallo_al_reconstruir_el_padre_no_deja_tableros_del_hijo(self):
        menu, _ = self.preparar()
        tablero, definiciones = menu.F_RANK_Y, menu.F_RANK_Y_DEF
        dibujar = menu.load_modulo_impresion_x
        error = RuntimeError("no se pudo redibujar el padre")

        def dibujar_o_fallar(**parametros):
            if parametros["menu_dvd"].titulo == "Principal":
                raise error
            return dibujar(**parametros)

        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(menu, "load_modulo_impresion_x", side_effect=dibujar_o_fallar):
                with patch("builtins.input", return_value="<<<"):
                    with self.assertRaises(RuntimeError) as capturado:
                        menu.begin_asterisco(titulo_menu="Hijo")
        self.assertIs(capturado.exception, error)
        self.comprobar_padre(menu)
        self.assertIs(menu.F_RANK_Y, tablero)
        self.assertIs(menu.F_RANK_Y_DEF, definiciones)

    def test_reconstruccion_incompleta_recupera_el_estado_anterior(self):
        menu, _ = self.preparar()
        tablero = menu.F_RANK_Y
        dibujar = menu.load_modulo_impresion_x

        def dibujar_o_devolver_none(**parametros):
            if parametros["menu_dvd"].titulo == "Principal":
                menu.F_RANK_Y = None
                return None
            return dibujar(**parametros)

        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(menu, "load_modulo_impresion_x",
                              side_effect=dibujar_o_devolver_none):
                with patch("builtins.input", return_value="<<<"):
                    menu.begin_asterisco(titulo_menu="Hijo")
        self.comprobar_padre(menu)
        self.assertIs(menu.F_RANK_Y, tablero)

    def test_los_cambios_de_configuracion_de_una_accion_permanecen(self):
        menu = Over_Main(b_mode_all=True)

        def cambiar():
            menu.set_style(tipo_index="A", b_mode_all=False)

        menu.addX(
            titulo="Principal", padre=None, lst_items=[("Grupo", None), ("Libre", None)]
        )
        menu.addX(
            titulo="Hijo", padre="Principal", ipadre="Grupo", lst_items=[("Cambiar", cambiar)]
        )
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", return_value="<<<"):
                menu.mystyca(titulo="Principal")
            with patch("builtins.input", side_effect=["a", "<<<"]):
                menu.begin_asterisco(titulo_menu="Hijo")
        self.assertEqual(menu.get_tipo_index(), "A")
        self.assertFalse(menu.get_b_mode_all())
        self.assertEqual(menu.lst_opts_ok, ["A", "A.1", "B"])
        self.assertEqual(menu.menu_dvd.titulo, "Principal")


if __name__ == "__main__":
    unittest.main()
