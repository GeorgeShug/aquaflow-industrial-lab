export async function GET(request: Request) {
    if (process.env.NEXT_PUBLIC_AQUAFLOW_DEMO === "true") {
      return Response.json(
        { error: "Demo mode: API disabled" },
        { status: 404 }
      );
    }

  const params = new URL(request.url).searchParams;
  const simulationId = params.get("simulation_id") ?? "";
  const limit = params.get("limit") ?? "60";

  const uuidPattern =
    /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

  if (!uuidPattern.test(simulationId)) {
    return Response.json(
      { error: "Identificador de sessao invalido" },
      { status: 400 },
    );
  }

  const base =
    process.env.AQUAFLOW_API_URL ?? "http://127.0.0.1:8001";

  try {
    const url = new URL(
      `/api/telemetry/history/${simulationId}`,
      base,
    );

    url.searchParams.set("limit", limit);

    const response = await fetch(url, {
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });

    return Response.json(await response.json(), {
      status: response.status,
    });
  } catch {
    return Response.json(
      { error: "Historico indisponivel" },
      { status: 503 },
    );
  }
}
