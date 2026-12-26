"""Interpretacion del texto de entrada sin leer terminal ni consultar menus."""

import re


class InterpreteComandos:
    """Separa comandos utilizando las reglas actuales que le pasa el motor.

    No conserva configuracion ni conoce opciones validas, acciones o procesos.
    Recibe el texto ya recortado por el lector y devuelve (tipo, datos).
    datos conserva las cuatro claves pre, respuesta, pos y xindex; es None
    para salir o ignorar una entrada. El motor resuelve los comandos de tipo
    indice y decide que hacer con los demas.

    Ejemplo:
        interprete = InterpreteComandos()
        tipo, datos = interprete.interpretar_simple('a1', ['?', '<<<'])
        # tipo == 'indice'; datos['respuesta'] == 'a1'; datos['xindex'] is None
    """

    @staticmethod
    def _respuesta(texto, pre=None, pos=None):
        """Crea un resultado independiente. Ejemplo: interprete._respuesta('a1', '=>')."""
        return {"pre": pre, "respuesta": texto, "pos": pos, "xindex": None}

    def interpretar_simple(self, texto, directas, salir="<<<"):
        """Interpreta controles e indices con el comportamiento de XindeX.

        Ejemplo: interprete.interpretar_simple('?', ['?', '<<<']).
        Una entrada vacia sigue siendo candidata a indice en la clase base.
        """
        if texto in directas:
            if texto == salir:
                return "salir", None
            return "directa", self._respuesta(texto)
        return "indice", self._respuesta(texto)

    def _separar_envoltorio(self, texto, apertura, cierre):
        """Conserva el corte original, incluso con envoltorios incompletos.

        Ejemplo: interprete._separar_envoltorio('[a1]', '[', ']').
        El llamador comprueba antes startswith y endswith.
        """
        pre = texto[:len(apertura)]
        respuesta = texto[len(pre):-len(cierre)]
        pos = texto[len(pre) + len(respuesta):]
        return self._respuesta(respuesta, pre, pos)

    def interpretar(self, texto, *, directas, prefijos_indice, prefijos_procesos,
                    envoltorio_proceso, envoltorio_busqueda, descomponer_rango,
                    marca_rango="-", salir="<<<"):
        """Interpreta la sintaxis avanzada respetando la precedencia existente.

        Las listas se consultan en orden y no se copian ni se normalizan.
        descomponer_rango es el metodo del motor, para conservar sus posibles
        sobrescrituras y el tratamiento actual de errores numericos.

        Ejemplo, con las reglas que ya utiliza un Over_Main:
            tipo, datos = interprete.interpretar(
                '=>a1', directas=menu.RESP_ACCION_DIRECTA,
                prefijos_indice=menu.RESP_BEGINNERS,
                prefijos_procesos=menu.RESP_PROCESOS,
                envoltorio_proceso=menu.RESP_BACKGROUND,
                envoltorio_busqueda=menu.RESP_LIKE_STR,
                descomponer_rango=menu.descomponer_cadena_guion,
                marca_rango=menu.FROM_TO,
            )
        """
        if texto == "":
            return "ignorar", None
        tipo, datos = self.interpretar_simple(texto, directas, salir)
        if tipo != "indice":
            return tipo, datos
        for prefijo in prefijos_indice:
            if texto.startswith(prefijo):
                return "indice", self._respuesta(texto[len(prefijo):], prefijo)
        for prefijo in prefijos_procesos:
            if texto.startswith(prefijo):
                return "proceso", self._respuesta(texto[len(prefijo):], prefijo)
        if texto.startswith(envoltorio_proceso[0]) and texto.endswith(envoltorio_proceso[1]):
            return "indice", self._separar_envoltorio(
                texto, envoltorio_proceso[0], envoltorio_proceso[1],
            )
        if texto.startswith(envoltorio_busqueda[0]) and texto.endswith(envoltorio_busqueda[1]):
            return "busqueda", self._separar_envoltorio(
                texto, envoltorio_busqueda[0], envoltorio_busqueda[1],
            )
        if descomponer_rango(cadena=texto) is not None:
            # La doble consulta forma parte del comportamiento anterior del hook.
            limites = descomponer_rango(cadena=texto)
            if limites is not None:
                return "rango", self._respuesta(marca_rango, limites[0], limites[1])
            return "ignorar", None
        return tipo, datos

    @staticmethod
    def partes_rango(cadena):
        """Devuelve las tres partes del primer rango encontrado, sin convertirlas.

        Ejemplo: interprete.partes_rango('texto 2-5 fin') == ('2', '-', '5').
        Conserva la busqueda dentro del texto; no exige coincidencia completa.
        """
        resultado = re.compile(r"(\d+)(-)(\d+)").findall(cadena)
        if not resultado or len(resultado[0]) != 3:
            return None
        return resultado[0]
