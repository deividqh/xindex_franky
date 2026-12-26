"""Politica de ejecucion directa y limites de la delegacion desde Over_Main."""

import contextlib
import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_contrato_indice import crear_indice
from XindeX.classXindeX import Over_Main
from XindeX.ejecutor_acciones import EjecutorAcciones


RAIZ = Path(__file__).resolve().parents[1]


class EjecucionDirecta(unittest.TestCase):
    def setUp(self):
        self.ejecutor = EjecutorAcciones()
        self.salida, self.errores = io.StringIO(), io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.salida))
        self.enterContext(contextlib.redirect_stderr(self.errores))

    def test_accion_se_llama_una_vez_y_su_retorno_se_descarta(self):
        llamadas = []

        def calcular():
            llamadas.append('calcular')
            return 42

        self.assertIsNone(self.ejecutor.ejecutar(calcular, 'Calcular', 'Principal'))
        self.assertEqual(llamadas, ['calcular'])
        self.assertEqual(self.salida.getvalue(), '')
        self.assertEqual(self.errores.getvalue(), '')

    def test_none_no_ejecuta_ni_muestra_avisos(self):
        self.assertIsNone(self.ejecutor.ejecutar(None, 'Pendiente', 'Principal'))
        self.assertEqual(self.salida.getvalue(), '')
        self.assertEqual(self.errores.getvalue(), '')

    def test_error_conserva_contexto_cadena_de_excepciones_y_continuidad(self):
        pasos = []

        def fallo_interno():
            raise FileNotFoundError('datos.csv')

        def fallar():
            try:
                fallo_interno()
            except FileNotFoundError as origen:
                raise RuntimeError('No se pudo calcular') from origen

        self.assertIsNone(self.ejecutor.ejecutar(fallar, 'Calcular', 'Ciencias'))
        self.assertEqual(self.salida.getvalue(),
                         "\nError al ejecutar 'Calcular' en el menu 'Ciencias'.\n")
        errores = self.errores.getvalue()
        for texto in ('Traceback (most recent call last)', 'in fallo_interno',
                      'in fallar', 'FileNotFoundError: datos.csv',
                      'RuntimeError: No se pudo calcular'):
            self.assertIn(texto, errores)
        self.ejecutor.ejecutar(lambda: pasos.append('continuar'), 'Continuar', 'Ciencias')
        self.assertEqual(pasos, ['continuar'])

    def test_ctrl_c_ejecuta_finally_y_permite_otra_accion_sin_traceback(self):
        pasos = []

        def cancelar():
            try:
                raise KeyboardInterrupt()
            finally:
                pasos.append('limpieza')

        self.assertIsNone(self.ejecutor.ejecutar(cancelar, 'Pedir datos', 'Principal'))
        self.ejecutor.ejecutar(lambda: pasos.append('continuar'), 'Otra', 'Principal')
        self.assertEqual(pasos, ['limpieza', 'continuar'])
        self.assertEqual(self.salida.getvalue(), '\nOperacion cancelada.\n')
        self.assertEqual(self.errores.getvalue(), '')

    def test_system_exit_y_otras_baseexception_se_propagan_con_su_identidad(self):
        class FalloExterno(BaseException):
            pass

        for error in (SystemExit(7), FalloExterno('externo')):
            with self.subTest(error=type(error).__name__):
                def terminar():
                    raise error

                with self.assertRaises(type(error)) as capturado:
                    self.ejecutor.ejecutar(terminar, 'Salir', 'Principal')
                self.assertIs(capturado.exception, error)
        self.assertEqual(self.salida.getvalue(), '')
        self.assertEqual(self.errores.getvalue(), '')

    def test_fallo_al_mostrar_traceback_se_propaga(self):
        error = RuntimeError('fallo del diagnostico')

        def fallar():
            raise ValueError('fallo de accion')

        with patch('XindeX.ejecutor_acciones.traceback.print_exc', side_effect=error):
            with self.assertRaises(RuntimeError) as capturado:
                self.ejecutor.ejecutar(fallar, 'Falla', 'Principal')
        self.assertIs(capturado.exception, error)

    def test_importar_y_ejecutar_no_carga_el_motor_la_vista_ni_procesos(self):
        codigo = """
import sys
from XindeX.ejecutor_acciones import EjecutorAcciones
for nombre in ('classXindeX', 'vista_terminal', 'gestor_procesos', 'Franky', 'many_menus'):
    assert 'XindeX.' + nombre not in sys.modules
pasos = []
assert EjecutorAcciones().ejecutar(lambda: pasos.append('ok'), 'Prueba', 'Principal') is None
assert pasos == ['ok']
"""
        resultado = subprocess.run(
            [sys.executable, '-B', '-X', 'utf8', '-c', codigo], cwd=RAIZ,
            capture_output=True, text=True, encoding='utf-8', timeout=20,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout, '')
        self.assertEqual(resultado.stderr, '')


