import { createServer } from "node:http";
import { createReadStream, existsSync } from "node:fs";
import { dirname, extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const root = __dirname;
const workspaceRoot = dirname(root);
const port = Number(process.env.PORT || 4173);
const backendOrigin = process.env.BACKEND_ORIGIN || "http://127.0.0.1:8000";

const mimeTypes = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
};

createServer(async (request, response) => {
  const url = new URL(request.url || "/", `http://${request.headers.host}`);

  if (url.pathname.startsWith("/api/") || url.pathname === "/health") {
    proxyRequest(request, response, url);
    return;
  }

  try {
    await serveStatic(url.pathname, response);
  } catch {
    response.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    response.end("Not found");
  }
}).listen(port, () => {
  console.log(`SmartRetail frontend running at http://127.0.0.1:${port}`);
  console.log(`Proxying API traffic to ${backendOrigin}`);
});

function proxyRequest(clientRequest, clientResponse, url) {
  const target = new URL(url.pathname + url.search, backendOrigin);
  const proxyRequest = fetch(target, {
    method: clientRequest.method,
    headers: filterHeaders(clientRequest.headers),
    body: canHaveBody(clientRequest.method) ? clientRequest : undefined,
    duplex: canHaveBody(clientRequest.method) ? "half" : undefined,
  });

  proxyRequest
    .then(async (proxyResponse) => {
      const headers = {};
      proxyResponse.headers.forEach((value, key) => {
        if (key.toLowerCase() !== "content-encoding") {
          headers[key] = value;
        }
      });
      clientResponse.writeHead(proxyResponse.status, headers);
      if (proxyResponse.body) {
        for await (const chunk of proxyResponse.body) {
          clientResponse.write(chunk);
        }
      }
      clientResponse.end();
    })
    .catch((error) => {
      clientResponse.writeHead(502, { "Content-Type": "application/json; charset=utf-8" });
      clientResponse.end(JSON.stringify({ detail: `Proxy error: ${error.message}` }));
    });
}

async function serveStatic(pathname, response) {
  const safePath = pathname === "/" ? "/index.html" : pathname;
  const relativePath = safePath.replace(/^\/+/, "");

  if (safePath.startsWith("/report_assets/")) {
    const reportPath = normalize(join(workspaceRoot, relativePath));
    const reportRoot = join(workspaceRoot, "report_assets");
    if (!reportPath.startsWith(reportRoot) || !existsSync(reportPath)) {
      response.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
      response.end("Report asset not found");
      return;
    }
    const ext = extname(reportPath).toLowerCase();
    response.writeHead(200, { "Content-Type": mimeTypes[ext] || "application/octet-stream" });
    createReadStream(reportPath).pipe(response);
    return;
  }

  const candidate = normalize(join(root, relativePath));
  const finalPath = candidate.startsWith(root) && existsSync(candidate) ? candidate : join(root, "index.html");
  const ext = extname(finalPath).toLowerCase();
  const contentType = mimeTypes[ext] || "application/octet-stream";

  response.writeHead(200, { "Content-Type": contentType });
  createReadStream(finalPath).pipe(response);
}

function canHaveBody(method = "GET") {
  return !["GET", "HEAD"].includes(method.toUpperCase());
}

function filterHeaders(headers) {
  const nextHeaders = new Headers();
  Object.entries(headers).forEach(([key, value]) => {
    if (value && key.toLowerCase() !== "host") {
      nextHeaders.set(key, value);
    }
  });
  return nextHeaders;
}
