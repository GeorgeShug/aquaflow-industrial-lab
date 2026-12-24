CAPACIDADE = 100.0
VAZAO_ENTRADA = 15.0
VAZAO_SAIDA = 5.0
INTERVALO = 10


def atualizar_volume(volume, bomba_ligada):
    entrada = VAZAO_ENTRADA if bomba_ligada else 0.0

    variacao = (
        (entrada - VAZAO_SAIDA) * INTERVALO / 60
    )

    return max(0.0, min(CAPACIDADE, volume + variacao))


def calcular_nivel(volume):
    return volume / CAPACIDADE * 100
