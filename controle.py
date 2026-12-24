volume = 40.0
bomba_ligada = False
bloqueio = False

print("AquaFlow - Controle Manual Virtual")
print("Comandos: start, stop, passo, reset, sair")

while True:
    estado = "LIGADA" if bomba_ligada else "DESLIGADA"
    print(f"\nNivel: {volume:.1f}% | Bomba: {estado} | Bloqueio: {bloqueio}")

    comando = input("Operador > ").strip().lower()

    if comando == "start":
        if bloqueio or volume >= 95:
            print("Partida bloqueada.")
        else:
            bomba_ligada = True

    elif comando == "stop":
        bomba_ligada = False

    elif comando == "passo":
        entrada = 15 if bomba_ligada else 0
        saida = 5

        volume = max(0, min(100, volume + entrada - saida))

        if volume >= 95:
            bomba_ligada = False
            bloqueio = True
            print("ALARME: nivel alto!")

    elif comando == "reset":
        if volume < 95:
            bloqueio = False
        else:
            print("Nivel ainda elevado.")

    elif comando == "sair":
        break

    else:
        print("Comando desconhecido.")
