
from dataclasses import dataclass
from datetime import date     # fecha
from datetime import time               # hora

from .sdata_validators import (
    convertir_decimal,
    convertir_dni,
    convertir_email,
    convertir_entero,
    convertir_fecha,
    convertir_hora,
    convertir_ipv4,
    convertir_matriz,
    formatear_fecha,
    formatear_hora,
    identidad,
    partir_dni,
    partir_email,
    partir_ipv4,
    separar_lista,
    validar_caracter,
    validar_caracter_palabra,
    validar_dni,
    validar_frase,
    validar_texto,
)


# ■ DISTINGUE "NO SE HA DEFINIDO DEFAULT" DE "EL DEFAULT ES NONE".
SIN_VALOR_POR_DEFECTO = object()

# ■ DISTINGUE UNA CANCELACIÓN DE UN VALOR OPCIONAL NONE.
PETICION_ABORTADA = object()


@dataclass(frozen=True)
class ResultadoValidacion:
    """Resultado común para todas las validaciones de Sdata."""

    valido: bool
    valor: object = None
    error: str = ''


@dataclass(frozen=True)
class ResultadoDatos:
    """Resultado de validar varios campos mediante un esquema."""

    valido: bool
    datos: dict
    errores: dict


class Sdata():
    """ >>> CLASE ESTÁTICA ENTRA UNA KEY STR Y DEVUELVE UN DICCIONARIO CON VALUE LA ENTRADA X TECLADO 
    CON EL TIPO CORRECTO O VALOR POR DEFECTO O NULO (DEPENDIENDO DE LA CONFIGURACION).

    LOS TIPOS DE DATOS PUEDEN SER: str, int, float, bool, date, time, 'IP', 'DNI', 'EMAIL', 'BETWEEN', 'MATRIX', list, set, tuple.

    EL DICCIONARIO SE PUEDE IR AUTO-INCREMETANDO... INTRODUCIENDO DICC COMO PARAMETRO OPCIONAL DE UN DICCIONARIO QUE EXISTA.

    Ejemplo:
    >>> dict_result = Sdata.get_data( key_dict='l', tipo=list , msg_entrada='INTRODUCE LISTA SEPARANDO POR COMAS (1,2,3,...)', permite_nulo=True)
    >>> dict_result = Sdata.get_data( dicc=dict_result , key_dict='pos', tipo='BETWEEN' , msg_entrada=['VERTICAL', 'HORIZONTAL'], permite_nulo=False)    
    >>> dict_result = Sdata.get_data( dicc=dict_result , key_dict='dat', tipo = date , msg_entrada='INTRODUCE FECHA (dd/mm/yyyy)')    
    >>> print(f'lista: {dict_result['l']} - fecha: {dict_result['dat']} - hora: {dict_result['pos']} ')
    
    """
    
    # ■ CADA TIPO APUNTA A UNA FUNCIÓN CON NOMBRE, FÁCIL DE PROBAR Y MANTENER.
    TIPOS_VALIDOS = {
        int: convertir_entero,
        float: convertir_decimal,
        str: identidad,
        bool: identidad,       # VALIDACIÓN ESPECÍFICA EN validar_dato().
        list: identidad,       # CONVERSIÓN ESPECÍFICA EN validar_dato().
        set: identidad,
        tuple: identidad,
        date: convertir_fecha,
        time: convertir_hora,
        "DNI": convertir_dni,
        "EMAIL": convertir_email,
        "IP": convertir_ipv4,
        "BETWEEN": identidad,  # VALIDACIÓN ESPECÍFICA EN validar_dato().
        "MATRIX": convertir_matriz
    }
    VALORES_POR_DEFECTO = {
        int: 0,
        float: 0.0,
        str: '',
        bool: False,
        list: None,
        set: None,
        tuple: None,
        date: date(1900, 1, 1),
        time: time(0, 0),
        "DNI": "00000000T",
        "EMAIL": "unknown@mail.com",
        "IP": "0.0.0.0",
        "BETWEEN": None,
        "MATRIX": None
    }
    LISTA_VERDADEROS = ['v', 'verdad' , 'verdadero', 't' , 'true','y', 'yes', 'si', 's' ]
    LISTA_FALSOS = ['f' , 'false', 'no' , 'n' , 'falso']

    def __init__(self):
        pass

    def __str__(self):
        pass
   
    @staticmethod
    def get_valor_bydef(tipo):
        """ ■ Devuelve el valor por defecto de un tipo.
        ■ EJEMPLO:  Sdata.get_valor_bydef(tipo=int)
        ■ SALIDA:   el valor asignado al tipo del diccionario VALORES_POR_DEFECTO o None si no encuentra el tipo.
        """
        tipo = Sdata.__normalizar_tipo(tipo)
        return Sdata.VALORES_POR_DEFECTO.get(tipo, None)

    @staticmethod
    def set_valor_bydef(tipo, valor):
        """ ■ Modifica o agrega un nuevo tipo al diccionario VALORES_POR_DEFECTO
        ■ EJEMPLO:  Sdata.set_valor_bydef(tipo=int, valor=None)
        ■ SALIDA:   None si Error y True si OK.
        """
        try:
            tipo = Sdata.__normalizar_tipo(tipo)
            Sdata.VALORES_POR_DEFECTO[tipo] = valor
        except Exception as e:
            print(e)
            return None
        return True

    @staticmethod
    def reset_valores_bydef():
        """ ■ Restaura los valores por defecto a sus valores iniciales.
        ■ EJEMPLO:  Sdata.reset_valores_bydef()
        """
        Sdata.VALORES_POR_DEFECTO = {
            int: 0,
            float: 0.0,
            str: "",
            bool: False,
            list: None,
            set: None,
            tuple: None,
            date: date(1900, 1, 1),
            time: time(0, 0),
            "DNI": "00000000T",
            "EMAIL": "unknown@mail.com",
            "IP": "0.0.0.0",
            "BETWEEN": None,
            "MATRIX": None
        }

    @staticmethod
    def validar_dato(valor, tipo=str, permite_nulo:bool=False, valores_between=None,
                     obligatorio:bool=None, valor_por_defecto=SIN_VALOR_POR_DEFECTO):
        """Valida y transforma un valor sin pedir datos ni modificar diccionarios.

        [valor]: dato recibido desde cualquier aplicación.
        [tipo]: tipo Python o tipo especial registrado en TIPOS_VALIDOS.
        [permite_nulo]: si es True, una entrada vacía usa el valor por defecto.
        [valores_between]: valores admitidos cuando el tipo es BETWEEN.
        [obligatorio]: True rechaza el vacío. False permite un valor opcional.
        [valor_por_defecto]: valor usado cuando el campo opcional está vacío.

        Si obligatorio es None se conserva el comportamiento de permite_nulo.
        """
        tipo = Sdata.__normalizar_tipo(tipo)

        if tipo not in Sdata.TIPOS_VALIDOS:
            return ResultadoValidacion(False, error=f'Tipo no admitido: {tipo}')

        # ■ LAS ENTRADAS DE TEXTO SE LIMPIAN IGUAL QUE EN LA VERSIÓN DE CONSOLA.
        valor_limpio = valor.strip() if isinstance(valor, str) else valor
        entrada_vacia = valor_limpio is None or valor_limpio == ''

        if entrada_vacia:
            # ■ MODO ANTIGUO: PERMITE_NULO USA EL DEFAULT REGISTRADO DEL TIPO.
            if obligatorio is None:
                if permite_nulo:
                    return ResultadoValidacion(True, Sdata.get_valor_bydef(tipo))
                return ResultadoValidacion(False, error='El dato es obligatorio')

            if obligatorio:
                return ResultadoValidacion(False, error='El dato es obligatorio')

            # ■ CAMPO OPCIONAL SIN DEFAULT: NONE ES UN RESULTADO VÁLIDO.
            if valor_por_defecto is SIN_VALOR_POR_DEFECTO:
                return ResultadoValidacion(True, None)

            # ■ NONE Y CADENA VACÍA TAMBIÉN PUEDEN SER DEFAULTS EXPLÍCITOS.
            if valor_por_defecto is None or valor_por_defecto == '':
                return ResultadoValidacion(True, valor_por_defecto)

            # ■ UN DEFAULT NO VACÍO PASA POR LA MISMA CONVERSIÓN QUE CUALQUIER DATO.
            return Sdata.validar_dato(
                valor=valor_por_defecto,
                tipo=tipo,
                valores_between=valores_between,
                obligatorio=True
            )

        try:
            if tipo is bool:
                valor_tipado = Sdata.__tratarBoolano(valor_limpio)
                if valor_tipado is None:
                    return ResultadoValidacion(False, error='El valor no es un booleano válido')
                return ResultadoValidacion(True, valor_tipado)

            if tipo in (list, tuple, set):
                if isinstance(valor_limpio, str):
                    elementos = separar_lista(valor_limpio)
                elif isinstance(valor_limpio, (list, tuple, set)):
                    elementos = list(valor_limpio)
                else:
                    elementos = None

                if not elementos:
                    return ResultadoValidacion(False, error='La colección no contiene valores')
                return ResultadoValidacion(True, tipo(elementos))

            if tipo == 'BETWEEN':
                return Sdata.__validar_between(valor_limpio, valores_between)

            # ■ TIPOS SIMPLES Y TIPOS ESPECIALES: INT, FLOAT, DATE, TIME, DNI, EMAIL E IP.
            valor_tipado = Sdata.TIPOS_VALIDOS[tipo](valor_limpio)
            if valor_tipado is None:
                return ResultadoValidacion(False, error=f'El valor no es válido para {Sdata.__nombre_tipo(tipo)}')
            return ResultadoValidacion(True, valor_tipado)
        except (TypeError, ValueError):
            return ResultadoValidacion(False, error=f'El valor no es válido para {Sdata.__nombre_tipo(tipo)}')

    @staticmethod
    def validar_datos(datos:dict, esquema:dict):
        """Valida un diccionario completo siguiendo las reglas de un esquema.

        Cada regla puede contener: tipo, obligatorio, valor_por_defecto y
        valores_between. Los campos de datos que no estén en el esquema se ignoran.
        """
        if not isinstance(datos, dict):
            raise TypeError('Los datos deben ser un diccionario')
        if not isinstance(esquema, dict):
            raise TypeError('El esquema debe ser un diccionario')

        datos_validados = {}
        errores = {}

        for campo, regla in esquema.items():
            if not isinstance(regla, dict):
                raise TypeError(f'La regla del campo {campo} debe ser un diccionario')

            resultado = Sdata.validar_dato(
                valor=datos.get(campo),
                tipo=regla.get('tipo', str),
                valores_between=regla.get('valores_between'),
                obligatorio=regla.get('obligatorio', True),
                valor_por_defecto=regla.get(
                    'valor_por_defecto',
                    SIN_VALOR_POR_DEFECTO
                )
            )

            if resultado.valido:
                datos_validados[campo] = resultado.valor
            else:
                errores[campo] = resultado.error

        return ResultadoDatos(
            valido=not errores,
            datos=datos_validados,
            errores=errores
        )

    @staticmethod
    def __normalizar_tipo(tipo):
        """Normaliza los tipos especiales para aceptar mayúsculas y minúsculas."""
        return tipo.strip().upper() if isinstance(tipo, str) else tipo

    @staticmethod
    def __nombre_tipo(tipo):
        """Devuelve un nombre sencillo para los mensajes de validación."""
        return tipo.__name__.upper() if isinstance(tipo, type) else str(tipo)

    @staticmethod
    def __validar_between(valor, valores_between):
        """Comprueba que el valor esté dentro de las opciones permitidas."""
        if isinstance(valores_between, str):
            opciones = separar_lista(valores_between)
        elif isinstance(valores_between, (list, tuple, set)):
            opciones = list(valores_between)
        else:
            opciones = None

        if not opciones:
            return ResultadoValidacion(False, error='No se han definido opciones permitidas')

        valor_comparable = str(valor).strip().upper()
        for opcion in opciones:
            if str(opcion).strip().upper() == valor_comparable:
                return ResultadoValidacion(True, opcion)

        return ResultadoValidacion(False, error='El valor no está entre las opciones permitidas')

    # *******************************************
    # OBLIGA A INTRODUCIR EL DATO CORRECTO.
    # CON ( permite_nulo = True ) SI INTRODUCE ''(INTRO) SE BUSCA EL VALOR POR DEFECTO.
    # Funcion Que hace Tipado del diccionario JUSTO DESPUÉS DE INTRODUCIR LOS DATOS.
    # *******************************************
    @staticmethod
    def get_data(key_dict:str, dicc:dict=None, tipo=str, msg_entrada='Intro... ',
                 permite_nulo:bool=False, valores_between:list=None,
                 obligatorio:bool=None, valor_por_defecto=SIN_VALOR_POR_DEFECTO):
        """ 
        ■ Convierte una key de entrada en un diccionario (key): Intro by Teclado

            ■ ■ ■ entrada == ENTRADA_NULL and permite_nulo == True:   => obtiene el valor por defecto.
            ■ ■ ■ entrada == ENTRADA_NULL and permite_nulo == False:  => Repite entrada
            ■ ■ ■ entrada != ENTRADA_NULL                             => si valor valido => entrada
                                                                          => si valor no valido => Repite entrada
        
        [key_dict](str): la clave el dict resultante. INTRODUCIDA POR EL USUARIO
        [dicc](dict): si se introduce, y es un diccionario que existe, se añade la key a las keys del diccionario.
        [tipo](type, iterators,  'IP', 'MAIL', 'DNI', 'BETWEEN'): HACE TIPADO DE LA ENTRADA y VALIDACION.
        [permite_nulo](bool):   ► True, puedes meter un valor nulo con lo que se devuelve el valor por defecto.
                                ► False, Obliga: Tienes que meter un valor valido.
        [msg_entrada](str, list):   str: Son los mensajes que se muestran para cada pedida de datos al usuario.
                                    list: Son las opciones cuando el tipo es 'BETWEEN'... aunque tambien podría ser str separado por comas.

        ■ EJEMPLO:       
            1•  lista = Sdata.get_data( key_dict='l', tipo=list , msg_entrada='INTRODUCE LISTA SEPARANDO POR COMAS (1,2,3,...)', permite_nulo=True)
                lista = Sdata.get_data( dicc=lista , key_dict='pos', tipo='BETWEEN' , msg_entrada=['VERTICAL', 'HORIZONTAL'], permite_nulo=False)    
                lista = Sdata.get_data( dicc=lista , key_dict='dat', tipo = date , msg_entrada='INTRODUCE FECHA (dd/mm/yyyy)')    
                print(f'lista: {lista['l']} - fecha: {lista['dat']} - hora: {lista['pos']} ')
        ■ SALIDA:
               {'A': 9, 'B': 2} ► Salida de un diccionario creado con las key 'A' y 'B' y valores respectivos 9(tipo int) y 2(tipo int)
        """        
        # VALIDA QUE EL TIPO ESTÉ REGISTRADO
        tipo = Sdata.__normalizar_tipo(tipo)
        if tipo not in Sdata.TIPOS_VALIDOS:
            return None
        
        # ■ LA CONSOLA PIDE EL DATO. SDATA SOLO CONSERVA ESTA FACHADA POR COMPATIBILIDAD.
        from .sdata_console import pedir_dato

        valor = pedir_dato(
            key_dict=key_dict,
            tipo=tipo,
            msg_entrada=msg_entrada,
            permite_nulo=permite_nulo,
            valores_between=valores_between,
            obligatorio=obligatorio,
            valor_por_defecto=valor_por_defecto
        )

        if valor is PETICION_ABORTADA:
            return None

        dictRetorno = {key_dict:valor}

        # ADD LA CLAVE AL DICCIONARIO PASADO COMO ARGUMENTO.
        if dictRetorno and dicc and key_dict not in dicc.keys() :
            dicc[key_dict] = dictRetorno.get(key_dict, None)
            return dicc
        else:
            return dictRetorno if dictRetorno else None

    @staticmethod
    def __tratarBoolano(entrada_bool:str):
        """ 
        ■ ADMITE Varias FORMAS DE BOOLEANO.('v', 'verdad', 'falso', 'f' ... )
        ► CALLED: self.__introByTcld()

        ■ EJEMPLO:  entrada = Sdata.__tratarBoolano(entrada)
        ■ SALIDA: 1• True ► si el usuario introduce un forma-verdadero , 2• False ► si el usuario introduce un forma-falso , 3• None ► No es una forma-bool.
        """
        if isinstance(entrada_bool, bool):
            return entrada_bool

        entrada_bool=str(entrada_bool).strip().lower()
        if entrada_bool in Sdata.LISTA_VERDADEROS:
            return True
        elif entrada_bool in Sdata.LISTA_FALSOS:
            return False
        else:
            return None

    @staticmethod
    def big_text(texto:str, color='WHITE'):
        """Fachada compatible para el texto grande de terminal."""
        from .terminal_utils import big_text
        return big_text(texto=texto, color=color)

    @staticmethod
    def obtener_tamaño_terminal():
        """Fachada compatible para consultar el tamaño de terminal."""
        from .terminal_utils import obtener_tamaño_terminal
        return obtener_tamaño_terminal()

    # NO USADA
    @staticmethod
    def imprimir_con_pausa(texto, lineas_por_pausa=None):
        """Fachada compatible para imprimir texto por bloques."""
        from .terminal_utils import imprimir_con_pausa
        return imprimir_con_pausa(texto, lineas_por_pausa)

