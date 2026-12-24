NIVEL_MINIMO = 30
NIVEL_MAXIMO = 80
NIVEL_CRITICO = 95

nivel = 40.0
bomba_ligada = False
bloqueio = False

print("AquaFlow - Controle Automatico")
print("Comandos: passo, reset, sair")

while True:
    estado = "LIGADA" if bomba_ligada else "DESLIGADA"

    print(f"\nNivel: {nivel:.1f}%")
    print(f"Bomba: {estado} | Bloqueio: {bloqueio}")

    comando = input("Operador > ").strip().lower()

    if comando == "passo":

        if bloqueio or nivel >= NIVEL_CRITICO:
            bomba_ligada = False
            bloqueio = True

        elif nivel <= NIVEL_MINIMO:
            bomba_ligada = True

        elif nivel >= NIVEL_MAXIMO:
            bomba_ligada = False

        entrada = 15 if bomba_ligada else 0
        saida = 5

        nivel = max(0, min(100, nivel + entrada - saida))

        if nivel >= NIVEL_CRITICO:
            bomba_ligada = False
            bloqueio = True
            print("ALARME: Nivel critico!")

        elif nivel >= NIVEL_MAXIMO:
            bomba_ligada = False

        elif nivel <= NIVEL_MINIMO and not bloqueio:
            bomba_ligada = True

    elif comando == "reset":
        if nivel < NIVEL_CRITICO:
            bloqueio = False
            print("Bloqueio liberado.")
        else:
            print("Nivel ainda elevado.")

    elif comando == "sair":
        break

    else:
        print("Comando desconhecido.")
