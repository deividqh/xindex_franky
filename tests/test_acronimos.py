"""Acronimos de seccion: datos del TXT, identidad y ruta visible."""

import contextlib
import io
from types import SimpleNamespace
from unittest.mock import patch
import unittest

from colorama import Fore, Style

from test_menus import CasoMenu
from XindeX.preparador_menu import ErrorMenu, Preparador_Menu


DOCUMENTO = """[Asignaturas] AS Asig
Humanidades >>> [Humanidades]
Ciencias >>> [Ciencias]

[Humanidades] As Hum
Historia
    Historia Medieval

[Ciencias] as Cien
Fisica
    Inteligencia A. >>> [IA]

[IA]
Inteligencia Artificial
"""


class AcronimosPreparador(CasoMenu):
    def test_palabra_clave_sin_distinguir_mayusculas(self):
        for palabra in ('AS', 'As', 'as', 'aS'):
            with self.subTest(palabra=palabra):
                datos = Preparador_Menu(self.escribir(f'[Tema] {palabra} Abrev\nOpcion')).cargar()
                self.assertEqual(list(datos), ['Tema'])
                self.assertEqual(datos['Tema']['acronimo'], 'Abrev')
                self.assertEqual(datos['Tema']['niveles'][0]['titulo'], 'Tema')

    def test_as_ausente_o_vacio_y_raiz_implicita_no_tienen_acronimo(self):
        for sufijo in ('', ' AS', ' as   ', '\taS\t  '):
            with self.subTest(sufijo=sufijo):
                preparador = Preparador_Menu(self.escribir(f'[Tema]{sufijo}\nOpcion'))
                datos = preparador.cargar()
                self.assertIsNone(datos['Tema']['acronimo'])
                self.assertEqual(preparador.avisos, [])
        datos = Preparador_Menu(self.escribir('Opcion')).cargar()
        self.assertIsNone(datos['Menu']['acronimo'])

    def test_todo_el_texto_posterior_es_el_acronimo_incluido_as(self):
        for encabezado, esperado in (
            ('[Tema] as as', 'as'),
            ('[Tema] AS Hum  y Ciencias AS otras', 'Hum  y Ciencias AS otras'),
            ('[Tema]\taS\t  Letras y Ciencias  \t', 'Letras y Ciencias'),
        ):
            with self.subTest(encabezado=encabezado):
                datos = Preparador_Menu(self.escribir(encabezado + '\nOpcion')).cargar()
                self.assertEqual(datos['Tema']['acronimo'], esperado)

    def test_as_en_el_texto_de_una_opcion_no_define_un_acronimo(self):
        datos = Preparador_Menu(self.escribir(
            '[Tema] AS T\nOpcion AS Op\n    Hijo AS H'
        )).cargar()
        niveles = datos['Tema']['niveles']
        self.assertEqual(niveles[0]['lst_items'], [('Opcion AS Op', None)])
        self.assertEqual(niveles[1]['lst_items'], [('Hijo AS H', None)])
        self.assertTrue(all('acronimo' not in nivel for nivel in niveles))

    def test_no_se_admite_as_en_referencias_ni_encabezados_indentados(self):
        for texto, linea in (
            ('[A]\nIr >>> [B] AS Bee\n[B]\nOpcion', 2),
            ('[A]\nIr >>> [B] as\n[B]\nOpcion', 2),
            ('[A]\nOpcion\n    [B] AS Bee', 3),
        ):
            with self.subTest(texto=texto):
                with self.assertRaises(ErrorMenu) as error:
                    Preparador_Menu(self.escribir(texto)).cargar()
                self.assertIn(str(self.archivo), str(error.exception))
                self.assertIn(f'Linea: {linea}', str(error.exception))

    def test_nombres_invalidos_y_palabras_distintas_de_as_se_rechazan(self):
        for encabezado in ('[] AS Alias', '[Tema AS Alias', '[Tema] AX Alias', '[Tema] ASig'):
            with self.subTest(encabezado=encabezado):
                with self.assertRaises(ErrorMenu) as error:
                    Preparador_Menu(self.escribir(encabezado + '\nOpcion')).cargar()
                self.assertIn(str(self.archivo), str(error.exception))
                self.assertIn('Linea: 1', str(error.exception))


