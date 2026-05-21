import { createRequire } from "node:module";
import path from "node:path";

const require = createRequire(import.meta.url);
const workspaceRoot = path.join(import.meta.dirname, "..");
const nextRoot = path.join(workspaceRoot, "node_modules", "next");

function requireNext(subpath = "") {
  return require(path.join(nextRoot, subpath));
}

export function debugPaths() {
  return { workspaceRoot, nextRoot, meta: import.meta.url };
}

export async function inspectNextBuildExports() {
  const buildModule = requireNext(path.join("dist", "build", "index.js"));
  return Object.keys(buildModule);
}

export async function runNextBuild() {
  const buildModule = requireNext(path.join("dist", "build", "index.js"));
  const build = buildModule.default ?? buildModule;
  const appDir = path.join(workspaceRoot, "apps", "web");
  return build(appDir);
}

export async function startNextDevServer(port = 3000) {
  const { default: next } = requireNext(path.join("dist", "server", "next.js"));
  const appDir = path.join(workspaceRoot, "apps", "web");
  const app = next({ dev: true, dir: appDir, port, hostname: "127.0.0.1" });
  const handle = app.getRequestHandler();
  await app.prepare();

  const http = require("node:http");
  const server = http.createServer((req, res) => handle(req, res));

  await new Promise((resolve) => {
    server.listen(port, "127.0.0.1", resolve);
  });

  return { port };
}
