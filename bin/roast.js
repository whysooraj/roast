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
const force = flags.has("--force");

const MANIFEST_NAME = ".roast-manifest";

function resolveManifestPath(skillDest, rel) {
  if (!rel) return null;
  if (rel.startsWith("/") || path.isAbsolute(rel)) return null;
  if (rel.split(/[\\/]/).includes("..")) return null;
  const base = path.resolve(skillDest);
  const target = path.resolve(skillDest, rel);
  if (!target.startsWith(base + path.sep)) return null;
  if (fs.existsSync(base)) {
    const realRoot = fs.realpathSync(base);
    const parentDir = path.dirname(target);
    if (fs.existsSync(parentDir)) {
      const realParent = fs.realpathSync(parentDir);
      if (realParent !== realRoot && !realParent.startsWith(realRoot + path.sep)) {
        return null;
      }
    }
  }
  return target;
}

function listFilesRel(rootDir, baseDir = rootDir) {
  const results = [];
  for (const entry of fs.readdirSync(rootDir, { withFileTypes: true })) {
    const full = path.join(rootDir, entry.name);
    if (entry.isDirectory()) {
      results.push(...listFilesRel(full, baseDir));
    } else if (entry.isFile()) {
      results.push(path.relative(baseDir, full).split(path.sep).join("/"));
    }
  }
  return results.sort();
}

function removeEmptyDirs(dir) {
  if (!fs.existsSync(dir)) return;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      removeEmptyDirs(path.join(dir, entry.name));
    }
  }
  try {
    fs.rmdirSync(dir);
  } catch {
    // Directory not empty; preserve user files.
  }
}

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
      const skillDest = path.join(dest, s);
      if (!fs.existsSync(skillDest)) continue;
      const manifestPath = path.join(skillDest, MANIFEST_NAME);
      if (fs.existsSync(manifestPath)) {
        const tracked = fs
          .readFileSync(manifestPath, "utf8")
          .split(/\r?\n/)
          .filter(Boolean);
        for (const rel of tracked) {
          const targetFile = resolveManifestPath(skillDest, rel);
          if (!targetFile) continue;
          if (fs.existsSync(targetFile) && fs.statSync(targetFile).isFile()) {
            fs.unlinkSync(targetFile);
          }
        }
        fs.unlinkSync(manifestPath);
      }
      removeEmptyDirs(skillDest);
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
    const skillDest = path.join(dest, s);
    const manifestPath = path.join(skillDest, MANIFEST_NAME);
    if (fs.existsSync(skillDest) && !force) {
      if (!fs.existsSync(manifestPath)) {
        console.error(
          `error: conflict in ${skillDest} (missing ${MANIFEST_NAME}; use --force to overwrite)`
        );
        process.exit(1);
      }
      const tracked = new Set(
        fs
          .readFileSync(manifestPath, "utf8")
          .split(/\r?\n/)
          .filter((rel) => resolveManifestPath(skillDest, rel) !== null)
      );
      const existing = listFilesRel(skillDest).filter((f) => f !== MANIFEST_NAME);
      for (const rel of existing) {
        if (!tracked.has(rel)) {
          console.error(
            `error: conflict in ${skillDest} (untracked file: ${rel}; use --force to overwrite)`
          );
          process.exit(1);
        }
      }
    }
  }

  for (const s of skills) {
    const skillSrc = path.join(srcDir, s);
    const skillDest = path.join(dest, s);
    fs.cpSync(skillSrc, skillDest, { recursive: true });
    const files = listFilesRel(skillSrc);
    fs.writeFileSync(path.join(skillDest, MANIFEST_NAME), files.join("\n") + "\n");
  }
  console.log(`installed [${skills.join(", ")}] -> ${dest}`);
}
