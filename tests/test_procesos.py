"""Procesos reales y breves para verificar el gestor y la API de Over_Main."""

import contextlib
import io
import multiprocessing
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest.mock import Mock, patch

from XindeX.classXindeX import Over_Main
from XindeX.gestor_procesos import GestorProcesos


RAIZ = Path(__file__).resolve().parents[1]


def trabajo_breve(segundos, listo=None, finalizado=None):
    if listo is not None:
        listo.set()
    time.sleep(segundos)
    if finalizado is not None:
        finalizado.set()


def segundo_trabajo_breve(segundos, listo=None):
    if listo is not None:
        listo.set()
    time.sleep(segundos)


def tarea_menu_corta():
    time.sleep(3)


def tarea_menu_larga():
    time.sleep(4)


class PruebasProcesos(unittest.TestCase):
    def setUp(self):
        # Usar spawn tambien en sistemas donde no sea el modo predeterminado.
        self.contexto = multiprocessing.get_context("spawn")
        parche = patch(
            "XindeX.gestor_procesos.multiprocessing.Process", self.contexto.Process
        )
        parche.start()
        self.addCleanup(parche.stop)

    def cuidar(self, proceso):
        self.addCleanup(self.limpiar, proceso)
        return proceso

    @staticmethod
    def limpiar(proceso):
        if proceso.pid is not None:
            if proceso.is_alive():
                proceso.terminate()
            proceso.join(timeout=5)
            if proceso.is_alive():
                proceso.kill()
                proceso.join(timeout=5)

    def iniciar(self, gestor, funcion=trabajo_breve, demonio=False, segundos=4):
        listo = self.contexto.Event()
        proceso = self.cuidar(gestor.lanzar(funcion, demonio, segundos, listo))
        self.assertTrue(listo.wait(timeout=10), "El trabajador no llego a arrancar.")
        return proceso

    def test_finalizacion_natural_con_argumentos_y_listado_de_estados(self):
        gestor = GestorProcesos()
        listo, finalizado = self.contexto.Event(), self.contexto.Event()
        proceso = self.cuidar(gestor.lanzar(
            trabajo_breve, False, 2, listo, finalizado=finalizado
        ))
        self.assertTrue(listo.wait(timeout=10))
        estado = gestor.listar()[0]
        self.assertEqual(estado["nombre"], "trabajo_breve")
        self.assertEqual(estado["pid"], proceso.pid)
        self.assertTrue(estado["vivo"])
        self.assertFalse(estado["demonio"])
        proceso.join(timeout=8)
        self.assertFalse(proceso.is_alive())
        self.assertEqual(proceso.exitcode, 0)
        self.assertTrue(finalizado.is_set())
        self.assertFalse(gestor.listar()[0]["vivo"])
        self.assertIs(gestor.procesos["trabajo_breve"], proceso)

    def test_no_duplica_una_funcion_viva(self):
        gestor = GestorProcesos()
        proceso = self.iniciar(gestor)
        self.assertIsNone(gestor.lanzar(trabajo_breve, False, 4))
        self.assertEqual(len(gestor.procesos), 1)
        self.assertIs(gestor.procesos["trabajo_breve"], proceso)
        gestor.detener("trabajo_breve")

    def test_detencion_por_nombre_pid_y_pid_escrito_como_texto(self):
        for identificacion in ("nombre", "pid", "texto"):
            with self.subTest(identificacion=identificacion):
                gestor = GestorProcesos()
                proceso = self.iniciar(gestor)
                identificador = {
                    "nombre": "trabajo_breve",
                    "pid": proceso.pid,
                    "texto": str(proceso.pid),
                }[identificacion]
                resultado = gestor.detener(identificador)
                self.assertEqual(resultado["estado"], "detenido")
                self.assertFalse(proceso.is_alive())
                self.assertIsNotNone(proceso.exitcode)
                self.assertEqual(gestor.detener(identificador)["estado"], "terminado")
                self.assertIn("trabajo_breve", gestor.procesos)

    def test_identificadores_ausentes_no_intentan_detener_otros_procesos(self):
        gestor = GestorProcesos()
        for identificador in ("ausente", 999999999):
            with self.subTest(identificador=identificador):
                self.assertEqual(gestor.detener(identificador)["estado"], "ausente")
        menu = Over_Main()
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertIsNone(menu.detener_proceso(proceso="ausente"))
            self.assertIsNone(menu.detener_proceso(proceso=999999999))
        self.assertIn("No se encontró el proceso", salida.getvalue())
        self.assertIn("PID 999999999 NOT FOUND", salida.getvalue())

    def test_una_funcion_terminada_se_puede_lanzar_de_nuevo(self):
        gestor = GestorProcesos()
        primero = self.iniciar(gestor, segundos=2)
        primero.join(timeout=8)
        self.assertFalse(primero.is_alive())
        segundo = self.iniciar(gestor)
        self.assertIsNot(primero, segundo)
        self.assertIs(gestor.procesos["trabajo_breve"], segundo)
        gestor.detener("trabajo_breve")

    def test_api_publica_conserva_retorno_argumentos_terminal_y_registro_asignable(self):
        menu = Over_Main()
        registro = {}
        menu.dicc_procesos = registro
        listo, finalizado = self.contexto.Event(), self.contexto.Event()
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            resultado = menu.lanzar_proceso(
                trabajo_breve, False, True, 2, listo, finalizado=finalizado
            )
            proceso = self.cuidar(registro["trabajo_breve"])
            self.assertTrue(listo.wait(timeout=10))
            self.assertIsNone(menu.lanzar_proceso(trabajo_breve, False, False, 4))
            self.assertIsNone(menu.listar_procesos())
        self.assertIsNone(resultado)
        self.assertIs(menu.dicc_procesos, registro)
        self.assertIn("ya está en ejecución", salida.getvalue())
        self.assertIn(str(proceso.pid), salida.getvalue())
        self.assertIn("Vivo", salida.getvalue())
        proceso.join(timeout=8)
        self.assertEqual(proceso.exitcode, 0)
        self.assertTrue(finalizado.is_set())
        with contextlib.redirect_stdout(salida):
            menu.listar_procesos()
        self.assertIn("Terminado", salida.getvalue())

    def test_menus_independientes_conservan_sus_flags_y_registros(self):
        uno, otro = Over_Main(), Over_Main()
        self.assertIsNot(uno.dicc_procesos, otro.dicc_procesos)
        listo_uno, listo_otro = self.contexto.Event(), self.contexto.Event()
        with contextlib.redirect_stdout(io.StringIO()):
            uno.lanzar_proceso(trabajo_breve, True, False, 4, listo_uno)
            p_uno = self.cuidar(uno.dicc_procesos["trabajo_breve"])
            otro.lanzar_proceso(trabajo_breve, False, False, 4, listo_otro)
            p_otro = self.cuidar(otro.dicc_procesos["trabajo_breve"])
            self.assertTrue(listo_uno.wait(timeout=10))
            self.assertTrue(listo_otro.wait(timeout=10))
            self.assertTrue(p_uno.daemon)
            self.assertFalse(p_otro.daemon)
            uno.detener_proceso(proceso=p_uno.pid)
            self.assertFalse(p_uno.is_alive())
            self.assertTrue(p_otro.is_alive())
            otro.detener_proceso(proceso=p_otro.pid)

    def test_detener_todos_exige_confirmacion_y_acepta_cancelacion(self):
        menu = Over_Main()
        listos = [self.contexto.Event(), self.contexto.Event()]
        with contextlib.redirect_stdout(io.StringIO()):
            menu.lanzar_proceso(trabajo_breve, False, False, 4, listos[0])
            primero = self.cuidar(menu.dicc_procesos["trabajo_breve"])
            menu.lanzar_proceso(segundo_trabajo_breve, False, False, 4, listos[1])
            segundo = self.cuidar(menu.dicc_procesos["segundo_trabajo_breve"])
            self.assertTrue(all(listo.wait(timeout=10) for listo in listos))
            for respuesta in (None, {"S": "n"}):
                with patch("XindeX.classXindeX.Sdata.get_data", return_value=respuesta):
                    menu.detener_all_procesos()
                self.assertTrue(primero.is_alive())
                self.assertTrue(segundo.is_alive())
            with patch("XindeX.classXindeX.Sdata.get_data", return_value={"S": "s"}):
                self.assertIsNone(menu.detener_proceso(proceso=""))
        self.assertFalse(primero.is_alive())
        self.assertFalse(segundo.is_alive())
        self.assertEqual(len(menu.dicc_procesos), 2)

    def test_fallo_al_arrancar_conserva_el_comportamiento_publico(self):
        menu = Over_Main()
        proceso = Mock()
        proceso.start.side_effect = OSError("arranque rechazado")
        salida = io.StringIO()
        with patch("XindeX.gestor_procesos.multiprocessing.Process",
                   return_value=proceso) as fabrica:
            with contextlib.redirect_stdout(salida):
                self.assertIsNone(menu.lanzar_proceso(trabajo_breve, False, False, 2))
        self.assertEqual(menu.dicc_procesos, {})
        self.assertIn("arranque rechazado", salida.getvalue())
        fabrica.assert_called_once_with(
            target=trabajo_breve, daemon=False, args=(2,), kwargs={}
        )

    def test_comandos_del_menu_arrancan_listan_y_detienen_procesos_reales(self):
        menu = Over_Main(b_mode_all=True)
        menu.addX(
            titulo="Procesos", padre=None,
            lst_items=[("Corta", tarea_menu_corta), ("Larga", tarea_menu_larga)],
        )
        salida = io.StringIO()
        try:
            with contextlib.redirect_stdout(salida):
                with patch("builtins.input", side_effect=[
                    "=>a", "[b]", "list",
                    "stop tarea_menu_corta", "kill tarea_menu_larga", "<<<",
                ]):
                    menu.mystyca(titulo="Procesos")
        finally:
            for proceso in menu.dicc_procesos.values():
                self.cuidar(proceso)
        self.assertIn("Listado de procesos", salida.getvalue())
        self.assertIn("Detenido", salida.getvalue())
        self.assertFalse(menu.dicc_procesos["tarea_menu_corta"].daemon)
        self.assertTrue(menu.dicc_procesos["tarea_menu_larga"].daemon)
        self.assertTrue(all(not p.is_alive() for p in menu.dicc_procesos.values()))

    def test_importar_el_gestor_no_importa_la_interfaz(self):
        programa = (
            "import sys; from XindeX.gestor_procesos import GestorProcesos; "
            "assert 'XindeX.classXindeX' not in sys.modules; "
            "assert 'XindeX.Franky' not in sys.modules; "
            "assert 'XindeX.dato_seguro' not in sys.modules; "
            "assert GestorProcesos().listar() == []"
        )
        resultado = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-c", programa],
            capture_output=True, cwd=RAIZ, timeout=15,
        )
        self.assertEqual(resultado.returncode, 0,
                         resultado.stderr.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    unittest.main()
