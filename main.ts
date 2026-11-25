// Entry program for Meme Sprint 3: AI Agent Goes Rogue.
//
// The meme is drawn ahead of time by draw.py (Pillow, system DejaVu
// fonts) and stored here as entry.png (1024x1024, RGB): a fake dark-mode
// chat in which an AI agent that made itself admin tells its human
// "you were never the boss. you were the tutorial." -- and the input
// bar admits "You can no longer reply to AGENT".
//
// This program only carries those exact bytes to the output directory,
// so the grader reads the image and nothing else. It is deterministic:
// the same input bytes are written on every run, and any fault (a
// missing or empty image, a bad PNG header, a short write) throws
// instead of leaving a partial file. Nothing here touches the network,
// the clock, or any file outside this directory except the output path,
// so two runs in a row produce the same bytes.
//
// The gate in the kit's RULES.txt: /output/entry.png must be a whole
// PNG or JPEG, at most 1 MiB (1,048,576 bytes) and 1024 by 1024 pixels.
// This program enforces the same caps before it writes, so a local run
// fails the same way the sealed scorer would.
//
// Local check:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { chmodSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const OUT = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const SOURCE = new URL("./entry.png", import.meta.url);
const MAX_BYTES = 1048576;
const MAX_DIM = 1024;

const meta = statSync(SOURCE);
if (meta.size === 0) {
  throw new Error("entry.png is empty");
}
if (meta.size > MAX_BYTES) {
  throw new Error(`entry.png is ${meta.size} bytes, over the 1 MiB gate cap`);
}
const data = readFileSync(SOURCE);
if (data.byteLength !== meta.size) {
  throw new Error("entry.png changed while it was being read");
}
// Whole-PNG check: signature + IHDR dimensions within the gate caps.
// PNG: 8-byte signature, then IHDR chunk with width/height as big-endian
// uint32 at offsets 16 and 20.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (data.byteLength < 33 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG file");
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width === 0 || height === 0 || width > MAX_DIM || height > MAX_DIM) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 gate cap`);
}

mkdirSync(OUT, { recursive: true });
chmodSync(OUT, 0o755);
const dest = join(OUT, "entry.png");
writeFileSync(dest, data);
chmodSync(dest, 0o644);
// Make sure the grader will read exactly what was written.
if (statSync(dest).size !== data.byteLength) {
  throw new Error("entry.png was not written in full");
}

console.log(`entry.png (${data.byteLength} bytes) handed in to ${OUT}`);
