export async function GET(request: Request) {
    if (process.env.NEXT_PUBLIC_AQUAFLOW_DEMO === "true") {
      return Response.json(
        { error: "Demo mode: API disabled" },
        { status: 404 }
      );
    }

  const passos =
    new URL(request.url).searchParams.get("passos") ?? "0";

  const base =
    process.env.AQUAFLOW_API_URL ?? "http://127.0.0.1:8001";

  try {
    const url = new URL("/api/telemetry", base);
    url.searchParams.set("passos", passos);

    const response = await fetch(url, {
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });

    return Response.json(await response.json(), {
      status: response.status,
    });
  } catch {
    return Response.json(
      { error: "API de telemetria indisponivel" },
      { status: 503 },
    );
  }
}
