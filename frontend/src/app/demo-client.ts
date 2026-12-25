import { simularTelemetria } from "./demo-simulation";

export const MODO_DEMO =
  process.env.NEXT_PUBLIC_AQUAFLOW_DEMO === "true";

type Amostra = ReturnType<typeof simularTelemetria>;

type Evento = {
  id: number;
  tempo_s: number;
  codigo: string;
  tipo: string;
  severidade: string;
  descricao: string;
};

type Sessao = {
  amostras: Map<number, Amostra>;
  eventos: Evento[];
  passos: number;
};

const sessoes = new Map<string, Sessao>();

function obterSessao(id: string): Sessao {
  let sessao = sessoes.get(id);

  if (!sessao) {
    if (sessoes.size >= 10) {
      const antiga = sessoes.keys().next().value;
      if (antiga !== undefined) sessoes.delete(antiga);
    }

    sessao = {
      amostras: new Map(),
      eventos: [],
      passos: 0,
    };

    sessoes.set(id, sessao);
  }

  return sessao;
}

export async function aquaflowFetch(
  input: string,
  init?: RequestInit
): Promise<Response> {
  if (!MODO_DEMO) {
    return fetch(input, init);
  }

  init?.signal?.throwIfAborted();

  const url = new URL(input, "https://aquaflow.invalid");

  try {
    if (url.pathname === "/api/telemetry") {
      const passos = Number(url.searchParams.get("passos") ?? 0);
      return Response.json(simularTelemetria(passos));
    }

    if (url.pathname === "/api/telemetry/samples") {
      const { simulation_id, passos } = JSON.parse(
        String(init?.body ?? "{}")
      );

      const amostra = simularTelemetria(passos);
      const sessao = obterSessao(simulation_id);

      sessao.amostras.set(passos, amostra);

      while (sessao.amostras.size > 60) {
        const antigo = sessao.amostras.keys().next().value;
        if (antigo !== undefined) sessao.amostras.delete(antigo);
      }

      return Response.json({ success: true }, { status: 201 });
    }

    if (url.pathname === "/api/events/sync") {
      const { simulation_id, passos } = JSON.parse(
        String(init?.body ?? "{}")
      );

      simularTelemetria(passos);

      const sessao = obterSessao(simulation_id);

      for (let i = sessao.passos + 1; i <= passos; i++) {
        const anterior = simularTelemetria(i - 1);
        const atual = simularTelemetria(i);

        if (anterior.bomba_ligada !== atual.bomba_ligada) {
          sessao.eventos.push({
            id: i,
            tempo_s: atual.tempo_s,
            codigo: atual.bomba_ligada
              ? "PUMP_STARTED" : "PUMP_STOPPED",
            tipo: "EVENT",
            severidade: "INFO",
            descricao: atual.bomba_ligada
              ? "Bomba ligada" : "Bomba desligada",
          });
        }
      }

      sessao.passos = Math.max(sessao.passos, passos);

      return Response.json({ success: true });
    }

    const id = url.searchParams.get("simulation_id") ?? "";
    const sessao = obterSessao(id);

    if (url.pathname === "/api/telemetry/history") {
      const samples = [...sessao.amostras.values()]
        .sort((a, b) => a.tempo_s - b.tempo_s);

      return Response.json({ samples, count: samples.length });
    }

    if (url.pathname === "/api/events/history") {
      const events = sessao.eventos.slice(-60);
      return Response.json({ events, count: events.length });
    }

    return Response.json({ error: "Rota indisponivel" }, {
      status: 404,
    });
  } catch {
    return Response.json({ error: "Simulacao invalida" }, {
      status: 400,
    });
  }
}