class StringTo():
    r""" 
    Clase Estática que usa expresiones regulares para validar patrones:
    Tb es convertidor de tipo int, float, str, date(aun no).
    Tb tiene funciones utiles con listas y diccionarios.

    partirDNI()       => r"^(\d{8})[-.\s]?([a-zA-Z])$"
    esMail()          => r'^(\w+)@(\w+)$'
    esIPValida()      => r'^((25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])\.){3}(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])$'
    partirIP()        => r'^([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3})$'
    estaEnLista()     => Valida si un elemento está en una lista pasada como argumento.
    esInt()           => r'^-?\d+$'
    esFrase()         => r'^[da-zA-Z]+$'
    esFloat()         => r"^[+-]?(\d*\.\d+|\d+\.\d*|\d+)$"
    copyDict() copyList() => lo dejo pq ya está hecho, pero se sustituye por: 
        dicc2=dicc1.copy() 
        dicc2=dict(dicc1)
    copyList() => lo dejo pq ya está hecho, pero se sustituye por: 
        list2=list(list1)
    """
    def __init__(self):
        """ 
        Constructor: 
        """
        pass
    def __str__(self):
        pass    
            
    @staticmethod
    def partirDNI(dni):
        """
        Def: Valida un dni con expresiones regulares [8 numeros + ['.','-',' ']letra]
        Retorno: El numero de dni , la letra del dni
        None si no es formato valido.
        """
        return partir_dni(dni)
    
    @staticmethod
    def esDNI(dni):
        """ Devuelve True o False si se introduce un DNI valido o Invalido. """
        return validar_dni(dni)

    @staticmethod
    def partirIP(ip):
        """ 
        Def: Entra una ip y la descompongo en los 4 grupos que tiene.
        Args: [ip]: Una ip
        Return: return grupo_1, grupo_2, grupo_3, grupo_4 
        """
        return partir_ipv4(ip)

    @staticmethod
    def esIPValida(ip='127.0.0.1'):
        """  
        Def: Comprueba que la ip es desde 0.0.0.0 hasta 255.255.255.255
        Retorno: True si ip buena
        False si ip mala.
        """
        return convertir_ipv4(ip) is not None
    @staticmethod
    def esMail(cad):
        """  
        Valida mail. Puede haber otras expresiones regulares mas adecuadas pero esta vale.
        cadena de caracteres @ cadena de caracteres
        """
        return partir_email(cad)

    @staticmethod
    def esDate(cadena, formato_entrada="%d/%m/%Y", formato_salida="%d/%m/%Y"):
        """ Valida si una cadena se puede convertir a una fecha con cualquier formato dado y devuelve la fecha en el formato deseado.
        [cadena] (str): La cadena que contiene la fecha.
        [formato_entrada] (str): El formato en que se espera recibir la fecha (e.g., "%d%m%Y", "%Ymd").
        [formato_salida] (str): El formato en que se quiere retornar la fecha. Por defecto es "%d/%m/%Y".
        Returns:
            str | None: La fecha en el formato deseado si es válida, o None si no es válida. 
        """   
        return formatear_fecha(cadena, formato_entrada, formato_salida)
    
    @staticmethod
    def esHora(cadena, formato_entrada="%H:%M:%S", formato_salida="%H:%M:%S"):
        """ Valida si una cadena se puede convertir a una hora con cualquier formato dado y devuelve la hora en el formato deseado.
        [cadena] (str): La cadena que contiene la hora.
        [formato_entrada] (str): El formato en que se espera recibir la hora (e.g., "%H:%M", "%I:%M %p").
        [formato_salida] (str): El formato en que se quiere retornar la hora. Por defecto es "%H:%M:%S".
        Returns:
            str | None: La hora en el formato deseado si es válida, o None si no es válida. 
        """   
        return formatear_hora(cadena, formato_entrada, formato_salida)

    @staticmethod
    def esInt(strNum):
        """ 
        Def: Valida si el codeDigit pasado como argumento es un número entero.
                No incluye _ , . (decimal)
                si entra en el patron True / si no entra, False 
        """
        # .... Se lee: en toda la cadena [ From Ini(^); to Fin ($) ]
        #              Buscamos:  guion(-) opcional(?) y/o  0-9(\d)   ,  n veces(+)(solo el digito) 
        numero = convertir_entero(strNum)
        return numero if numero is not None else False

        # return (int(num) if num else False)
    # _______________________________
    @staticmethod
    def esFrase(texto):        
        """     
        Def:    Valida la Entrada segun expresion la Regular: r'^[da-zA-Z]+$' 
                Si [texto] no se ajusta al patron => ha introducido un char no valido($ pej)

                ^          => Inicio de la cadena
                [da-zA-Z]  => [char] | d=>un digito | a-z => From a To z | A-Z => from A to Z
                + =>  cualquier numero de veces. Si no se pone sólo valdría para un sólo char
                $          => Fin de la cadena
        Args:   [texto] = str() no Validado.
        
        Return: (True/False)
                None, si texto==''
        """                
        return validar_frase(texto)
    
    @staticmethod
    def es_char(sting):
        """>>> Valida un solo caracter imprimible 
        [sting] (str): El caracter a validar.
        """
        return validar_caracter(sting)

    @staticmethod
    def es_n_char(sting):
        """ >>> Valida si toda la cadena contiene solo caracteres alfanuméricos, caracteres especiales permitidos y espacios.
        [sting] (str): La cadena a validar.
        Retorno:
            bool: True si es válida, False en caso contrario.
        """
        return validar_texto(sting)

    @staticmethod
    def es_palabra(sting):
        """ 
        Letras may y min digitos _ 
        """
        return validar_caracter_palabra(sting)
    
    @staticmethod
    def esFloat(cadena):
        r""" 
        Def: valida si se pasa un float
        ^[+-]?: Opcionalmente permite un signo + o - al inicio.
        \d*\.\d+: Opcionalmente dígitos antes del punto, pero al menos uno después del punto (ej. .5 o 0.123)
        \d+\.\d*: Al menos un dígito antes del punto y opcionalmente dígitos después (ej. 5.)
        \d+: Solo dígitos, por si deseas considerar números enteros como válidos (ej. 3)

        Ejemplo: 
            peso = StringTo.esFloat(peso)
            if StringTo.estaEnLista(sexo, ['H', 'M']): pass

                
        """
        numero = convertir_decimal(cadena)
        return numero if numero is not None else False
    
    # Entra una cadena separada por un caracter (coma) y devuelve una l i s t a   c o n   c a d a   i t e m 
    @staticmethod
    def cadena_to_lista(cadena:str, char:str=','):  
        """ >>> Entra Una cadena separada por comaas, retorna una list de coma en coma 
        Entra: 'cadena, de , ejemplo' |   Sale: ['cadena', 'de', 'ejemplo'] """      
        return separar_lista(cadena, char)

   