class DelegacionDesdeOverMain(unittest.TestCase):
    def preparar(self, **kwargs):
        menu, ejecuciones = crear_indice(**kwargs)
        menu.load_modulo_gentico_x(titulo='Principal')
        return menu, ejecuciones

    def test_delega_la_funcion_original_con_contexto_y_conserva_su_retorno(self):
        menu, ejecuciones = self.preparar()
        funcion = menu.lst__men_itm_lev_ape_name_padr_ipadr_func[1][7]
        with patch.object(menu._ejecutor_acciones, 'ejecutar', return_value=42) as ejecutar:
            self.assertIsNone(menu.terminator_executor(
                {'pre': None, 'respuesta': 'a1', 'pos': None, 'xindex': 1}, 'Principal',
            ))
        ejecutar.assert_called_once_with(funcion=funcion, opcion='Uno', titulo_menu='Principal')
        self.assertEqual(ejecuciones, [])

    def test_modo_directorio_y_opcion_none_se_resuelven_antes_de_delegar(self):
        menu, _ = self.preparar(b_mode_all=False)
        with patch.object(menu._ejecutor_acciones, 'ejecutar') as ejecutar:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertIsNone(menu.terminator_executor(
                    {'pre': None, 'respuesta': 'a', 'pos': None, 'xindex': 0}, 'Principal',
                ))
        ejecutar.assert_not_called()
        menu = Over_Main()
        menu.addX(titulo='Principal', padre=None, lst_items=[('Pendiente', None)])
        menu.load_modulo_gentico_x(titulo='Principal')
        with patch.object(menu._ejecutor_acciones, 'ejecutar') as ejecutar:
            self.assertIsNone(menu.terminator_executor(
                {'pre': None, 'respuesta': 'a', 'pos': None, 'xindex': 0}, 'Principal',
            ))
        ejecutar.assert_not_called()

    def test_procesos_conservan_su_callable_y_no_utilizan_el_ejecutor_directo(self):
        menu, ejecuciones = self.preparar()
        funcion = menu.lst__men_itm_lev_ape_name_padr_ipadr_func[1][7]
        for pre, pos, demonio in (('=>', None, False), ('[', ']', True)):
            with self.subTest(pre=pre):
                with patch.object(menu._ejecutor_acciones, 'ejecutar') as ejecutar:
                    with patch.object(menu, 'lanzar_proceso') as lanzar:
                        with contextlib.redirect_stdout(io.StringIO()):
                            menu.terminator_executor(
                                {'pre': pre, 'respuesta': 'a1', 'pos': pos, 'xindex': 1},
                                'Principal',
                            )
                lanzar.assert_called_once_with(proceso=funcion, demonio=demonio)
                ejecutar.assert_not_called()
        self.assertEqual(ejecuciones, [])

    def test_fallo_del_ejecutor_fuera_de_la_accion_se_propaga(self):
        menu, _ = self.preparar()
        error = RuntimeError('fallo del ejecutor')
        with patch.object(menu._ejecutor_acciones, 'ejecutar', side_effect=error):
            with self.assertRaises(RuntimeError) as capturado:
                menu.terminator_executor(
                    {'pre': None, 'respuesta': 'a1', 'pos': None, 'xindex': 1}, 'Principal',
                )
        self.assertIs(capturado.exception, error)


if __name__ == '__main__':
    unittest.main()
