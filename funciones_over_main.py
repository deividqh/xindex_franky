from XindeX.Sdata import Sdata                 # ■ AYUDA PARA EL OVER-MAIN PARA PEDIR DATOS SEGUROS AL USUARIO
# Declaramos la variable global para este módulo (se llenará automáticamente desde over_main.py)
The_X_Men = None


def  pitagoras():
    print("\n✅ Pitagoras.")

def tales():
    print("\n✅ Tales.")

def oceanos():
    print("\n✅ Oceanos.")

def montañas():
    # Ejemplo de uso de Sdata
    SD = Sdata.get_data(key_dict='cont', tipo=str, msg_entrada='INTRO Continente: ', permite_nulo=False)
    print(f'Introducido {SD["cont"]} ')

def continentes(what_continente=None):
    print("\n✅ Contientes.")
    if what_continente:
        print(f'Introducido {what_continente} ')


def alta_edad():
    print("\n✅ Alta Edad Media.")

def baja_edad():
    print("\n✅ Baja Edad Media.")

def guerra_mundial(what_war):
    print(f"\n✅ {what_war}ª Guerra Mundial.")
    

