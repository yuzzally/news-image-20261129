// Entrypoint for the news-image-20261129 entry.
//
// Regenerates the broadsheet image with the deterministic Python
// generator, then copies the result into the harness output
// directory. Node.js standard library only, no dependencies.
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(here, "out");

// Rebuild the image from scratch; build_entry.py is deterministic,
// so the bytes are identical on every run.
execFileSync("python3", ["build_entry.py"], { cwd: here, stdio: "inherit" });

if (!existsSync(outDir)) {
  mkdirSync(outDir, { recursive: true });
}

copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
console.log(`wrote entry.png (${join(outDir, "entry.png")})`);
