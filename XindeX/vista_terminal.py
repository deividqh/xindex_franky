"""Presentacion del indice sin interpretar comandos ni ejecutar acciones."""

from colorama import Fore, Style

from .Franky import F_r_a_n_k_y
from .dato_seguro import Sdata
from .dato_seguro.terminal_utils import limpiar_terminal


class VistaTerminal:
    """Dibuja datos preparados por el motor, sin conservar un menu activo.

    El motor conserva las referencias a los tableros y decide cuando mostrarlos.
    La vista no conoce Many_Menus, XindeX, acciones ni procesos.

    Ejemplo:
        vista = VistaTerminal()
        tablero = vista.crear_tablero([["a. Prueba"]], "Cabecera", "Pie", 5)
        vista.imprimir_menu(tablero)
    """

    @staticmethod
    def limpiar():
        """Delega la limpieza segun el entorno. Ejemplo: vista.limpiar()."""
        limpiar_terminal()

    @staticmethod
    def color_str(texto, color=None):
        """Colorea y restablece el estilo. Ejemplo: vista.color_str('IA')."""
        if color is None:
            return f"{Fore.LIGHTGREEN_EX}{texto}{Style.RESET_ALL}"
        return f"{color}{texto}{Style.RESET_ALL}"

    def texto_entrada(self, ruta):
        """Forma el prompt con el ultimo nivel verde, sin leer la respuesta.

        Ejemplo: vista.texto_entrada(('Asignaturas', 'Ciencias', 'IA')).
        La ruta debe contener al menos un titulo.
        """
        partes = [f"({titulo})" for titulo in ruta]
        partes[-1] = self.color_str(partes[-1])
        return f"■ {' '.join(partes)} INTRO___ "

    @staticmethod
    def crear_matriz(filas, indices, cantidad, tab, sp1, columnas=9):
        """Compone columnas literales a partir de pares (nivel, texto).

        No calcula indices ni decide relaciones o funciones.
        Ejemplo: vista.crear_matriz([(0, 'Prueba')], ['a'], 1, '  ', 1).
        """
        sangrias = [f"{int(nivel) * tab}" for nivel, _ in filas]
        etiquetas = [f"{indice}" for indice in indices]
        textos = [f"{texto}" for _, texto in filas]
        matriz = []
        for i in range(cantidad):
            fila = [sangrias[i], etiquetas[i], ".", " " * sp1, textos[i],
                    "", "", "", ""][:columnas]
            if fila:
                matriz.append(fila)
        return matriz or None

    @staticmethod
    def lineas_menu(matriz, recortar=False):
        """Une las columnas sin alterar la matriz.

        Ejemplo: vista.lineas_menu([['a.', ' Prueba']], recortar=True).
        """
        lineas = ["".join(fila) for fila in matriz]
        return [linea.strip() for linea in lineas] if recortar else lineas

    def crear_tablero(self, matriz, cabecera, pie, margen):
        """Prepara un Franky sin imprimirlo ni guardar otra copia de su estado.

        Ejemplo: vista.crear_tablero([['a. Prueba']], 'Titulo', 'Pie', 5).
        La matriz debe tener al menos una fila y una columna.
        """
        tablero = F_r_a_n_k_y(
            dimension=f"{len(matriz)}X{len(matriz[0])}",
            head_datapush=cabecera, pie_datapush=pie, pad_x=margen,
        )
        tablero.push(data_push=self.lineas_menu(matriz), eje="Y")
        return tablero

    @staticmethod
    def imprimir_menu(tablero):
        """Dibuja el menu normal. Ejemplo: vista.imprimir_menu(tablero)."""
        tablero.imprimir(sp_between=2, ancho_columna=None)

    @staticmethod
    def cargar_definiciones(tablero, definiciones, funciones, celda_def, celda_func):
        """Carga las columnas de ayuda sin mostrarlas.

        Ejemplo: vista.cargar_definiciones(tablero, ['(X)'], ['saludar'], 'D:0', 'E:0').
        """
        tablero.push(data_push=definiciones, celda_inicio=celda_def, eje="Y")
        tablero.push(data_push=funciones, celda_inicio=celda_func, eje="Y")

    @staticmethod
    def imprimir_definiciones(tablero, definiciones, celda, b_mode_all):
        """Actualiza el modo y muestra el tablero que utiliza el comando ?.

        Ejemplo: vista.imprimir_definiciones(tablero, ['(X)'], 'D:0', True).
        """
        tablero.push(data_push=definiciones, celda_inicio=celda, eje="Y")
        if tablero.head:
            modo = (" |  Se ejecutan Padres(D) e Hijos(X)" if b_mode_all == True
                    else " |  Sólo se ejecutan los Hijos(X)")
            tablero.head.push(data_push=["  ", modo], celda_inicio=celda, b_lineal=True)
        if not tablero.get_lst_max_columnas():
            return None
        tablero.imprimir(sp_between=3, ancho_columna=None)

    @staticmethod
    def imprimir_rango(tablero, desde, hasta):
        """Muestra las filas solicitadas con la convencion actual de Franky.

        Ejemplo: vista.imprimir_rango(tablero, desde=1, hasta=3).
        La normalizacion del comando corresponde al motor.
        """
        tablero.imprimir(sp_between=2, ancho_columna=None,
                         fila_from=desde, fila_to=hasta)

    def imprimir_prefijo(self, tablero, matriz, prefijo):
        """Muestra el intervalo de filas cuyo texto comienza por el prefijo.

        Ejemplo: vista.imprimir_prefijo(tablero, matriz, prefijo='a1').
        Conserva el filtro visual actual, sin cambiar las opciones validas.
        """
        if not matriz:
            return None
        filas = [i for i, linea in enumerate(self.lineas_menu(matriz, recortar=True))
                 if linea.startswith(prefijo)]
        if not filas:
            return None
        self.imprimir_rango(tablero, min(filas), max(filas))

    def buscar(self, matriz, texto, pie, margen):
        """Muestra coincidencias sin modificar el indice ni los tableros activos.

        Ejemplo: vista.buscar(matriz, texto='"prueba"', pie='<<<', margen=5).
        """
        busqueda = texto.strip().strip('"').strip("'").lower()
        if not matriz:
            print("❌.....No hay menú cargado para buscar.")
            return None
        resultados = [linea.strip() for linea in self.lineas_menu(matriz, recortar=True)
                      if busqueda in linea.lower()]
        # Franky necesita una fila para mostrar el aviso cuando no hay resultados.
        tablero = F_r_a_n_k_y(
            dimension=f"{max(1, len(resultados))}X3",
            head_datapush=f"Resultados de Búsqueda: '{busqueda}'",
            pie_datapush=pie, pad_x=margen,
        )
        tablero.push(resultados or [f"No se encontraron coincidencias para '{texto}'"],
                     eje="Y")
        tablero.imprimir(sp_between=1)
        print(f"\n🔍 Búsqueda completada. {len(resultados)} resultado(s) encontrado(s).")

    @staticmethod
    def cambiar_estilo(tablero, definiciones, estilo):
        """Aplica el mismo estilo a ambos tableros, sin solicitar datos.

        Ejemplo: vista.cambiar_estilo(tablero, definiciones, estilo='doble').
        """
        tablero.style(estilo=estilo)
        definiciones.style(estilo=estilo)
        print(f"::: Estilo Marco cambiado a {estilo} ::: ")

    @staticmethod
    def cambiar_color(tablero, definiciones, color):
        """Colorea ambos marcos y vuelve a mostrar el principal.

        Ejemplo: vista.cambiar_color(tablero, definiciones, color='lcyan').
        """
        tablero.color_marco(color=color)
        definiciones.color_marco(color=color)
        tablero.imprimir()
        print(f"::: Color Marco cambiado a {color} ::: ")

    @staticmethod
    def ayuda_xindex():
        xindex = ['<<<', '<' , '?', '??', 'help']
        overmain = ['**P', '<< index >>' , '=>' , '=' , '2-5']
        """  
        ■ SALIDA: 
        """
        d = {
            '<<<' : f'{Fore.GREEN}<<<{Fore.RESET}',
            '?' : f'{Fore.GREEN}?{Fore.RESET}',
            '??' : f'{Fore.GREEN}??{Fore.RESET}',
            'help' : f'{Fore.GREEN}help{Fore.RESET}',
            '<' : f'{Fore.GREEN}<{Fore.RESET}', 
            '@' : f'{Fore.GREEN}@{Fore.RESET}',
            '$' : f'{Fore.GREEN}${Fore.RESET}',
            '=' : f'{Fore.GREEN}={Fore.RESET}',
            '#' : f'{Fore.GREEN}#{Fore.RESET}',
            '**' : f'{Fore.GREEN}**{Fore.RESET}',
            'GUION' : f'5{Fore.GREEN}-{Fore.RESET}12',
            '=>' : f'{Fore.GREEN}=>{Fore.RESET}',
            '[c12]' : f'{Fore.GREEN}[c12]{Fore.RESET}',
            '[a]' : f'{Fore.GREEN}[{Fore.RESET}a{Fore.GREEN}]{Fore.RESET}',
            'list' : f'{Fore.GREEN}list{Fore.RESET}',
            'listar' : f'{Fore.GREEN}listar{Fore.RESET}',
            'kill' : f'{Fore.GREEN}kill{Fore.RESET}',
            'stop' : f'{Fore.GREEN}stop{Fore.RESET}',
            'ERR' : f'{Fore.RED}ERROR :::: {Fore.RESET}',
        }
        print(Sdata.big_text(texto=f'Ayuda   X i n d e X', color=Fore.CYAN))
        ENE = '\n'
        txt = ''
        txt += f'■ ■ ■ ■ ■ ■ ■ ■ Clase XindeX'
        txt += ENE + f'{d['<<<']}\t SALIR'
        txt += ENE + f'{d['?']}\t Muestra el MENU de DEFINICION(la Funcion que se Ejecuta en cada Item) '
        txt += ENE + f'\t También muestra el modo de ejecución (En el Head):'
        txt += ENE + f'\t{' '*3}• Todos se ejecutan  (Exec All)'
        txt += ENE + f'\t{' '*3}• Solo se ejecutan los hijos (Mode Directory)'
        txt += ENE + f'{d['<']}\t Limpia la terminal e imprime el Indice'
        txt += ENE + f'{d['??']}\t Muestra la ayuda de las Acciones sobre el Indice(éste menu)'
        txt += ENE + f'{d['help']}\t Muestra la ayuda sobre los parámetros para la clase XindeX / Over_Main.'
        txt += ENE + f'\t la clase XindeX/Over_Main.'  
        txt += ENE + f'{d['#']}\t Switch al modo de ejecución(padres + hijos ó sólo hijos)'  
        txt += ENE + f'{d['@']}\t Cambia el estilo del Menu(default/franky/moderno/vacio/...)'  
        txt += ENE + f'{d['$']}\t Cambia el Color del Marco(red/lred/gray/cyan/yellow/...)'  
        txt += ENE + f'\n■ ■ ■ ■ ■ ■ ■ ■ Clase Over-Main'
        txt += ENE + f'{d['=']}a1\t Modo LIKE , Muestra todo lo que empieza por a.1 !!'  
        txt += ENE + f'\t ATENCION: Muestra el menu filtrado pero admite cualquier entrada al menu. '  
        txt += ENE + f'{d['=']}a.1\t {d['ERR']}NO muestra nada  pq hay que Ponerlo SIN PUNTO (a1)'  
        txt += ENE + f'\n{d['GUION']}\t Muestra el Menu desde la fila 1 hasta la fila 5 (ambas incluidas)'  
        txt += ENE + f'\n{d['**']}b\t Modo Sub-Menu . MUESTRA EL MENU SI b ES PADRE (DIRECTORY)'  
        txt += ENE + f'\t ATENCION: Genera otro nuevo menu y re-ordena los indices. Se sale con {d['<<<']} '
        txt += ENE + f'{d['**']}a1\t {d['ERR']}No está permitido SI  a.1 es HIJO. '  
        txt += ENE + f'\n{d['=>']}b11\t LANZA Un PROCESO En Modo INDEPENDIENTE del Proceso PPAL. Si el P'  
        txt += ENE + f'{d['=>']}a\t {d['ERR']}No Se ejecuta pq [a] es PADRE (DIRECTORY) si b_mode_all=False'  
        txt += ENE + f'\t Sin Sin embargo si b_mode_all=True, y tiene asignada una funcion, se ejecuta como Background.'  
        txt += ENE + f'\n{d['[c12]']}\t LANZA Un PROCESO En {Fore.CYAN}Modo DEPENDIENTE{Fore.RESET} (DEMONIO) DEL PROGRAMA PPAL.'  
        txt += ENE + f'\t Cuando el PPal Acaba, el demonio acaba abruptamente tb.'  
        txt += ENE + f'{d['[a]']}\t {d['ERR']}No Se ejecuta pq [a] es PADRE (DIRECTORY) SI b_mode_all=False. '  
        txt += ENE + f'\t Sin embargo si b_mode_all=True, y tiene asignada una funcion, se ejecuta como {Fore.CYAN}Demonio{Fore.RESET}.'  
        # txt += ENE + f'{Fore.GREEN}►{Fore.RESET}\t (Alt+16) IMPRIME LA {Fore.CYAN}LISTA DE PROCESOS{Fore.RESET} (con PID)'  
        txt += ENE + f'\n{d['list']}\t Imprime la LISTA DE PROCESOS (con PID)'  
        txt += ENE + f'{d['listar']}\t Imprime la LISTA DE PROCESOS (con PID)'  
        # txt += ENE + f'{Fore.GREEN}■ 886{Fore.RESET}\t (Alt+254) {Fore.CYAN}Detiene el Proceso{Fore.RESET} ( ■ 886 ) Si Existe'  
        txt += ENE + f'{d['kill']} 886\tDetiene el Proceso ( ■ 886 ) Si Existe'  
        txt += ENE + f'{d['stop']} 886\tDetiene el Proceso ( ■ 886 ) Si Existe'  

        print(f'{txt}')

    @staticmethod
    def ayuda_funciones():        

        print(Sdata.big_text(texto=f'Ayuda Funciones XindeX', color=Fore.CYAN))
        ENE = '\n'
        txt = ''
        txt += ENE + f'{Fore.BLUE}■ ■ ■ ■ ■ {Style.RESET_ALL} Imports Usados '  
        txt += ENE + f'from {Fore.YELLOW}classXindeX{Style.RESET_ALL} import {Fore.YELLOW}XindeX{Style.RESET_ALL}'  
        txt += ENE + f'from {Fore.YELLOW}classXindeX{Style.RESET_ALL} import {Fore.YELLOW}Over_Main{Style.RESET_ALL}'  
        txt += ENE + f'from {Fore.YELLOW}XindeX.dato_seguro{Style.RESET_ALL} import {Fore.YELLOW}Sdata{Style.RESET_ALL}'
        
        txt += ENE + f'\n{Fore.CYAN}■■■■■■■■■■■■■{Fore.RESET} PARAMETROS Over_Main'  
        txt += ENE + f'The_X_Men = {Fore.YELLOW}Over_Main{Fore.RESET}({Fore.GREEN}tipo_index{Fore.RESET} = a,{Fore.GREEN}b_mode_all{Fore.RESET} = True, {Fore.GREEN}b_loop{Fore.RESET} = True )'  
        txt += ENE
        txt += ENE + f'[{Fore.GREEN}tipo_index{Fore.RESET}] (str) ► Tipo de XindeX a crear, puede ser:'  
        txt += ENE + f'\t • Numerico(byDef): 1'  
        txt += ENE + f'\t • Alfabetico Min: a'  
        txt += ENE + f'\t • Alfabetico May: A'  
        txt += ENE + f'\t • Mixto May: A1, 1A'  
        txt += ENE + f'\t • Mixto Min: a1, 1a'  
        txt += ENE + f'[{Fore.GREEN}b_mode_all{Fore.RESET}] (bool)'  
        txt += ENE + f'\t • True: (byDef) Solo se ejecutan los terminales que son hijos de un padre. (DIRECTORY)'  
        txt += ENE + f'\t • False: Se ejecutan tanto directorios como hijos.'  
        txt += ENE + f'[{Fore.GREEN}b_loop{Fore.RESET}] (bool)        '  
        txt += ENE + f'\t • True: (byDef) Ejecuta Items del XindeX y solo sale por {Fore.GREEN}<<<{Fore.RESET}'  
        txt += ENE + f'\t • False: Solo ejecutamos una vez y retorna respuesta'  
        
        txt += ENE + f'\n{Fore.CYAN}■■■■■■■■■■■■■{Fore.RESET} PARAMETROS AddX'  
        txt += ENE + f'The_X_Men.{Fore.YELLOW}addX{Fore.RESET}( {Fore.GREEN}titulo{Fore.RESET} = sub-Xindex, {Fore.GREEN}padre{Fore.RESET} = Menu1, {Fore.GREEN}ipadre{Fore.RESET} = Info XindeX, {Fore.GREEN}lst_items{Fore.RESET} = [ (item_1, func_1), (item_n, func_n) ])'  
        txt += ENE
        txt += ENE + f'{Fore.GREEN}titulo{Fore.RESET}(str)::: Nombre e identificador Principal del menu.'  
        txt += ENE + f'{Fore.GREEN}padre{Fore.RESET}(str)::: Indice en el padre donde se añade el nuevo menu.'  
        txt += ENE + f'\t • Puede ser una posicion (entero) o el nombre del menu(str).'  
        txt += ENE + f'\t • Tb puede ser None en caso de un menu sin padre o Principal.'  
        txt += ENE + f'{Fore.GREEN}lst_items{Fore.RESET}(list[tuple]):::  Par nombre del item - funcion asociada.'  
        
        txt += ENE + f'\n{Fore.CYAN}■■■■■■■■■■■■■{Fore.RESET} PARAMETROS Mystyca'  
        txt += ENE + f'retorno = The_X_Men.{Fore.YELLOW}mystyca{Fore.RESET}( {Fore.GREEN}titulo{Fore.RESET} = Menu1, {Fore.GREEN}head_datapush{Fore.RESET} = XINDEX - OVER-MAIN,{Fore.GREEN}pad_x{Fore.RESET} = 50 )'  
        txt += ENE
        txt += ENE + f'[{Fore.GREEN}titulo{Fore.RESET}](str)'
        txt += ENE + f'\t • nombre / Id del Menu Añadido( con addX ) y Configurado (con padre e ipadre). '
        txt += ENE + f'\t • Tb puede ser None en caso de un menu sin padre o Principal.'        
        txt += ENE + f'[{Fore.GREEN}head_datapush{Fore.RESET}](str)'  
        txt += ENE + f'\t • Texto cabecera del Menu' 
        txt += ENE + f'\t • Si None, no lleva cabecera'
        txt += ENE + f'[{Fore.GREEN}pad_x{Fore.RESET}](int)::: Espacio entre el final del caracter más a la derecha y el marco derecho del XindeX'

        txt += ENE + f"""{Fore.YELLOW}
■ CONSEJO: COPIA , PEGA Y ADAPTA EL CODIGO VERDE A TUS NECESIDADES{Fore.RESET}"""
        
        txt += ENE + f""" {Fore.GREEN}

# 0 ■ ■ ■ ■ CREO UN ARCHIVO over_main.py y escribo en él el bloque de código siguiente 
#           para crear un XindeX básico. 
from XindeX.classXindeX import Over_Main       
from XindeX.dato_seguro import Sdata  # ■ (OPCIONAL PERO RECOMENDADO) Para pedir datos Seguros al usuario .
    
# 1 ■ ■ ■ ■ CREO LOS MENUS Y SUS FUNCIONES ASOCIADAS 
Menu1 = The_X_Men.addX(titulo='menu_principal', padre=None , ipadre=None, 
                lst_items = [ 
                    ("Tema 1" , func_tema_1) ,
                    ("Tema 2" , func_tema_2) , 
                    ("Tema 3" , None) , 
                    ("Tema 4" , None), 
                    ("Tema 5" , func_tema_5) , 
                ])

# 2 ■ ■ ■ ■ Creo un sub-menu dentro del menu_principal desde 'Tema 2'
The_X_Men.addX( titulo='sub_menu_1', padre='menu_principal' , ipadre='Tema 2' , 
                lst_items = [ 
                ("KNN", func_knn) , 
                ("SVM", func_svm) , 
                ("StandarSacale", None) , 
                ])    

# 3 ■ ■ ■ ■  LLAMO A MYSTYCA PARA VISUALIZAR EL MENU 
retorno = The_X_Men.mystyca( titulo='menu_principal', head_datapush  = " Formularios DVD " , pad_x=5 )
{Fore.RESET}"""
        
        txt += ENE + """ 
# 4 ■■■■■ RETORNO DE MYSTYCA (Opcional)
print(f"::: T H E   E N D  en MAIN() ::: '{'retorno if retorno else 'no retorno'} ")
""" 
        
        txt += ENE + f"""{Fore.LIGHTCYAN_EX}
... y luego tienes que definir las funciones en este mismo archivo o importarlas

• Si quieres usar el indice como motor de ejecución puedes usar un archivo de funciones aparte 
  ( para tener el código más limpio ).
• Si es un indice para realizar pruebas sobre clases puedes escribir las funciones en este mismo archivo 
  ( para mantener el orquestador centralizado en un mismo sitio ).
POR EJEMPLO: Si quiero usar un archivo de funciones aparte:
{Fore.RESET}"""

        txt += ENE + f""" {Fore.GREEN} 
import archivo_funciones as af 
The_X_Men.addX( titulo='fam', padre='menu_principal'   , ipadre='Tema 2' , 
                lst_items = [ 
                ("KNN", af.funcion_knn) , 
                ("SVM", af.funcion_svm) , 
                ("StandarSacale", None) , 
                ])    

{Fore.RESET}"""


        print(txt)
