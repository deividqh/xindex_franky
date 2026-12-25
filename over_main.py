# ████████████████████████████████████████████ XINDEX
# DEF: PUNTO DE ENTRADA UNICO PARA CUALQUIER ARCHIVO DE MENU
# ████████████████████████████████████████████ XINDEX

from pathlib import Path
import multiprocessing
import os
# Para construir un menu interactivo.
from XindeX.classXindeX import Over_Main
from XindeX.prep_menu import ErrorMenu, PreparadorMenu

# Aqui es donde puedes importar tus propias funciones para usarlas como acciones en el menu.
# ■ PUEDES IMPORTAR CUALQUIER OTRO MODULO COMO ACCIONES.
# ■ SI NO QUIERES USAR FUNCIONES, ELIMINA EL IMPORT Y USA: ACCIONES = None
import funciones_over_main as ACCIONES

# ■ CAMBIA SOLO ESTA RUTA PARA PROBAR OTRO MENU.
# ARCHIVO_MENU = Path(__file__).resolve().with_name("menu.txt")
ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_interactivo.txt")

def main():
    # Crea la base del Menu
    menu_principal = Over_Main( tipo_index="a", b_mode_all=True, b_loop=True, )

    # Asigna las acciones al menu principal si ACCIONES no es None
    if ACCIONES is not None:
        ACCIONES.The_X_Men = menu_principal

    # Lee un archivo de txto para crear el menu.
    preparador = PreparadorMenu(ruta_menu=ARCHIVO_MENU, xindex=menu_principal, acciones=ACCIONES, titulo_raiz="Menu", pad_x=5, )

    try:
        preparador.cargar_y_crear_menu()
    except ErrorMenu as error:
        # ■ DETENGO EL ARRANQUE SI LA CONFIGURACION NO ES SEGURA.
        raise SystemExit(f"\nERROR AL CARGAR EL MENU\n{error}") from None

    titulo_principal = preparador.seccion_principal
    
    # Impreme por terminal el menu principal y espera la seleccion del usuario.
    retorno = menu_principal.mystyca(titulo=titulo_principal, head_datapush=titulo_principal, pad_x=5,  )
    
    # Espera el retorno del usuario ('<<<')
    print(f"■■■ THE END ■■■ {retorno if retorno else 'Sin retorno'} ")



if __name__ == "__main__":
    multiprocessing.freeze_support()
    os.system("cls" if os.name == "nt" else "clear")
    main()
