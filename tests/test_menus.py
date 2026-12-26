import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from colorama import Fore, Style

from XindeX.classXindeX import Over_Main
from XindeX.many_menus import Many_Menus
from XindeX.preparador_menu import ErrorMenu, Preparador_Menu


RAIZ = Path(__file__).resolve().parents[1]


def saludar():
    return "hola"


class CasoMenu(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.archivo = Path(temporal.name) / "menu.txt"

    def escribir(self, texto):
        self.archivo.write_text(texto, encoding="utf-8")
        return self.archivo

    def cargar(self, texto, acciones=None, **configuracion):
        gestor = Many_Menus(**configuracion)
        with contextlib.redirect_stdout(io.StringIO()):
            gestor.cargar_menus(self.escribir(texto), acciones)
        return gestor


class PruebasPreparador(CasoMenu):
    def test_encabezado_opcional_usa_la_misma_estructura(self):
        sin = Preparador_Menu(self.escribir("Padre\n    Hijo >>> saludar")).cargar()
        con = Preparador_Menu(self.escribir("[Menu]\nPadre\n    Hijo >>> saludar")).cargar()
        for datos in (sin, con):
            for nivel in datos["Menu"]["niveles"]:
                nivel.pop("lineas")
        self.assertEqual(sin["Menu"]["niveles"], con["Menu"]["niveles"])

    def test_acciones_vacias_y_nombres_se_conservan_como_datos(self):
        datos = Preparador_Menu(self.escribir(
            "Sin accion\nVacia >>> \nNormal >>> saludar\nPendiente >>> falta()"
        )).cargar()
        self.assertEqual(datos["Menu"]["niveles"][0]["lst_items"], [
            ("Sin accion", None), ("Vacia", None),
            ("Normal", "saludar"), ("Pendiente", "falta()"),
        ])

    def test_niveles_preparados_con_padres_y_lineas(self):
        datos = Preparador_Menu(self.escribir(
            "[Uno]\nA\n    B\n        C\n    D\nE\n    F\n[Dos]\nG"
        )).cargar()
        niveles = datos["Uno"]["niveles"]
        self.assertEqual(len(niveles), 4)
        self.assertEqual(niveles[0]["lst_items"], [("A", None), ("E", None)])
        self.assertEqual(niveles[1]["lst_items"], [("B", None), ("D", None)])
        self.assertEqual(niveles[2]["padre"], niveles[1]["titulo"])
        self.assertEqual(niveles[2]["ipadre"], "B")
        self.assertEqual(niveles[3]["ipadre"], "E")
        self.assertEqual(niveles[1]["lineas"], [3, 5])
        self.assertEqual(list(datos), ["Uno", "Dos"])

    def test_tabuladores_y_alineacion_no_cambian_la_accion(self):
        datos = Preparador_Menu(self.escribir(
            "Padre\n\tHijo\t >>>\t saludar"
        )).cargar()
        self.assertEqual(
            datos["Menu"]["niveles"][1]["lst_items"], [("Hijo", "saludar")]
        )

    def test_sangria_invalida_descarta_la_rama_y_recupera_el_nivel(self):
        preparador = Preparador_Menu(self.escribir(
            "Padre\n  Roto\n        Descendiente\nOtro\n    Correcto"
        ))
        niveles = preparador.cargar()["Menu"]["niveles"]
        self.assertEqual(niveles[0]["lst_items"], [("Padre", None), ("Otro", None)])
        self.assertEqual(niveles[1]["lst_items"], [("Correcto", None)])
        self.assertEqual(niveles[1]["ipadre"], "Otro")
        self.assertEqual(len(preparador.avisos), 2)

    def test_salto_de_nivel_no_adopta_un_padre_incorrecto(self):
        preparador = Preparador_Menu(self.escribir(
            "A\n        Salto\n            Hijo\nB\n    Valido"
        ))
        niveles = preparador.cargar()["Menu"]["niveles"]
        self.assertEqual(niveles[1]["ipadre"], "B")
        self.assertEqual(niveles[1]["lst_items"], [("Valido", None)])
        self.assertEqual(len(preparador.avisos), 2)

    def test_errores_del_documento_tienen_archivo_y_linea(self):
        casos = [
            "[Uno]\nA\n[uno]\nB",
            "A\na",
            "[Incompleta",
            "  [Seccion]",
            "[]",
            ">>> saludar",
            "Opcion >>> [Sin cierre",
            "Opcion >>> []",
            "Opcion >>> [Otra]\n    Hijo",
        ]
        for texto in casos:
            with self.subTest(texto=texto):
                with self.assertRaises(ErrorMenu) as error:
                    Preparador_Menu(self.escribir(texto)).cargar()
                self.assertIn(str(self.archivo), str(error.exception))
                self.assertIn("Linea:", str(error.exception))

    def test_archivo_ausente_vacio_o_no_utf8(self):
        with self.assertRaisesRegex(ErrorMenu, "No se encontro"):
            Preparador_Menu(self.archivo).cargar()
        with self.assertRaisesRegex(ErrorMenu, "vacio"):
            Preparador_Menu(self.escribir("  \n\t")).cargar()
        self.archivo.write_bytes(b"\xff")
        with self.assertRaisesRegex(ErrorMenu, "No se pudo leer"):
            Preparador_Menu(self.archivo).cargar()

    def test_recargar_el_preparador_reinicia_su_estado(self):
        preparador = Preparador_Menu(self.escribir("Uno\n  Roto"))
        preparador.cargar()
        self.escribir("[Dos]\nValido")
        self.assertEqual(list(preparador.cargar()), ["Dos"])
        self.assertEqual(preparador.avisos, [])

    def test_importar_el_preparador_no_importa_el_motor(self):
        resultado = subprocess.run(
            [sys.executable, "-c",
             "import sys; import XindeX.preparador_menu; "
             "assert 'XindeX.classXindeX' not in sys.modules"],
            cwd=RAIZ, capture_output=True, timeout=15,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)


class PruebasManyMenus(CasoMenu):
    def test_composicion_objetos_independientes_y_configuracion_comun(self):
        gestor = self.cargar(
            "[Principal]\nAbrir >>> [Otra]\n[Otra]\nAccion",
            tipo_index="A", b_mode_all=False, b_loop=False,
        )
        self.assertNotIsInstance(gestor, Over_Main)
        self.assertEqual(gestor.principal, "Principal")
        self.assertEqual(list(gestor.menus), ["Principal", "Otra"])
        uno, otro = gestor.menus.values()
        self.assertIsInstance(uno, Over_Main)
        self.assertIsNot(uno, otro)
        self.assertEqual(otro.get_tipo_index(), uno.get_tipo_index())
        self.assertFalse(otro.get_b_mode_all())
        self.assertFalse(otro.get_b_loop())
        self.assertIsNot(uno.dicc_procesos, otro.dicc_procesos)

    def test_errores_de_acciones_avisan_y_asocian_none(self):
        acciones = SimpleNamespace(saludar=saludar, dato=7)
        salida = io.StringIO()
        gestor = Many_Menus()
        with contextlib.redirect_stdout(salida):
            gestor.cargar_menus(self.escribir(
                "Sin\nVacia >>>\nFalta >>> inexistente\nDato >>> dato\nBien >>> saludar"
            ), acciones)
        menu = gestor.menus["Menu"].get_menudvd("Menu")
        self.assertEqual(menu.lst_funciones, [None, None, None, None, saludar])
        self.assertEqual(len(gestor.avisos), 2)
        for detalle in (str(self.archivo), "Linea: 3", "Error:", "Accion: 'inexistente'"):
            self.assertIn(detalle, salida.getvalue())

    def test_sin_modulo_las_referencias_siguen_funcionando(self):
        gestor = self.cargar("[A]\nFuncion >>> saludar\nIr >>> [b]\n[B]\nSin")
        funciones = gestor.menus["A"].get_menudvd("A").lst_funciones
        self.assertIsNone(funciones[0])
        self.assertTrue(callable(funciones[1]))
        self.assertEqual(gestor.get_padres("B"), ["A"])

    def test_antecesores_compartidos_sin_duplicados(self):
        gestor = self.cargar(
            "[Principal]\nVentas >>> [Ventas]\nOtra venta >>> [ventas]\n"
            "Informes >>> [Informes]\n[Ventas]\nClientes >>> [Clientes]\n"
            "[Informes]\nClientes >>> [Clientes]\n[Clientes]\nConsultar"
        )
        self.assertEqual(gestor.get_padres("clientes"), ["Ventas", "Informes"])
        self.assertEqual(
            gestor.get_padres("Clientes", todos=True), ["Ventas", "Informes", "Principal"]
        )
        self.assertEqual(gestor.get_padres("Principal", todos=True), [])
        copia = gestor.get_padres("Ventas")
        copia.clear()
        self.assertEqual(gestor.get_padres("Ventas"), ["Principal"])
        with self.assertRaises(ErrorMenu):
            gestor.get_padres("No existe")

    def test_relacion_conserva_la_opcion_y_el_nivel_de_origen(self):
        gestor = self.cargar("[A]\nGrupo\n    Abrir >>> [B]\n[B]\nAccion")
        relacion = gestor.relaciones[0]
        self.assertEqual(relacion["origen"], "A")
        self.assertEqual(relacion["destino"], "B")
        self.assertEqual(relacion["nivel"], "A__submenu_1")
        self.assertEqual(relacion["opcion"], "Abrir")
        self.assertEqual(relacion["linea"], 3)

    def test_ciclos_se_rechazan_antes_de_crear_objetos(self):
        for texto in (
            "[A]\nIr >>> [A]",
            "[A]\nIr >>> [B]\n[B]\nVolver >>> [A]",
            "[Principal]\nSin\n[A]\nIr >>> [B]\n[B]\nIr >>> [A]",
        ):
            with self.subTest(texto=texto):
                with patch("XindeX.many_menus.Over_Main") as constructor:
                    with self.assertRaisesRegex(ErrorMenu, "referencia circular"):
                        Many_Menus().cargar_menus(self.escribir(texto))
                    constructor.assert_not_called()

    def test_destino_ausente_y_seccion_vacia_permiten_continuar(self):
        gestor = self.cargar(
            "[A]\nPendiente >>> [Ausente]\nIr >>> [Vacia]\n[Vacia]\n[Aislada]\nSin"
        )
        self.assertIsNone(gestor.menus["A"].get_menudvd("A").lst_funciones[0])
        vacia = gestor.menus["Vacia"].get_menudvd("Vacia")
        self.assertIn("sin contenido", vacia.lst_items[0])
        self.assertEqual(vacia.lst_funciones, [None])
        self.assertTrue(any("no es accesible" in aviso for aviso in gestor.avisos))

    def test_abrir_y_regresar_restaura_menu_activo_y_contexto(self):
        acciones = SimpleNamespace(configuracion="intacta")
        original = vars(acciones).copy()
        gestor = self.cargar("[A]\nIr >>> [B]\n[B]\nSin", acciones)
        principal, hijo = gestor.menus["A"], gestor.menus["B"]
        principal.ruta_presentacion = ("Anterior",)
        hijo.ruta_presentacion = ("Otro", "B")
        abrir_hijo = principal.get_menudvd("A").lst_funciones[0]

        def dentro_hijo(**kwargs):
            self.assertEqual(vars(acciones), original)
            self.assertEqual(gestor.ruta_actual, ["A", "B"])
            self.assertEqual(gestor.menu_actual, "B")
            self.assertEqual(hijo.ruta_presentacion, ("A", "B"))
            return "regreso"

        def dentro_principal(**kwargs):
            self.assertEqual(vars(acciones), original)
            self.assertEqual(gestor.menu_actual, "A")
            self.assertEqual(principal.ruta_presentacion, ("A",))
            for _ in range(2):
                self.assertEqual(abrir_hijo(), "regreso")
                self.assertEqual(gestor.menu_actual, "A")
                self.assertEqual(vars(acciones), original)
                self.assertEqual(gestor.ruta_actual, ["A"])
                self.assertEqual(hijo.ruta_presentacion, ("Otro", "B"))
            return True

        with patch.object(principal, "mystyca", side_effect=dentro_principal):
            with patch.object(hijo, "mystyca", side_effect=dentro_hijo) as mostrar:
                self.assertTrue(gestor.abrir_menu())
                self.assertEqual(mostrar.call_count, 2)
        self.assertEqual(vars(acciones), original)
        self.assertIsNone(gestor.menu_actual)
        self.assertEqual(gestor.ruta_actual, [])
        self.assertEqual(principal.ruta_presentacion, ("Anterior",))
        self.assertEqual(hijo.ruta_presentacion, ("Otro", "B"))

    def test_acciones_sin_atributos_modificables_permiten_navegar_y_ejecutar(self):
        ejecuciones = []

        class Acciones:
            __slots__ = ()

            def registrar(self):
                ejecuciones.append(gestor.menu_actual)

        acciones = Acciones()
        gestor = self.cargar(
            "[Principal]\nAbrir >>> [Hija]\n[Hija]\nRegistrar >>> registrar",
            acciones,
        )
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", side_effect=["a", "a", "<<<", "<<<"]):
                self.assertTrue(gestor.abrir_menu())
        self.assertEqual(ejecuciones, ["Hija"])
        self.assertIsNone(gestor.menu_actual)
        self.assertEqual(gestor.ruta_actual, [])
        self.assertEqual(gestor.menus["Hija"].ruta_presentacion, ())

    def test_excepcion_restaura_ruta_y_no_modifica_acciones(self):
        acciones = SimpleNamespace()
        gestor = self.cargar("[A]\nIr >>> [B]\n[B]\nSin", acciones)
        principal, hijo = gestor.menus["A"], gestor.menus["B"]
        abrir_hijo = principal.get_menudvd("A").lst_funciones[0]
        with patch.object(principal, "mystyca", side_effect=lambda **kwargs: abrir_hijo()):
            with patch.object(hijo, "mystyca", side_effect=ValueError("fallo")):
                with self.assertRaisesRegex(ValueError, "fallo"):
                    gestor.abrir_menu()
        self.assertEqual(vars(acciones), {})
        self.assertEqual(gestor.ruta_actual, [])
        self.assertEqual(principal.ruta_presentacion, ())
        self.assertEqual(hijo.ruta_presentacion, ())

    def test_texto_de_entrada_sigue_la_ruta_real_y_colorea_solo_el_actual(self):
        gestor = self.cargar(
            "[Asignaturas]\nCiencias >>> [Ciencias]\nHumanidades >>> [Humanidades]\n"
            "[Ciencias]\nIA >>> [IA]\n[Humanidades]\nIA >>> [IA]\n[IA]\nSin"
        )
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", side_effect=[
                "a", "a", "<<<", "<<<", "b", "a", "<<<", "<<<", "<<<"
            ]) as entrada:
                gestor.abrir_menu()

        principal = f"■ {Fore.LIGHTGREEN_EX}(Asignaturas){Style.RESET_ALL} INTRO___ "
        ciencias = f"■ (Asignaturas) {Fore.LIGHTGREEN_EX}(Ciencias){Style.RESET_ALL} INTRO___ "
        humanidades = f"■ (Asignaturas) {Fore.LIGHTGREEN_EX}(Humanidades){Style.RESET_ALL} INTRO___ "
        ia_ciencias = f"■ (Asignaturas) (Ciencias) {Fore.LIGHTGREEN_EX}(IA){Style.RESET_ALL} INTRO___ "
        ia_humanidades = f"■ (Asignaturas) (Humanidades) {Fore.LIGHTGREEN_EX}(IA){Style.RESET_ALL} INTRO___ "
        self.assertEqual([llamada.args[0] for llamada in entrada.call_args_list], [
            principal, ciencias, ia_ciencias, ciencias, principal,
            humanidades, ia_humanidades, humanidades, principal,
        ])
        self.assertEqual(gestor.menus["IA"].get_menudvd("IA").titulo, "IA")
        self.assertTrue(all(menu.ruta_presentacion == () for menu in gestor.menus.values()))

    def test_se_impide_reabrir_o_recargar_un_menu_activo(self):
        gestor = self.cargar("Sin")

        def dentro(**kwargs):
            with self.assertRaisesRegex(ErrorMenu, "ya esta activa"):
                gestor.abrir_menu()
            with self.assertRaisesRegex(ErrorMenu, "recargar"):
                gestor.cargar_menus(self.archivo)

        with patch.object(gestor.menus["Menu"], "mystyca", side_effect=dentro):
            gestor.abrir_menu()

    def test_instancias_y_recargas_no_mezclan_sus_diccionarios(self):
        primero = self.cargar("Uno")
        segundo = self.cargar("[Dos]\nDos")
        self.assertEqual(list(primero.menus), ["Menu"])
        self.assertEqual(list(segundo.menus), ["Dos"])
        primero.cargar_menus(self.escribir("[Tres]\nTres"))
        self.assertEqual(primero.padres, {"Tres": []})
        self.assertEqual(primero.principal, "Tres")

    def test_abrir_sin_cargar_informa_del_problema(self):
        with self.assertRaisesRegex(ErrorMenu, "No hay menus cargados"):
            Many_Menus().abrir_menu()

    def test_ejemplos_del_proyecto_se_construyen_con_acciones_de_prueba(self):
        for archivo in ("menu.txt", "menu_interactivo.txt"):
            with self.subTest(archivo=archivo):
                secciones = Preparador_Menu(RAIZ / archivo).cargar()
                acciones = SimpleNamespace(**{
                    accion: saludar
                    for seccion in secciones.values()
                    for nivel in seccion["niveles"]
                    for _, accion in nivel["lst_items"]
                    if accion and not accion.startswith("[")
                })
                gestor = Many_Menus()
                with contextlib.redirect_stdout(io.StringIO()):
                    gestor.cargar_menus(RAIZ / archivo, acciones)
                self.assertEqual(gestor.avisos, [])
                for nombre, menu in gestor.menus.items():
                    self.assertIn(nombre, menu.dicc_xgenx)


