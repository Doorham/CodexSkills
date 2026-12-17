const fs = require("node:fs");
const path = require("node:path");
const { MPQArchive } = require("./upstream/mpq");
const [archivePath, gamePath, outputPath] = process.argv.slice(2);
if (!archivePath || !gamePath || !outputPath) {
  console.error("Usage: node extract-mpq.cjs ARCHIVE GAME_PATH OUTPUT_FILE");
  process.exit(2);
}
const archive = new MPQArchive(archivePath);
try {
  const name = gamePath.replaceAll("/", "\\");
  const entry = archive.getHashTableEntry(name);
  if (!entry) throw new Error("File absent from this archive: " + name);
  const block = archive.blockTable[entry.blockTableIndex];
  if (block.flags & 0x00100000) throw new Error("Patch delta requires base-file reconstruction");
  const file = archive.extractFile(name);
  if (!file) throw new Error("Entry could not be extracted");
  const data = Buffer.from(file);
  if (data.length !== block.size) throw new Error("Decompressed size differs from MPQ entry");
  fs.mkdirSync(path.dirname(outputPath), { recursive: true });
  fs.writeFileSync(outputPath, data, { flag: "wx" });
  console.log(JSON.stringify({ archive: archivePath, path: name, output: outputPath, bytes: data.length }));
} finally {
  archive.close();
}
