from pathlib import Path
from XindeX.many_menus import Many_Menus

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# Aquí, defines el módulo donde se encontrarán las funciones del menu. 
try:
    import funciones_menu as FUNCIONES_MENU
except ImportError:
    FUNCIONES_MENU = None

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# Aqui defines el archivo .txt que contiene el menu interactivo. 
ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_interactivo.txt")
# ARCHIVO_MENU = Path(__file__).resolve().with_name("menu.txt")
# ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_vacio.txt")

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
if __name__ == "__main__":
    menus = Many_Menus(tipo_index="a", b_mode_all=True, b_loop=True)
    menus.ejecutar_menu(archivo_menu=ARCHIVO_MENU, acciones=FUNCIONES_MENU)
