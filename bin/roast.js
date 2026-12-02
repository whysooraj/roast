#!/usr/bin/env node
const fs = require("fs");
const path = require("path");
const os = require("os");

const args = process.argv.slice(2);
const flags = new Set(args.filter((a) => a.startsWith("--")));
const positional = args.filter((a) => !a.startsWith("--"));

const dryRun = flags.has("--dry-run");
const statusOnly = flags.has("--status") || flags.has("--check");
const uninstall = flags.has("--uninstall");

const home = os.homedir();
const srcDir = path.resolve(__dirname, "..", "skills");

const skills = fs.readdirSync(srcDir).filter((d) => {
  const full = path.join(srcDir, d);
  if (!fs.statSync(full).isDirectory()) return false;
  if (!fs.existsSync(path.join(full, "SKILL.md"))) {
    console.warn(`skipping ${d}: missing SKILL.md`);
    return false;
  }
  return true;
});

if (skills.length === 0) {
  console.error("error: no valid skills found");
  process.exit(1);
}

const candidates = [
  path.join(home, ".agents", "skills"),
  path.join(home, ".claude", "skills"),
  path.join(home, ".gemini", "skills"),
  path.join(home, ".codex", "skills"),
  path.join(home, ".config", "opencode", "skills"),
];

const targets = positional[0]
  ? [path.resolve(positional[0])]
  : candidates.filter((d) => fs.existsSync(path.dirname(d)));

if (targets.length === 0) targets.push(path.join(home, ".agents", "skills"));

for (const dest of targets) {
  if (statusOnly) {
    const installed = skills.filter((s) =>
      fs.existsSync(path.join(dest, s, "SKILL.md"))
    );
    const missing = skills.filter((s) => !installed.includes(s));
    console.log(`${dest}: installed=[${installed.join(", ")}] missing=[${missing.join(", ")}]`);
    continue;
  }

  if (uninstall) {
    if (dryRun) {
      console.log(`[dry-run] would uninstall [${skills.join(", ")}] from ${dest}`);
      continue;
    }
    for (const s of skills) {
      fs.rmSync(path.join(dest, s), { recursive: true, force: true });
    }
    console.log(`uninstalled [${skills.join(", ")}] from ${dest}`);
    continue;
  }

  if (dryRun) {
    console.log(`[dry-run] would install [${skills.join(", ")}] -> ${dest}`);
    continue;
  }

  fs.mkdirSync(dest, { recursive: true });
  for (const s of skills) {
    fs.cpSync(path.join(srcDir, s), path.join(dest, s), { recursive: true });
  }
  console.log(`installed [${skills.join(", ")}] -> ${dest}`);
}
