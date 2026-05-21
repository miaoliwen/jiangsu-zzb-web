/**
 * Next 在 Windows 上若原生 SWC DLL 失败，会回退到 node_modules/next/wasm/ 下的 wasm。
 * 将已安装的 @next/swc-wasm-nodejs 同步到该目录，避免仅提示「was not installed」。
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const src = path.join(root, "node_modules", "@next", "swc-wasm-nodejs");
const dst = path.join(root, "node_modules", "next", "wasm", "@next", "swc-wasm-nodejs");

function copyDir(from, to) {
  if (!fs.existsSync(from)) return false;
  fs.mkdirSync(to, { recursive: true });
  for (const name of fs.readdirSync(from)) {
    const s = path.join(from, name);
    const d = path.join(to, name);
    if (fs.statSync(s).isDirectory()) copyDir(s, d);
    else fs.copyFileSync(s, d);
  }
  return true;
}

if (copyDir(src, dst)) {
  console.log("[copy-next-swc-wasm] synced to", path.relative(root, dst));
}
