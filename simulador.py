CAPACIDADE = 100.0
volume = 40.0

vazao_entrada = 15.0
vazao_saida = 5.0
intervalo = 10

print("AquaFlow - Simulador Industrial")
print("-" * 45)

for etapa in range(1, 7):
    variacao = (vazao_entrada - vazao_saida) * intervalo / 60

    volume = max(0, min(CAPACIDADE, volume + variacao))

    nivel = volume / CAPACIDADE * 100
    tempo = etapa * intervalo

    print(f"Tempo: {tempo:2d}s | Volume: {volume:.2f} L | Nivel: {nivel:.2f}%")
