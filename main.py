from pathlib import Path
from XindeX.many_menus import Many_Menus

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# Donde se definen las funciones del menu.
import funciones_over_main as ACCIONES

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# Cambia esta ruta para elegir otro menu. Usa ACCIONES = None si no hay acciones.
ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_interactivo.txt")
# ARCHIVO_MENU = Path(__file__).resolve().with_name("menu.txt")

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■
if __name__ == "__main__":
    menus = Many_Menus(tipo_index="a", b_mode_all=True, b_loop=True)
    menus.ejecutar_menu(archivo_menu=ARCHIVO_MENU, acciones=ACCIONES)
