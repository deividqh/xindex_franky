"""Modelo de un nivel de menu, separado del motor interactivo.

La clase conserva sus metodos y comportamiento. Tambien se puede importar desde
XindeX.classXindeX para mantener compatibles las llamadas existentes.

Ejemplo:
    from XindeX.menu_dvd import MenuDvd

    menu = MenuDvd(titulo="Ejemplo", lst_items=["Consultar", "Volver"])
    primera_opcion = menu.get_item(indice=0)
"""

class MenuDvd():
    """ 
    Def: Define las partes esenciales de un menu Simple: Asociando item a funcion y dando un orden y un índice.  
    """
    TAB = '    '        # CTE TABULADO.... usado para los LEVELS

    def __init__(self, titulo:str, lst_items:list, lst_funciones:list=None):               
        """ 
        ■ CREA UN MENU. 
        UN MENU ESTÁ DEFINIDO POR:
            [titulo](str)
            [lst_items](list)  : Los Items(Elementos Visibles) del menu que el usuario tiene que seleccionar.
            [lst_funciones](list)  : Lista de Funciones asociadas a cada lst_items... pueden ser None si no tiene funcion asociada.        
        """
        # ■■ RECOGE TITULO
        self.titulo     = titulo      # El titulo e indice del menu. aparece por defecto en el HEAD es el id del menu.

        # ■■ RECOGE LISTA DE ITEMS
        self.lst_items = lst_items      # cada item(str) es el contenido del Menu. CUERPO 
        
        if lst_funciones == None:
            # ■■ SI NO PASAS LST_FUNC (LAS FUNCIONES DE CADA ITEM), LAS INICIALIZO A NONE....DON'T WORRY :)
            self.lst_funciones = [None for i in range(len(self.lst_items))]
        else:
            # ■■ La funcion que se pasa asociada por posicion al Item de lst_items
            self.lst_funciones   = lst_funciones              
        
        # ■■ GENERA LA LISTA DE NUMERACION RELATIVA ( del ZERO al n )
        self.lst_index_rltv = [i for i in range(len(self.lst_items))]
        
        # ■■ VALIDACION DE TAMAÑO DE LISTAS. IGUALAR TODAS A:  self.lst_items      
        self.igualar_listas(listaKeys=self.lst_items, listaToReLong=self.lst_funciones)
         
        # ■■■■■■■■■■■■■■■■■■■■■■■■■■
        # DICCIONARIO RESULTADO ████  
        #   ■ {'titulo_menu': list( 'item_1_menu' , func_item_1 )  }   ==> Se genera 1 por Menu. 
        #   ■ Es de donde tiene que coger ■terminator_executor_■ la informacion para ejecutar al funcion.
        self.dicc_menu = dict(zip(self.lst_items, self.lst_funciones))
        
        # ■■ MENSAJE DE PEDIDA DE DATO AL USUARIO
        # self.entradilla_data_user = '\nIntro Opcion '     
        self.entradilla_data_user = 'Intro Opcion '     
    
    def __str__(self):  
        """ ■ Cuando se imprime la clase """              
        return f'Titulo=> {self.titulo} Items =>{self.lst_items}'
    
    def valid_unpack(self, lst_items):
        """  
        ■ VALIDA LA ESTRUCTURA DE ENTRADA 
        • CALLED: ...llamada desde self.AddX()
        [lst_items] 
            [('F_RANK_Y', <function info_TABLERO at 0x000001E02A476340>), ('IMPRIMIR', <function info_IMPRIMIR at 0x000001E02A4765C0>), ('GET', <function info_GETTING at 0x000001E02A476A20>), ('PUSH', <function info_push at 0x000001E02A477420>), ('DEL', <function info_DEL at 0x000001E02A476DE0>), ('RANGOS', <function info_RANGO at 0x000001E02A477060>), ('MISCELANEA', None)]
        • SALIDA: 
            lst_ITM • ['F_RANK_Y', 'IMPRIMIR', 'GET', 'PUSH', 'DEL', 'RANGOS', 'MISCELANEA']
            lst_FNC • [<function info_TABLERO at 0x000001E02A476340>, <function info_IMPRIMIR at 0x000001E02A4765C0>, <function info_GETTING at 0x000001E02A476A20>, <function info_push at 0x000001E02A477420>, <function info_DEL at 0x000001E02A476DE0>, <function info_RANGO at 0x000001E02A477060>, None]
        """
        lst_ITM = []
        lst_FNC = []
        try:
            if isinstance(lst_items, list) or isinstance(lst_items, tuple):                
                for titulo, funcion in lst_items:
                    """ TITULO """
                    if not isinstance(titulo, str): 
                        print(f'Error en la Estructura de {lst_items} \nLos titulos deben ser String....revisa por favor ')
                        return None, None
                    else:
                        lst_ITM.append(titulo)
                    """ FUNCION """
                    if not callable(funcion):       # ► IF NOT funcion ►
                        if funcion is None:             # ► PERMITE NONE como Funcion.
                            lst_FNC.append(None)    
                        else:                           # ► Aqui se puede valorar meter otro tipo de datos que no sea ejecutable(callable) o None.    
                            return None, None           
                    else:                           # ► IF FUNCION ►
                        lst_FNC.append(funcion)
            else:
                return None, None
            
            return lst_ITM, lst_FNC
        except:
            return None, None
        pass
    
    # CAMBIA EL ESTILO(CARACTERES DE CABECERA, PIE, PRE-NUM , POST-NUM)
    def style(self, entradilla_data_user:str='\nIntro Opt ..... '):
        """ ■■ Pone un Nuevo mensaje de entrada de Usuario.
        ■ EJEMPLO: 
            The_X_Men.style( entradilla_data_user = '\n Mete Opcion... ' )
        """
        if isinstance(entradilla_data_user, str):
            self.entradilla_data_user = entradilla_data_user
        else:
            self.entradilla_data_user = '\nIntro Opt ..... '

    
    # El item de una fila
    def get_item(self, indice):
        """ ■■ Devuelve el ITEM de un Menu. 
        [row](int): Numero de POSICION (posicion secuencial) del item a recuperar
        ► CALLED::: ► mystyca_scaner_genetico ► get_list_padres_mystyca ► mystyca_keys
        ■ EJEMPLO:  
            item = menu_dvd.get_item(indice=i)
        ■ RETORNO:
            1• El nombre del item. Pejemplo 'Matematicas' 
            2• None, si no encuentra resultado.
        """
        fila_menu=f''
        if 0 <= indice < len(self.lst_items):
            for i , item_menu in enumerate(self.lst_items):            
                if i == indice :
                    return f'{ item_menu }'      
    
    # IGUALA LAS LISTAS
    def igualar_listas(self, listaKeys:list, listaToReLong:list, valorRelleno = ''):
        """ ■■ Trata las longitudes de las listas e iguala sus longitudes según •listaKeys como referencia.
        La que se Re-dimensiona tiene que creccer o decrecer •listaToReLong para igualarse con •listaKeys.
        [listaKeys](list): Lista de referencia a copiar su dimension.
        [listaToReLong](list): lista a cambiar de dimension.
        [valorRelleno](any): en caso de que listaKeys>listaToRelong, hay que rellenar con un nuevo valor. en caso de funciones, None(by Def)
        
        ■ EJEMPLO: 
            self.igualar_listas(listaKeys=self.lst_items, listaToReLong=self.lst_funciones)
        """
        if len(listaKeys)==len(listaToReLong):
            return listaToReLong
        elif len(listaKeys)>len(listaToReLong):
            # print("long dicc > longTipo.....tipos hasta longTipo y luego Tipo=str y PERMITENULL=False")
            listaNewTipos=[valorRelleno for i, (k) in enumerate(listaKeys) if i >= len(listaToReLong)]
            listaToReLong = listaToReLong + listaNewTipos
            # print(listaToReLong)
        else:
            # print("long dicc < longTipo.....vale hasta la long del dicc- hay que reducir la dimension del la listaToReLong")
            longListaTipos = len(listaToReLong)
            longListaKeys  = len(listaKeys)
            for i in range(longListaKeys , longListaTipos ):
                listaToReLong.pop()

        return listaToReLong
