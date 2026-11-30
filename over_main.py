# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
from XindeX.classXindeX import Over_Main       # ■ PADRE DE XINDEX CON ■ COLOR EN HEAD Y PIE  ■ BEGIN ** ■ LANZAR DEMONIO << >> ■ LANZA BACKGROUND => 
# from XindeX.Sdata import Sdata                 # ■ AYUDA PARA EL OVER-MAIN PARA PEDIR DATOS SEGUROS AL USUARIO
from colorama import Fore, Style, init  # ■ COLORAMA PARA COLORES EN TERMINAL....por si se quiere usar colores para 'ayudas'
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
import os               # SISTEMA OPERATIVO(PARA LIMPIAR LA TERMINAL)
import multiprocessing  # PARA PROCESOS EN BACKGROUND Y DEMONIOS
# ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀
import funciones_over_main as OVER   # ■ (Opt)FUNCIONES ASOCIADAS A LOS ITEMS DE LOS MENUS, SE DEFINEN EN ESTE ARCHIVO PARA SIMPLIFICAR LA LECTURA DE ESTE ARCHIVO PRINCIPAL Y PARA QUE LAS FUNCIONES PUEDAN ACCEDER AL OBJETO MENU PRINC
# ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
# ████████████████████████████████████████████ XINDEX ███████████████████████████████████████████████
# DEF: CREA UN INDICE MULTINIVEL QUE EJECUTA LAS FUNCIONES ASOCIADAS A CADA MENU
# ████████████████████████████████████████████ XINDEX ███████████████████████████████████████████████

# INSTANCIO EL OBJETO ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
The_X_Men = Over_Main(tipo_index='a', b_mode_all=True, b_loop=True )
# ( Opt ) Tiene que haber un The_X_Men declarado global en funciones_over_main
OVER.The_X_Men = The_X_Men
def main():
    # ■- CREO LOS MENUS Y SUS FUNCIONES ASOCIADAS ▄▄▄▄▄▄▄▄▄▄▄▄
    Menu1 = The_X_Men.addX(titulo='Menu1', padre=None , ipadre=None, 
                    lst_items = [   
                        ("Historia" , None), 
                        ("Geografia" ,  None) ,
                        ] )
    # ■                                    
    The_X_Men.addX( titulo='sub-hist' , padre='Menu1'  , ipadre="Historia" , 
                    lst_items = [   ("Historia Medieval" , None) , 
                                    ("Guerra Mundial", None ) , 
                                    ("Guerra Civil Española" , None ) 
                                    ] )    
    The_X_Men.addX( titulo='sub-geograf', padre='Menu1' , ipadre='Geografia' , 
                    lst_items = [   ("Oceanos",  OVER.oceanos) , 
                                    ("Montañas" ,  OVER.montañas), 
                                    ("Continentes" , OVER.continentes) ,
                                    ] )    
    # ■ ■                                    
    The_X_Men.addX( titulo='sub-hist_I', padre='sub-hist' , ipadre="Historia Medieval" , 
                    lst_items = [   ("Alta Edad Media",  OVER.alta_edad) , 
                                    ("Baja Edad Media" ,  OVER.baja_edad) , 
                                    ] )    
    # Le puedo pasar parametros con la funcion lambda:
    The_X_Men.addX( titulo='sub-hist_II', padre='sub-hist' , ipadre="Guerra Mundial" , 
                    lst_items = [   ("Primera Guerra Mundial", lambda: OVER.guerra_mundial(1)) , 
                                    ("Segunda Guerra Mundial", lambda: OVER.guerra_mundial(2)) , 
                                    ] )    
    
    The_X_Men.addX( titulo='sub-geograf_I', padre='sub-geograf' , ipadre="Continentes" , 
                    lst_items = [   ("Africa", lambda: OVER.continentes("Africa")) , 
                                    ("America", lambda: OVER.continentes("America")) , 
                                    ("Asia", lambda: OVER.continentes("Asia")) , 
                                    ("Europa", lambda: OVER.continentes("Europa")) , 
                                    ("Oceania", lambda: OVER.continentes("Oceania")) , 
                                    ] )    
    
    # ■ AÑADE Y CONFIGURA - es el camino largo... o por partes.
    # ■ ■ ■ FORMA LARGA Y MAS ANTIGUA.
    # The_X_Men.add(titulo='subXindex', lst_items=[("Iniciar",None),("SetUp",None),("Ejemplos",None)])
    # The_X_Men.config(titulo='subXindex' , suPadre='Menu Z' , indexInPadre='Sobre XindeX' )    
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # ■ LLAMO A MYSTYCA PARA VISUALIZAR EL MENU ■■■■■■■■■■■                               
    retorno = The_X_Men.mystyca( titulo='Menu1', head_datapush  = " XindeX - Over-Main " , pad_x=5 )
    # ■ RETORNO DE MYSTYCA ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
    print(f"■■■ THE END en main() ■■■ {retorno if retorno else 'Sin retorno'} ")

# █■████████████████████--- INICIO ---████████████████████■█
# █■████████████████████--- INICIO ---████████████████████■█
if __name__ == "__main__":
    multiprocessing.freeze_support()    # PARA QUE FUNCIONE CORRECTAMENTE EN WINDOWS LA CREACION DE PROCESOS HIJOS (BACKGROUNDS O DEMONIOS)    
    os.system('cls')                    # ---- Limpio la terminal 
    # ---- Empezamos!!
    main() 