class PruebasEjecucion(CasoMenu):
    def test_error_de_accion_muestra_traceback_y_continua_en_la_misma_seccion(self):
        estados = []

        def fallar():
            raise FileNotFoundError("ventas.csv")

        def continuar():
            estados.append((list(gestor.ruta_actual), gestor.menus[gestor.menu_actual]))

        acciones = SimpleNamespace(fallar=fallar, continuar=continuar)
        gestor = self.cargar(
            "[Principal]\nAbrir >>> [Acciones]\n[Acciones]\n"
            "Falla >>> fallar\nContinuar >>> continuar",
            acciones,
        )
        salida, errores = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
            with patch("builtins.input", side_effect=["a", "a", "b", "<<<", "<<<"]):
                self.assertTrue(gestor.abrir_menu())
        self.assertIn("Error al ejecutar 'Falla' en el menu 'Acciones'", salida.getvalue())
        self.assertIn("Traceback (most recent call last)", errores.getvalue())
        self.assertIn("in fallar", errores.getvalue())
        self.assertIn("FileNotFoundError: ventas.csv", errores.getvalue())
        self.assertEqual(estados, [
            (["Principal", "Acciones"], gestor.menus["Acciones"])
        ])
        self.assertEqual(gestor.ruta_actual, [])
        self.assertEqual(vars(acciones), {"fallar": fallar, "continuar": continuar})

    def test_ctrl_c_al_pedir_datos_cancela_la_accion_y_permite_otra(self):
        from XindeX.dato_seguro import Sdata

        pasos = []

        def pedir_datos():
            try:
                Sdata.get_data(
                    key_dict="archivo", tipo=str,
                    msg_entrada="Ruta del archivo", permite_nulo=False,
                )
                pasos.append("dato obtenido")
            finally:
                pasos.append("limpieza")

        def continuar():
            pasos.append(list(gestor.ruta_actual))

        gestor = self.cargar(
            "Pedir >>> pedir_datos\nContinuar >>> continuar",
            SimpleNamespace(pedir_datos=pedir_datos, continuar=continuar),
        )
        salida, errores = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
            with patch("builtins.input", side_effect=["a", KeyboardInterrupt(), "b", "<<<"]):
                gestor.abrir_menu()
        self.assertEqual(pasos, ["limpieza", ["Menu"]])
        self.assertIn("Operacion cancelada.", salida.getvalue())
        self.assertEqual(errores.getvalue(), "")
        self.assertEqual(gestor.ruta_actual, [])

    def test_ctrl_c_en_el_principal_sale_sin_traceback(self):
        gestor = self.cargar("Sin accion")
        salida, errores = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
            with patch("builtins.input", side_effect=KeyboardInterrupt()):
                self.assertTrue(gestor.abrir_menu())
        self.assertIn("Saliendo del menu actual.", salida.getvalue())
        self.assertEqual(errores.getvalue(), "")
        self.assertEqual(gestor.ruta_actual, [])
        self.assertEqual(gestor.menus["Menu"].ruta_presentacion, ())

    def test_ctrl_c_en_una_seccion_regresa_y_restaura_el_contexto(self):
        contextos = []

        def comprobar():
            contextos.append((list(gestor.ruta_actual), gestor.menus[gestor.menu_actual]))

        acciones = SimpleNamespace(comprobar=comprobar)
        gestor = self.cargar(
            "[Principal]\nAbrir >>> [Hija]\nComprobar >>> comprobar\n[Hija]\nSin",
            acciones,
        )
        errores = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errores):
            with patch("builtins.input", side_effect=[
                "a", KeyboardInterrupt(), "b", KeyboardInterrupt()
            ]):
                gestor.abrir_menu()
        self.assertEqual(contextos, [(["Principal"], gestor.menus["Principal"])])
        self.assertEqual(vars(acciones), {"comprobar": comprobar})
        self.assertEqual(gestor.ruta_actual, [])
        self.assertEqual(gestor.menus["Hija"].ruta_presentacion, ())
        self.assertEqual(errores.getvalue(), "")

    def test_los_fallos_del_motor_se_propagan(self):
        gestor = self.cargar("Accion >>> saludar", SimpleNamespace(saludar=saludar))
        menu = gestor.menus["Menu"]
        with patch.object(
            menu, "get_list_padres_mystyca", side_effect=RuntimeError("fallo del motor")
        ):
            with self.assertRaisesRegex(RuntimeError, "fallo del motor"):
                menu.terminator_executor(
                    dicc_respuesta={"pre": None, "pos": None, "respuesta": "a", "xindex": 0},
                    titulo_menu="Menu",
                )

    def test_system_exit_de_una_accion_no_se_oculta(self):
        def terminar():
            raise SystemExit(7)

        gestor = self.cargar("Terminar >>> terminar", SimpleNamespace(terminar=terminar))
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", return_value="a"):
                with self.assertRaises(SystemExit) as error:
                    gestor.abrir_menu()
        self.assertEqual(error.exception.code, 7)
        self.assertEqual(gestor.ruta_actual, [])

    def test_otros_errores_de_entrada_no_se_convierten_en_ctrl_c(self):
        gestor = self.cargar("Sin")
        for error in (EOFError("fin de entrada"), RuntimeError("fallo de lectura")):
            with self.subTest(error=type(error).__name__):
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch("builtins.input", side_effect=error):
                        with self.assertRaises(type(error)):
                            gestor.abrir_menu()
                self.assertEqual(gestor.ruta_actual, [])

    def test_fallo_de_arranque_muestra_el_traceback_completo(self):
        resultado = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-c",
             "import sys; from XindeX.many_menus import Many_Menus; "
             "Many_Menus().ejecutar_menu(archivo_menu=sys.argv[1])",
             str(self.archivo)],
            text=True, encoding="utf-8", capture_output=True, cwd=RAIZ, timeout=15,
        )
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("Traceback (most recent call last)", resultado.stderr)
        self.assertIn("ErrorMenu", resultado.stderr)
        self.assertIn("No se encontro el archivo", resultado.stderr)
        self.assertNotIn("SystemExit", resultado.stderr)

    def test_ctrl_c_durante_el_arranque_se_propaga(self):
        gestor = Many_Menus()
        with patch("XindeX.many_menus.multiprocessing.freeze_support"):
            with patch("XindeX.many_menus.limpiar_terminal"):
                with patch.object(gestor, "cargar_menus", side_effect=KeyboardInterrupt()):
                    with self.assertRaises(KeyboardInterrupt):
                        gestor.ejecutar_menu(archivo_menu=self.archivo)

    def test_interrogacion_conserva_su_consulta_de_definiciones(self):
        gestor = self.cargar("Accion >>> saludar", SimpleNamespace(saludar=saludar))
        menu = gestor.menus["Menu"]
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("XindeX.vista_terminal.limpiar_terminal"):
                with patch.object(menu, "imprimir_mystyca_definiciones") as mostrar:
                    with patch("builtins.input", side_effect=["?", "<<<"]):
                        gestor.abrir_menu()
        mostrar.assert_called_once_with(
            menu_dvd=menu.get_menudvd("Menu"),
            lista_m_i_l_a_n_p_i_f=menu.lst__men_itm_lev_ape_name_padr_ipadr_func,
        )


