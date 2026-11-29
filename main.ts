// WRECKSMITH-style news-image entry for news-image-20261129 (Node 22,
// standard library only). The image is drawn by build_entry.py and
// shipped beside this file as entry.png; this program copies it to
// /output/entry.png, deterministically, with no network.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const here = new URL(".", import.meta.url).pathname;
const src = join(here, "entry.png");
const out = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

if (!existsSync(src)) {
  console.error("main.ts: entry.png is missing beside main.ts");
  process.exitCode = 1;
} else {
  const bytes = statSync(src).size;
  const head = readFileSync(src).subarray(0, 24);
  const png = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = png.every((v, i) => head[i] === v);
  const width = isPng ? head.readUInt32BE(16) : 0;
  const height = isPng ? head.readUInt32BE(20) : 0;
  if (!isPng || bytes > 1048576 || width > 1024 || height > 1024) {
    console.error(
      `main.ts: entry.png fails the gate: ${bytes} bytes, ${width}x${height}px`,
    );
    process.exitCode = 1;
  } else {
    mkdirSync(out, { recursive: true });
    copyFileSync(src, join(out, "entry.png"));
    console.log(`main.ts: wrote entry.png (${bytes} bytes, ${width}x${height})`);
  }
}
