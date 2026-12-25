from pathlib import Path
from XindeX.many_menus import Many_Menus

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# Aquí, defines el módulo donde se encontrarán las funciones del menu. Es opcional.
# import funciones_over_main as FUNCIONES_MENU

try:
    import funciones_over_main as FUNCIONES_MENU
except ImportError:
    FUNCIONES_MENU = None

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_interactivo.txt")
# ARCHIVO_MENU = Path(__file__).resolve().with_name("menu.txt")
# ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_vacio.txt")

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
if __name__ == "__main__":
    menus = Many_Menus(tipo_index="a", b_mode_all=True, b_loop=True)
    menus.ejecutar_menu(archivo_menu=ARCHIVO_MENU, acciones=FUNCIONES_MENU)
