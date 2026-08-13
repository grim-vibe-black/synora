#!/usr/bin/env node
"use strict";

/*
 * Synora npm launcher.
 *
 * With no arguments it starts the interactive menu (drag-and-drop prompts,
 * pick an operation). Any arguments are passed straight through to the Python
 * CLI, e.g. `synora combine video.mp4 audio.mp3`.
 *
 * The Python package travels inside this npm package; PYTHONPATH points at it
 * so `python -m synora` resolves from ANY working directory. Output is always
 * written to the user's Desktop/Synora folder, never the cwd.
 */

const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");

const ROOT = path.resolve(__dirname, "..");
const MODULE_DIR = path.join(ROOT, "synora");
const PYTHON = process.env.SYNORA_PYTHON || "python";

if (!fs.existsSync(path.join(MODULE_DIR, "__init__.py"))) {
  console.error(`synora: python package not found at ${MODULE_DIR}`);
  process.exit(1);
}

const pythonPath = [ROOT, process.env.PYTHONPATH].filter(Boolean).join(path.delimiter);
const env = Object.assign({}, process.env, { PYTHONPATH: pythonPath });

const child = spawn(PYTHON, ["-m", "synora", ...process.argv.slice(2)], {
  stdio: "inherit",
  env,
});

child.on("error", (err) => {
  console.error(`synora: failed to start python (${err.message})`);
  console.error("synora: make sure python is on PATH (or set SYNORA_PYTHON) and run:");
  console.error("synora:   python -m pip install faster-whisper");
  process.exit(1);
});

child.on("exit", (code, signal) => {
  if (signal) {
    process.kill(process.pid, signal);
  } else {
    process.exit(code == null ? 1 : code);
  }
});