class PruebasEntrada(unittest.TestCase):
    def test_over_main_independiente_muestra_el_titulo_local_en_verde_claro(self):
        menu = Over_Main()
        menu.addX(titulo="Local", padre=None, lst_items=[("Sin", None)])
        with contextlib.redirect_stdout(io.StringIO()):
            with patch("builtins.input", return_value="<<<") as entrada:
                menu.mystyca(titulo="Local")
        entrada.assert_called_once_with(
            f"■ {Fore.LIGHTGREEN_EX}(Local){Style.RESET_ALL} INTRO___ "
        )
        self.assertEqual(menu.ruta_presentacion, ())

    def test_importar_main_no_arranca_el_menu(self):
        with patch("XindeX.many_menus.Many_Menus") as gestor:
            import main
            self.assertEqual(main.ARCHIVO_MENU.parent, RAIZ)
            gestor.assert_not_called()

    def test_main_navega_entre_secciones_desde_otro_directorio(self):
        entorno = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        with tempfile.TemporaryDirectory() as directorio:
            resultado = subprocess.run(
                [sys.executable, "-X", "utf8", str(RAIZ / "main.py")],
                input="a\n<<<\nb\n<<<\n<<<\n",
                text=True, encoding="utf-8", capture_output=True,
                cwd=directorio, env=entorno, timeout=30,
            )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Humanidades", resultado.stdout)
        self.assertIn("Ciencias", resultado.stdout)
        self.assertNotIn("Traceback", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
