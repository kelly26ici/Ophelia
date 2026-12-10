import { auth } from "@/lib/auth";
import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";

async function proxy(
  req: NextRequest,
  context: { params: Promise<{ _path: string[] }> },
): Promise<Response> {
  const apiUrl = process.env.LANGGRAPH_API_URL;
  if (!apiUrl) {
    return NextResponse.json(
      { error: "LANGGRAPH_API_URL is not configured" },
      { status: 500 },
    );
  }

  let token: string | undefined;
  try {
    const tokenEndpoint = auth.token as () => Promise<{
      data?: { token?: string } | null;
      error?: unknown;
    }>;
    const { data, error } = await tokenEndpoint();
    if (!error && typeof data?.token === "string") token = data.token;
  } catch {
    token = undefined;
  }
  if (!token) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { _path } = await context.params;
  const target = `${apiUrl.replace(/\/$/, "")}/${_path.join("/")}${req.nextUrl.search}`;

  const headers = new Headers(req.headers);
  headers.delete("host");
  headers.delete("cookie");
  headers.set("authorization", `Bearer ${token}`);

  const hasBody = !["GET", "HEAD"].includes(req.method);
  const upstream = await fetch(target, {
    method: req.method,
    headers,
    body: hasBody ? req.body : undefined,
    ...(hasBody ? ({ duplex: "half" } as Record<string, unknown>) : {}),
  });

  const responseHeaders = new Headers(upstream.headers);
  responseHeaders.delete("content-encoding");
  responseHeaders.delete("content-length");

  return new Response(upstream.body, {
    status: upstream.status,
    statusText: upstream.statusText,
    headers: responseHeaders,
  });
}

export {
  proxy as GET,
  proxy as POST,
  proxy as PUT,
  proxy as PATCH,
  proxy as DELETE,
  proxy as OPTIONS,
};
