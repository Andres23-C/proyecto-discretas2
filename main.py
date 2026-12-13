from gramatica import menu_gramatica
from maquina import menu_maquina


def main():
    while True:
        print("\n1. Gramatica\n2. Maquina de tinto\n0. Salir")
        op = input("Opcion: ").strip()
        if op == "1":
            menu_gramatica()
        elif op == "2":
            menu_maquina()
        elif op == "0":
            break
        else:
            print("Opcion no valida")


if __name__ == "__main__":
    main()
