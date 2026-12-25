const CAPACIDADE = 100;
const VAZAO_ENTRADA = 15;
const VAZAO_SAIDA = 5;
const INTERVALO = 10;
const TOLERANCIA = 1e-9;

export function simularTelemetria(passos: number) {
  if (!Number.isInteger(passos) || passos < 0 || passos > 720) {
    throw new RangeError("Quantidade de passos invalida");
  }

  let volume = 40;
  let bomba = false;
  let bloqueio = false;

  function avaliar() {
    const nivel = (volume / CAPACIDADE) * 100;

    if (nivel >= 95 - TOLERANCIA) {
      bloqueio = true;
    }

    if (bloqueio) {
      bomba = false;
    } else if (nivel <= 30 + TOLERANCIA) {
      bomba = true;
    } else if (nivel >= 80 - TOLERANCIA) {
      bomba = false;
    }
  }

  for (let i = 0; i < passos; i++) {
    avaliar();

    const entrada = bomba ? VAZAO_ENTRADA : 0;

    volume = Math.max(
      0,
      Math.min(
        CAPACIDADE,
        volume + ((entrada - VAZAO_SAIDA) * INTERVALO) / 60
      )
    );

    avaliar();
  }

  return {
    tempo_s: passos * INTERVALO,
    nivel_pct: Number(((volume / CAPACIDADE) * 100).toFixed(2)),
    volume_l: Number(volume.toFixed(2)),
    capacidade_l: CAPACIDADE,
    vazao_entrada_l_min: bomba ? VAZAO_ENTRADA : 0,
    vazao_saida_l_min: VAZAO_SAIDA,
    bomba_ligada: bomba,
    bloqueio,
    modo: "automatico",
    simulacao: true,
  };
}
