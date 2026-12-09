# ████████████████████████████████████████████ XINDEX
# DEF: PUNTO DE ENTRADA UNICO PARA CUALQUIER ARCHIVO DE MENU
# ████████████████████████████████████████████ XINDEX

from pathlib import Path
import multiprocessing
import os

from XindeX.classXindeX import Over_Main
from XindeX.prep_menu import ErrorMenu, PreparadorMenu
import funciones_over_main as ACCIONES


# ■ CAMBIA SOLO ESTA RUTA PARA PROBAR OTRO MENU.
# ARCHIVO_MENU = Path(__file__).resolve().with_name("menu.txt")
ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_interactivo.txt")

# ■ PUEDES IMPORTAR CUALQUIER OTRO MODULO COMO ACCIONES.
# ■ SI NO QUIERES USAR FUNCIONES, ELIMINA EL IMPORT Y USA: ACCIONES = None


def main():
    menu_principal = Over_Main(
        tipo_index="a",
        b_mode_all=True,
        b_loop=True,
    )

    if ACCIONES is not None:
        ACCIONES.The_X_Men = menu_principal

    preparador = PreparadorMenu(
        ruta_menu=ARCHIVO_MENU,
        xindex=menu_principal,
        acciones=ACCIONES,
        titulo_raiz="Menu",
        pad_x=5,
    )

    try:
        preparador.cargar_y_crear_menu()
    except ErrorMenu as error:
        # ■ DETENGO EL ARRANQUE SI LA CONFIGURACION NO ES SEGURA.
        raise SystemExit(f"\nERROR AL CARGAR EL MENU\n{error}") from None

    titulo_principal = preparador.seccion_principal
    retorno = menu_principal.mystyca(
        titulo=titulo_principal,
        head_datapush=titulo_principal,
        pad_x=5,
    )
    print(f"■■■ THE END en main() ■■■ {retorno if retorno else 'Sin retorno'} ")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    os.system("cls" if os.name == "nt" else "clear")
    main()
