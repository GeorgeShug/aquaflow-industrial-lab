from controlador import Controlador


def main():
    c = Controlador()

    print("AquaFlow - Controle Automatico")
    print("Comandos: passo, reset, sair")

    while True:
        estado = "LIGADA" if c.bomba_ligada else "DESLIGADA"

        print(f"\nNivel: {c.nivel:.1f}%")
        print(f"Bomba: {estado} | Bloqueio: {c.bloqueio}")

        comando = input("Operador > ").strip().lower()

        if comando == "passo":
            c.passo()
            if c.bloqueio:
                print("ALARME: Intertravamento ativo!")

        elif comando == "reset":
            if c.reset():
                print("Bloqueio liberado.")
            else:
                print("Nivel ainda elevado.")

        elif comando == "sair":
            break

        else:
            print("Comando desconhecido.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSimulacao encerrada.")
