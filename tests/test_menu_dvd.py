"""Compatibilidad del modelo extraido, sus imports y sus objetos serializados."""

import contextlib
import io
from pathlib import Path
import pickle
import subprocess
import sys
import unittest

from XindeX.classXindeX import MenuDvd as MenuDvdCompatible, Over_Main, XindeX
from XindeX.menu_dvd import MenuDvd


RAIZ = Path(__file__).resolve().parents[1]


def accion_prueba():
    return "resultado"


class CompatibilidadMenuDvd(unittest.TestCase):
    def test_import_antiguo_y_nuevo_son_la_misma_clase_y_conservan_la_herencia(self):
        self.assertIs(MenuDvdCompatible, MenuDvd)
        self.assertEqual(XindeX.__bases__, (MenuDvd,))
        self.assertEqual(Over_Main.__bases__, (XindeX,))
        indice = Over_Main()
        nivel = indice.addX(
            titulo="Principal", padre=None, lst_items=[("Ejecutar", accion_prueba)]
        )
        self.assertIsInstance(nivel, MenuDvdCompatible)
        self.assertIsInstance(indice, MenuDvd)
        self.assertEqual(indice.valid_unpack([("Ejecutar", accion_prueba)]),
                         (["Ejecutar"], [accion_prueba]))

    def test_construccion_conserva_las_referencias_y_asociaciones(self):
        items = ["Ejecutar", "Sin accion"]
        funciones = [accion_prueba, None]
        menu = MenuDvdCompatible(
            titulo="Principal", lst_items=items, lst_funciones=funciones
        )
        self.assertIs(menu.lst_items, items)
        self.assertIs(menu.lst_funciones, funciones)
        self.assertEqual(menu.lst_index_rltv, [0, 1])
        self.assertIs(menu.dicc_menu["Ejecutar"], accion_prueba)
        self.assertIsNone(menu.dicc_menu["Sin accion"])
        self.assertEqual(menu.dicc_menu["Ejecutar"](), "resultado")

    def test_acciones_opcionales_acceso_y_representacion(self):
        menu = MenuDvd(titulo="Ejemplo", lst_items=["Uno", "Dos"])
        self.assertEqual(menu.lst_funciones, [None, None])
        self.assertEqual(menu.get_item(indice=0), "Uno")
        self.assertEqual(menu.get_item(indice=1), "Dos")
        self.assertIsNone(menu.get_item(indice=-1))
        self.assertIsNone(menu.get_item(indice=2))
        self.assertEqual(str(menu), "Titulo=> Ejemplo Items =>['Uno', 'Dos']")

    def test_validacion_conserva_callable_none_y_los_rechazos_actuales(self):
        menu = MenuDvd(titulo="Prueba", lst_items=[])
        for datos in (
            [("Ejecutar", accion_prueba), ("Sin", None)],
            (("Ejecutar", accion_prueba), ("Sin", None)),
        ):
            self.assertEqual(menu.valid_unpack(datos),
                             (["Ejecutar", "Sin"], [accion_prueba, None]))
        for datos in (
            None, "Opcion", [(123, None)], [("Opcion", 7)],
            [("Opcion", None, "sobrante")],
        ):
            with self.subTest(datos=datos):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(menu.valid_unpack(datos), (None, None))

    def test_normalizacion_conserva_los_retornos_y_efectos_en_las_listas(self):
        menu = MenuDvd(titulo="Prueba", lst_items=[])
        iguales = [None]
        self.assertIs(menu.igualar_listas(["Uno"], iguales), iguales)
        corta = [accion_prueba]
        ampliada = menu.igualar_listas(
            listaKeys=["Uno", "Dos"], listaToReLong=corta, valorRelleno=None
        )
        self.assertEqual(ampliada, [accion_prueba, None])
        self.assertEqual(corta, [accion_prueba])
        larga = [accion_prueba, None]
        self.assertIs(menu.igualar_listas(["Uno"], larga), larga)
        self.assertEqual(larga, [accion_prueba])

    def test_style_conserva_el_mensaje_y_su_valor_por_defecto(self):
        menu = MenuDvd(titulo="Prueba", lst_items=[])
        menu.style(entradilla_data_user="Elige una opcion: ")
        self.assertEqual(menu.entradilla_data_user, "Elige una opcion: ")
        menu.style(entradilla_data_user=None)
        self.assertEqual(menu.entradilla_data_user, "\nIntro Opt ..... ")

    def test_pickle_actual_y_antiguo_se_leen_en_un_interprete_nuevo(self):
        menu = MenuDvd(titulo="Persistido", lst_items=["Uno", "Dos"])
        actual = pickle.dumps(menu, protocol=0)
        referencia_nueva = b"cXindeX.menu_dvd\nMenuDvd\n"
        self.assertIn(referencia_nueva, actual)
        antiguo = actual.replace(
            referencia_nueva, b"cXindeX.classXindeX\nMenuDvd\n", 1
        )
        programa = (
            "import pickle, sys; from XindeX.menu_dvd import MenuDvd; "
            "menu = pickle.loads(sys.stdin.buffer.read()); "
            "assert type(menu) is MenuDvd; "
            "assert menu.titulo == 'Persistido'; "
            "assert menu.lst_items == ['Uno', 'Dos']; "
            "assert menu.lst_funciones == [None, None]"
        )
        for formato, datos in (("nuevo", actual), ("antiguo", antiguo)):
            with self.subTest(formato=formato):
                resultado = subprocess.run(
                    [sys.executable, "-B", "-X", "utf8", "-c", programa],
                    input=datos, capture_output=True, cwd=RAIZ, timeout=15,
                )
                self.assertEqual(resultado.returncode, 0,
                                 resultado.stderr.decode("utf-8", errors="replace"))

    def test_el_modelo_se_importa_sin_cargar_el_motor_ni_franky(self):
        programa = (
            "import sys; from XindeX.menu_dvd import MenuDvd; "
            "assert 'XindeX.classXindeX' not in sys.modules; "
            "assert 'XindeX.Franky' not in sys.modules; "
            "menu = MenuDvd(titulo='Aislado', lst_items=['Uno']); "
            "assert menu.lst_funciones == [None]"
        )
        resultado = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-c", programa],
            capture_output=True, cwd=RAIZ, timeout=15,
        )
        self.assertEqual(resultado.returncode, 0,
                         resultado.stderr.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    unittest.main()
