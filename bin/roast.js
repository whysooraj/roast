#!/usr/bin/env node
const fs = require("fs");
const path = require("path");
const os = require("os");

const home = os.homedir();
const srcDir = path.resolve(__dirname, "..", "skills");
const skills = fs.readdirSync(srcDir).filter((d) =>
  fs.statSync(path.join(srcDir, d)).isDirectory()
);

const candidates = [
  path.join(home, ".agents", "skills"),
  path.join(home, ".claude", "skills"),
  path.join(home, ".gemini", "skills"),
  path.join(home, ".codex", "skills"),
  path.join(home, ".config", "opencode", "skills"),
];

const argTarget = process.argv[2];
const targets = argTarget
  ? [path.resolve(argTarget)]
  : candidates.filter((d) => fs.existsSync(path.dirname(d)));

if (targets.length === 0) targets.push(path.join(home, ".agents", "skills"));

for (const dest of targets) {
  fs.mkdirSync(dest, { recursive: true });
  for (const s of skills) {
    fs.cpSync(path.join(srcDir, s), path.join(dest, s), { recursive: true });
  }
  console.log(`installed [${skills.join(", ")}] -> ${dest}`);
}
