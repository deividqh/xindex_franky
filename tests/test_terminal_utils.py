"""Limpieza de terminal sin ejecutar comandos sobre la consola de pruebas."""

import subprocess
import unittest
from unittest.mock import Mock, patch

from XindeX.dato_seguro import terminal_utils


class LimpiezaTerminal(unittest.TestCase):
    def setUp(self):
        # Sustituir las referencias del modulo evita cambiar os.name globalmente.
        self.sistema = self.enterContext(patch.object(terminal_utils, 'os'))
        self.sistema.name = 'posix'
        self.sistema.environ = {'TERM': 'xterm-256color'}
        self.runtime = self.enterContext(patch.object(terminal_utils, 'sys'))
        self.salida = Mock(spec=['isatty'])
        self.salida.isatty.return_value = True
        self.runtime.stdout = self.salida
        self.buscar = self.enterContext(patch.object(
            terminal_utils.shutil, 'which', return_value='/usr/bin/clear',
        ))
        self.ejecutar = self.enterContext(patch.object(terminal_utils.subprocess, 'run'))

    def test_windows_con_terminal_conserva_cls(self):
        self.sistema.name = 'nt'
        self.assertIsNone(terminal_utils.limpiar_terminal())
        self.sistema.system.assert_called_once_with('cls')
        self.buscar.assert_not_called()
        self.ejecutar.assert_not_called()

    def test_ubuntu_con_terminal_utiliza_clear_disponible_sin_shell(self):
        self.assertIsNone(terminal_utils.limpiar_terminal())
        self.buscar.assert_called_once_with('clear')
        self.ejecutar.assert_called_once_with(
            ['/usr/bin/clear'], check=False, stderr=subprocess.DEVNULL,
        )
        self.sistema.system.assert_not_called()

    def test_salida_redirigida_o_ausente_no_ejecuta_comandos(self):
        for plataforma in ('nt', 'posix'):
            with self.subTest(plataforma=plataforma):
                self.sistema.name = plataforma
                self.runtime.stdout = self.salida
                self.salida.isatty.return_value = False
                self.assertIsNone(terminal_utils.limpiar_terminal())
                self.runtime.stdout = None
                self.assertIsNone(terminal_utils.limpiar_terminal())
        self.sistema.system.assert_not_called()
        self.buscar.assert_not_called()
        self.ejecutar.assert_not_called()

    def test_unix_sin_term_util_o_sin_clear_omite_la_limpieza(self):
        for entorno in ({}, {'TERM': ''}, {'TERM': '   '}, {'TERM': 'dumb'}, {'TERM': 'DUMB'}):
            with self.subTest(entorno=entorno):
                self.sistema.environ = entorno
                self.assertIsNone(terminal_utils.limpiar_terminal())
        self.buscar.assert_not_called()
        self.sistema.environ = {'TERM': 'xterm'}
        self.buscar.return_value = None
        self.assertIsNone(terminal_utils.limpiar_terminal())
        self.buscar.assert_called_once_with('clear')
        self.ejecutar.assert_not_called()
        self.sistema.system.assert_not_called()

    def test_fallos_del_sistema_y_del_comando_no_impiden_continuar(self):
        for plataforma, operacion in (
            ('nt', self.sistema.system), ('posix', self.buscar), ('posix', self.ejecutar),
        ):
            with self.subTest(plataforma=plataforma, operacion=operacion):
                self.sistema.name = plataforma
                operacion.side_effect = OSError('limpieza no disponible')
                self.assertIsNone(terminal_utils.limpiar_terminal())
                operacion.side_effect = None
        self.sistema.name = 'nt'
        self.sistema.system.return_value = 1
        self.assertIsNone(terminal_utils.limpiar_terminal())
        self.sistema.name = 'posix'
        self.ejecutar.return_value = subprocess.CompletedProcess(['/usr/bin/clear'], 1)
        self.assertIsNone(terminal_utils.limpiar_terminal())

    def test_ctrl_c_y_fallos_ajenos_a_oserror_se_propagan(self):
        self.sistema.name = 'nt'
        for error in (KeyboardInterrupt(), RuntimeError('fallo de programacion')):
            with self.subTest(error=type(error).__name__):
                self.sistema.system.side_effect = error
                with self.assertRaises(type(error)) as capturado:
                    terminal_utils.limpiar_terminal()
                self.assertIs(capturado.exception, error)


class DelegacionLimpieza(unittest.TestCase):
    def test_vista_delega_y_conserva_su_retorno(self):
        from XindeX.vista_terminal import VistaTerminal

        with patch('XindeX.vista_terminal.limpiar_terminal', return_value=42) as limpiar:
            self.assertIsNone(VistaTerminal.limpiar())
        limpiar.assert_called_once_with()

    def test_arranque_delega_y_conserva_carga_apertura_y_retorno(self):
        from XindeX.many_menus import Many_Menus

        gestor = Many_Menus()
        acciones, retorno = object(), object()
        with patch('XindeX.many_menus.multiprocessing.freeze_support') as preparar:
            with patch('XindeX.many_menus.limpiar_terminal') as limpiar:
                with patch.object(gestor, 'cargar_menus') as cargar:
                    with patch.object(gestor, 'abrir_menu', return_value=retorno) as abrir:
                        self.assertIs(gestor.ejecutar_menu('menu.txt', acciones), retorno)
        preparar.assert_called_once_with()
        limpiar.assert_called_once_with()
        cargar.assert_called_once_with('menu.txt', acciones)
        abrir.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