class AcronimosNavegacion(CasoMenu):
    def test_acronimos_repetidos_no_cambian_identidad_duplicados_o_ciclos(self):
        gestor = self.cargar('[A] AS X\nIr >>> [B]\n[B] as X\nOpcion')
        self.assertEqual(gestor.acronimos, {'A': 'X', 'B': 'X'})
        self.assertEqual(list(gestor.menus), ['A', 'B'])
        self.assertIsNot(gestor.menus['A'], gestor.menus['B'])
        self.assertEqual(gestor.principal, 'A')
        self.assertEqual(gestor.get_padres('B'), ['A'])
        for texto, mensaje in (
            ('[A] AS X\nOpcion\n[a] AS Y\nOtra', 'seccion repetida'),
            ('[A] AS X\nIr >>> [B]\n[B] AS X\nIr >>> [A]', 'referencia circular'),
        ):
            with self.subTest(texto=texto):
                with self.assertRaisesRegex(ErrorMenu, mensaje):
                    self.cargar(texto)

    def test_ruta_mixta_y_as_vacio_conservan_cabeceras_indices_y_verde(self):
        for encabezado in ('[IA]', '[IA] AS', '[IA] as  '):
            with self.subTest(encabezado=encabezado):
                gestor = self.cargar(DOCUMENTO.replace('\n[IA]\n', '\n' + encabezado + '\n'))
                with contextlib.redirect_stdout(io.StringIO()):
                    with patch('builtins.input', side_effect=[
                        'a', '<<<', 'b', 'a1', '<<<', '<<<', '<<<',
                    ]) as entrada:
                        self.assertTrue(gestor.abrir_menu())
                raiz = f'■ {Fore.LIGHTGREEN_EX}(Asig){Style.RESET_ALL} INTRO___ '
                hum = f'■ (Asig) {Fore.LIGHTGREEN_EX}(Hum){Style.RESET_ALL} INTRO___ '
                cien = f'■ (Asig) {Fore.LIGHTGREEN_EX}(Cien){Style.RESET_ALL} INTRO___ '
                ia = f'■ (Asig) (Cien) {Fore.LIGHTGREEN_EX}(IA){Style.RESET_ALL} INTRO___ '
                self.assertEqual([llamada.args[0] for llamada in entrada.call_args_list],
                                 [raiz, hum, raiz, cien, ia, cien, raiz])
                self.assertEqual(gestor.get_padres('IA', todos=True), ['Ciencias', 'Asignaturas'])
                self.assertEqual(gestor.menus['Ciencias'].lst_opts_ok, ['a', 'a.1'])
                for nombre, menu in gestor.menus.items():
                    self.assertEqual(menu.head_datapush, nombre)
                    self.assertEqual(menu.menu_dvd.titulo, nombre)
                    self.assertEqual(menu.ruta_presentacion, ())
                self.assertEqual(gestor.ruta_actual, [])

    def test_seccion_compartida_utiliza_la_ruta_real_recorrida(self):
        gestor = self.cargar(
            '[Asignaturas] AS R\nCiencias >>> [Ciencias]\nHumanidades >>> [Humanidades]\n'
            '[Ciencias] AS C\nIA >>> [IA]\n[Humanidades] AS H\nIA >>> [IA]\n'
            '[IA] AS I\nOpcion'
        )
        with contextlib.redirect_stdout(io.StringIO()):
            with patch('builtins.input', side_effect=[
                'a', 'a', '<<<', '<<<', 'b', 'a', '<<<', '<<<', '<<<',
            ]) as entrada:
                gestor.abrir_menu()
        prompts = [llamada.args[0] for llamada in entrada.call_args_list]
        self.assertEqual(prompts[2], f'■ (R) (C) {Fore.LIGHTGREEN_EX}(I){Style.RESET_ALL} INTRO___ ')
        self.assertEqual(prompts[6], f'■ (R) (H) {Fore.LIGHTGREEN_EX}(I){Style.RESET_ALL} INTRO___ ')
        self.assertEqual(gestor.get_padres('IA'), ['Ciencias', 'Humanidades'])
        self.assertEqual(gestor.ruta_actual, [])

    def test_recarga_e_instancias_no_conservan_acronimos_anteriores(self):
        uno = self.cargar('[A] AS X\nOpcion')
        otro = self.cargar('[A] AS Y\nOpcion')
        self.assertEqual(uno.acronimos, {'A': 'X'})
        self.assertEqual(otro.acronimos, {'A': 'Y'})
        self.assertIsNot(uno.acronimos, otro.acronimos)
        uno.cargar_menus(self.escribir('[A] AS\nOpcion'))
        self.assertEqual(uno.acronimos, {'A': None})
        uno.cargar_menus(self.escribir('Opcion'))
        self.assertEqual(uno.acronimos, {'Menu': None})
        self.assertEqual(otro.acronimos, {'A': 'Y'})

    def test_error_o_cancelacion_restauran_nombres_y_presentacion_anterior(self):
        for error in (RuntimeError('fallo de prueba'), KeyboardInterrupt()):
            with self.subTest(error=type(error).__name__):
                gestor = self.cargar('[A] AS aa\nIr >>> [B]\n[B] AS bb\nOpcion')
                principal, hijo = gestor.menus['A'], gestor.menus['B']
                principal.ruta_presentacion = ('Anterior A',)
                hijo.ruta_presentacion = ('Anterior B',)

                def dentro_hijo(**kwargs):
                    self.assertEqual(kwargs['titulo'], 'B')
                    self.assertEqual(kwargs['head_datapush'], 'B')
                    self.assertEqual(gestor.ruta_actual, ['A', 'B'])
                    self.assertEqual(hijo.ruta_presentacion, ('aa', 'bb'))
                    raise error

                def dentro_principal(**kwargs):
                    self.assertEqual(kwargs['titulo'], 'A')
                    self.assertEqual(principal.ruta_presentacion, ('aa',))
                    return gestor.abrir_menu('B')

                with patch.object(principal, 'mystyca', side_effect=dentro_principal):
                    with patch.object(hijo, 'mystyca', side_effect=dentro_hijo):
                        with self.assertRaises(type(error)) as capturado:
                            gestor.abrir_menu()
                self.assertIs(capturado.exception, error)
                self.assertEqual(gestor.ruta_actual, [])
                self.assertIsNone(gestor.menu_actual)
                self.assertEqual(principal.ruta_presentacion, ('Anterior A',))
                self.assertEqual(hijo.ruta_presentacion, ('Anterior B',))

    def test_acronimos_no_sustituyen_destinos_de_enlaces_o_consultas(self):
        gestor = self.cargar('[A] AS Raiz\nIr >>> [Corto]\n[Largo] AS Corto\nOpcion')
        self.assertIsNone(gestor.menus['A'].get_menudvd('A').lst_funciones[0])
        self.assertTrue(any('[Corto]' in aviso and 'no existe' in aviso for aviso in gestor.avisos))
        with self.assertRaises(ErrorMenu):
            gestor.abrir_menu('Corto')
        with self.assertRaises(ErrorMenu):
            gestor.get_padres('Corto')

    def test_acciones_conservan_su_caso_y_el_tratamiento_de_funciones_none(self):
        ejecuciones = []

        def Accion():
            ejecuciones.append('ok')

        gestor = self.cargar(
            '[Principal] aS P\nEjecutar >>> Accion\nSin\nPendiente >>> desconocida',
            SimpleNamespace(Accion=Accion),
        )
        funciones = gestor.menus['Principal'].get_menudvd('Principal').lst_funciones
        self.assertEqual(funciones, [Accion, None, None])
        with contextlib.redirect_stdout(io.StringIO()):
            with patch('builtins.input', side_effect=['a', 'b', 'c', '<<<']):
                gestor.abrir_menu()
        self.assertEqual(ejecuciones, ['ok'])


if __name__ == '__main__':
    unittest.main()
