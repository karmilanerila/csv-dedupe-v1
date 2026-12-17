"""Writes entry.txt: a short Node program (main.mjs) that deduplicates CSV.

Architecture, chosen by local benchmark against four alternatives
(split+output-array, indexOf scan, Buffer byte scan, streaming readline):
one read, one split, in-place compaction of the lines array (no second
array), exactly one Set probe per data row, one join, one write.
"""

ENTRY = """// Whole-line CSV dedupe: one read, one split, compact in place, one write.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
const [argIn, argOut] = process.argv.slice(2);
const jobs = argIn ? [[argIn, argOut]]
  : readdirSync('/input').filter(n => n.endsWith('.in'))
      .map(n => [`/input/${n}`, `/output/${n.slice(0, -3)}.out`]);
for (const [src, dst] of jobs) {
  const text = readFileSync(src, 'utf8');
  if (!text) { writeFileSync(dst, ''); continue; }
  const lines = text.split('\\n');
  if (lines.at(-1) === '') lines.pop(); // ignore one trailing empty line
  const seen = new Set();
  let writeAt = 1; // lines[0]: header, printed once unchanged
  for (let i = 1; i < lines.length; i++) {
    const row = lines[i];
    // One Set probe per row: add() grows the set only for a new row.
    if (seen.size < seen.add(row).size) lines[writeAt++] = row;
  }
  lines.length = writeAt;
  writeFileSync(dst, lines.join('\\n') + '\\n');
}
"""


def main() -> None:
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(ENTRY)


if __name__ == "__main__":
    main()
