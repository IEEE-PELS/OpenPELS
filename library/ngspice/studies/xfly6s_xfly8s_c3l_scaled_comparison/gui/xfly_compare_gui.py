#!/usr/bin/env python3
"""Local web GUI for Xfly6S, Xfly8S, and C3L NGSpice comparisons."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import uuid
import webbrowser
from html import escape as html_escape
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote

os.environ.setdefault("MPLCONFIGDIR", str(Path("tmp/matplotlib").resolve()))
os.environ.setdefault("XDG_CACHE_HOME", str(Path("tmp").resolve()))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def find_repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / ".git").exists():
            return parent
    return here.parents[5]


REPO_ROOT = find_repo_root()
STUDY_DIR = Path(__file__).resolve().parents[1]
NETLIST_DIR = STUDY_DIR / "netlists"
ASSET_DIR = STUDY_DIR / "gui" / "assets"
RUN_ROOT = REPO_ROOT / "output" / "xfly_gui"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
DEFAULT_VIN = 3.6
DEFAULT_IOUT_TARGET = 4.0
DEFAULT_LOUT_NH = 3.0
DEFAULT_CFLY_NF = 100.0
DEFAULT_SWITCHING_FREQUENCY_MHZ = 100.0
DEFAULT_FREQUENCY_BY_TOPOLOGY_MHZ = {"xfly6s": 100.0, "xfly8s": 50.0, "c3l": 50.0}
DEFAULT_MAX_STEP_PS = 200.0
DEFAULT_GATE_DRIVE_V = 1.8
DEFAULT_GATE_CAP_PF = 20.0
COUT = 100e-9
CIN = 1e-6
MIN_DUTY = 0.12
MAX_DUTY = 0.78

TOPOLOGIES: dict[str, dict[str, Any]] = {
    "xfly6s": {
        "label": "Xfly6S",
        "switch_count": 6,
        "duty_gain": 0.9683,
        "template": NETLIST_DIR / "xfly6s_transient.cir",
        "raw_old": "output/xfly6s_transient/xfly6s_transient.raw",
        "csv_old": "output/xfly6s_transient/xfly6s_transient_timeseries.csv",
        "caps": [
            ("Cfly1", "v(cfly1_p)", "v(l_sw)"),
            ("Cfly2", "v(cfly2_p)", "v(r_sw)"),
        ],
        "required": [
            "time",
            "v(cin_int)",
            "v(vout)",
            "v(co_int)",
            "v(l_sw)",
            "v(r_sw)",
            "v(cfly1_p)",
            "v(cfly2_p)",
            "i(l1)",
            "i(vl2sense)",
            "i(vvin)",
        ],
    },
    "c3l": {
        "label": "C3L",
        "switch_count": 8,
        "duty_gain": 0.9566,
        "template": NETLIST_DIR / "c3l_transient.cir",
        "raw_old": "output/c3l_transient/c3l_transient.raw",
        "csv_old": "output/c3l_transient/c3l_transient_timeseries.csv",
        "caps": [
            ("Cfly left", "v(cfly_l_p)", "v(l_bot)"),
            ("Cfly right", "v(cfly_r_p)", "v(r_bot)"),
        ],
        "required": [
            "time",
            "v(cin_int)",
            "v(vout)",
            "v(co_int)",
            "v(l_sw)",
            "v(r_sw)",
            "v(l_bot)",
            "v(r_bot)",
            "v(cfly_l_p)",
            "v(cfly_r_p)",
            "i(l1)",
            "i(vl2sense)",
            "i(vvin)",
        ],
    },
    "xfly8s": {
        "label": "Xfly8S",
        "switch_count": 8,
        "duty_gain": 0.9600,
        "template": NETLIST_DIR / "xfly8s_transient.cir",
        "raw_old": "output/xfly8s_transient/xfly8s_transient.raw",
        "csv_old": "output/xfly8s_transient/xfly8s_transient_timeseries.csv",
        "caps": [
            ("Cfly1", "v(cfly1_p)", "v(l_bot)"),
            ("Cfly2", "v(cfly2_p)", "v(r_bot)"),
        ],
        "required": [
            "time",
            "v(cin_int)",
            "v(vout)",
            "v(co_int)",
            "v(l_sw)",
            "v(r_sw)",
            "v(l_bot)",
            "v(r_bot)",
            "v(cfly1_p)",
            "v(cfly2_p)",
            "i(l1)",
            "i(vl2sense)",
            "i(vvin)",
        ],
    },
}


HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Xfly / C3L Comparison GUI - Chen / Kudva</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f5f7f8;
      --ink: #172026;
      --muted: #65727d;
      --line: #ccd5db;
      --panel: #ffffff;
      --blue: #2563eb;
      --green: #15803d;
      --amber: #b45309;
      --red: #b91c1c;
      --shadow: 0 12px 34px rgba(22, 32, 38, 0.08);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      background: var(--bg);
      color: var(--ink);
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
    }
    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 18px;
      padding: 18px 22px;
      border-bottom: 1px solid var(--line);
      background: #ffffff;
      position: sticky;
      top: 0;
      z-index: 5;
    }
    h1 {
      font-size: 20px;
      line-height: 1.2;
      margin: 0;
      font-weight: 720;
    }
    .status {
      min-width: 220px;
      text-align: right;
      color: var(--muted);
      font-size: 13px;
      white-space: nowrap;
    }
    main {
      display: grid;
      grid-template-columns: minmax(290px, 360px) minmax(0, 1fr);
      min-height: calc(100vh - 61px);
    }
    aside {
      padding: 18px;
      border-right: 1px solid var(--line);
      background: #fbfcfd;
    }
    section.results {
      padding: 18px;
      min-width: 0;
    }
    .topology-strip {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 14px;
    }
    .topology-card {
      background: #ffffff;
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      overflow: hidden;
      min-width: 0;
      margin: 0;
    }
    .topology-card b {
      display: block;
      padding: 10px 12px;
      border-bottom: 1px solid #e5ebef;
      color: #31414c;
      font-size: 13px;
      font-weight: 760;
    }
    .topology-image-frame {
      height: 210px;
      background: #ffffff;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 10px;
    }
    .topology-image-frame img {
      display: block;
      width: 100%;
      height: 100%;
      object-fit: contain;
    }
    .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
    }
    .controls {
      display: flex;
      flex-direction: column;
      gap: 18px;
      padding: 16px;
    }
    .control {
      display: grid;
      gap: 8px;
    }
    .label-row {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
    }
    label {
      font-size: 13px;
      font-weight: 680;
    }
    .value {
      color: var(--muted);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
    }
    input[type="range"] {
      width: 100%;
      accent-color: var(--blue);
    }
    input[type="number"] {
      width: 100%;
      min-height: 36px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 7px 9px;
      color: var(--ink);
      background: white;
      font: inherit;
    }
    .two {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .three {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
    }
    .checks {
      display: grid;
      grid-template-columns: 1fr;
      gap: 8px;
    }
    .check {
      display: flex;
      align-items: center;
      gap: 9px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 8px 9px;
      background: #ffffff;
    }
    .check input { accent-color: var(--green); }
    .actions {
      display: grid;
      grid-template-columns: 1fr;
      gap: 10px;
    }
    button {
      min-height: 40px;
      border: 1px solid #174ea6;
      border-radius: 6px;
      background: var(--blue);
      color: #ffffff;
      font-weight: 720;
      cursor: pointer;
      font: inherit;
    }
    button:disabled {
      opacity: 0.62;
      cursor: progress;
    }
    .meta {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 14px;
    }
    .metric {
      background: #ffffff;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 11px 12px;
      min-height: 66px;
    }
    .metric b {
      display: block;
      font-size: 12px;
      color: var(--muted);
      margin-bottom: 6px;
    }
    .metric span {
      font-size: 18px;
      font-weight: 760;
      font-variant-numeric: tabular-nums;
    }
    .plot-wrap {
      background: #ffffff;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      box-shadow: var(--shadow);
      min-height: 650px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .plot-wrap img {
      display: block;
      width: 100%;
      height: auto;
    }
    .sweep-panel {
      margin-top: 14px;
      padding: 14px;
    }
    .sweep-header {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 14px;
      margin-bottom: 10px;
    }
    .sweep-header h2 {
      margin: 0;
      font-size: 18px;
      line-height: 1.25;
    }
    .sweep-status {
      color: var(--muted);
      font-size: 13px;
      font-variant-numeric: tabular-nums;
      text-align: right;
    }
    .sweep-progress-track {
      height: 10px;
      overflow: hidden;
      border-radius: 999px;
      background: #dfe7ec;
    }
    .sweep-progress-fill {
      width: 0%;
      height: 100%;
      border-radius: inherit;
      background: linear-gradient(90deg, var(--blue), #14b8a6);
      transition: width 180ms ease;
    }
    .sweep-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-top: 14px;
    }
    .sweep-chart {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #ffffff;
      padding: 12px;
      min-width: 0;
    }
    .sweep-chart h3 {
      margin: 0 0 8px;
      font-size: 14px;
    }
    .sweep-chart svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 8px;
      color: var(--muted);
      font-size: 12px;
    }
    .legend span {
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }
    .legend i {
      width: 14px;
      height: 3px;
      border-radius: 999px;
      display: inline-block;
    }
    .placeholder {
      color: var(--muted);
      font-size: 14px;
      padding: 30px;
      text-align: center;
    }
    .progress-card {
      width: min(520px, calc(100% - 44px));
      display: grid;
      gap: 14px;
      padding: 28px;
      color: var(--ink);
      text-align: left;
    }
    .progress-title {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 14px;
      font-size: 14px;
      font-weight: 720;
    }
    .progress-title span {
      color: var(--muted);
      font-size: 12px;
      font-weight: 650;
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }
    .progress-track {
      position: relative;
      height: 10px;
      overflow: hidden;
      border-radius: 999px;
      background: #dfe7ec;
    }
    .progress-track::before {
      content: "";
      position: absolute;
      inset: 0;
      width: 42%;
      border-radius: inherit;
      background: linear-gradient(90deg, var(--blue), #14b8a6);
      animation: progress-slide 1.1s ease-in-out infinite;
    }
    .progress-meta {
      color: var(--muted);
      font-size: 13px;
      line-height: 1.45;
    }
    @keyframes progress-slide {
      0% { transform: translateX(-105%); }
      50% { transform: translateX(70%); }
      100% { transform: translateX(245%); }
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 14px;
      background: #ffffff;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      box-shadow: var(--shadow);
      font-size: 13px;
    }
    th, td {
      padding: 9px 10px;
      border-bottom: 1px solid #e5ebef;
      text-align: right;
      font-variant-numeric: tabular-nums;
    }
    th:first-child, td:first-child { text-align: left; }
    th {
      background: #eef3f6;
      color: #31414c;
      font-size: 12px;
    }
    tr:last-child td { border-bottom: 0; }
    .error {
      color: var(--red);
      font-weight: 650;
      white-space: pre-wrap;
    }
    @media (max-width: 980px) {
      main { grid-template-columns: 1fr; }
      aside { border-right: 0; border-bottom: 1px solid var(--line); }
      .topology-strip { grid-template-columns: 1fr; }
      .topology-image-frame { height: 240px; }
      .sweep-grid { grid-template-columns: 1fr; }
      .meta { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      header { align-items: flex-start; flex-direction: column; }
      .status { text-align: left; min-width: 0; }
    }
    @media (max-width: 560px) {
      .two, .three, .meta { grid-template-columns: 1fr; }
      th, td { padding: 8px 7px; font-size: 12px; }
    }
  </style>
</head>
<body>
  <header>
    <h1>Xfly6S / Xfly8S / C3L NGSpice Comparison - Chen / Kudva</h1>
    <div id="status" class="status">Ready</div>
  </header>
  <main>
    <aside>
      <form id="controls" class="panel controls">
        <div class="control">
          <div class="label-row">
            <label for="targetVout">Output Voltage Target</label>
            <span id="targetVoutValue" class="value">0.65 V</span>
          </div>
          <input id="targetVout" name="targetVout" type="range" min="0.30" max="1.10" step="0.01" value="0.65">
        </div>
        <div class="control">
          <label for="iout">Total Output Current (A)</label>
          <input id="iout" name="iout" type="number" min="0.1" max="40" step="0.1" value="4">
        </div>
        <div class="two">
          <div class="control">
            <label for="vin">Input Voltage (V)</label>
            <input id="vin" name="vin" type="number" min="1" max="12" step="0.1" value="3.6">
          </div>
          <div class="control">
            <label for="lout">Self Inductance (nH)</label>
            <input id="lout" name="lout" type="number" min="0.2" max="50" step="0.1" value="3">
          </div>
        </div>
        <div class="control">
          <label>Switching Frequency (MHz)</label>
          <div class="three">
            <div class="control">
              <label for="fswXfly6s">Xfly6S</label>
              <input id="fswXfly6s" name="fswXfly6s" type="number" min="1" max="500" step="1" value="100">
            </div>
            <div class="control">
              <label for="fswXfly8s">Xfly8S</label>
              <input id="fswXfly8s" name="fswXfly8s" type="number" min="1" max="500" step="1" value="50">
            </div>
            <div class="control">
              <label for="fswC3l">C3L</label>
              <input id="fswC3l" name="fswC3l" type="number" min="1" max="500" step="1" value="50">
            </div>
          </div>
        </div>
        <div class="control">
          <label for="cfly">Flying Capacitance (nF)</label>
          <input id="cfly" name="cfly" type="number" min="1" max="2000" step="1" value="100">
        </div>
        <div class="control">
          <div class="label-row">
            <label for="k">Coupling Coefficient</label>
            <span id="kValue" class="value">0.70</span>
          </div>
          <input id="k" name="k" type="range" min="0.00" max="0.95" step="0.01" value="0.70">
        </div>
        <div class="two">
          <div class="control">
            <label for="dcr1">L1 DCR (mohm)</label>
            <input id="dcr1" name="dcr1" type="number" min="1" max="100" step="0.5" value="20">
          </div>
          <div class="control">
            <label for="dcr2">L2 DCR (mohm)</label>
            <input id="dcr2" name="dcr2" type="number" min="1" max="100" step="0.5" value="20">
          </div>
        </div>
        <div class="two">
          <div class="control">
            <label for="ron">Switch Ron (mohm)</label>
            <input id="ron" name="ron" type="number" min="0.2" max="100" step="0.1" value="30">
          </div>
          <div class="control">
            <label for="coff">Switch Coss (pF)</label>
            <input id="coff" name="coff" type="number" min="0" max="500" step="1" value="20">
          </div>
        </div>
        <div class="two">
          <div class="control">
            <label for="gateDrive">Gate Drive Voltage (V)</label>
            <input id="gateDrive" name="gateDrive" type="number" min="1" max="10" step="0.1" value="1.8">
          </div>
          <div class="control">
            <label for="gateCap">Gate Capacitance (pF)</label>
            <input id="gateCap" name="gateCap" type="number" min="0" max="1000" step="1" value="20">
          </div>
        </div>
        <div class="two">
          <div class="control">
            <label for="stop">Stop Time (us)</label>
            <input id="stop" name="stop" type="number" min="0.5" max="20" step="0.5" value="4">
          </div>
          <div class="control">
            <label for="step">Max Step (ps)</label>
            <input id="step" name="step" type="number" min="5" max="200" step="5" value="200">
          </div>
        </div>
        <div class="control">
          <label>Topologies</label>
          <div class="checks">
            <label class="check"><input type="checkbox" name="topology" value="xfly6s" checked> Xfly6S</label>
            <label class="check"><input type="checkbox" name="topology" value="xfly8s" checked> Xfly8S</label>
            <label class="check"><input type="checkbox" name="topology" value="c3l" checked> C3L</label>
          </div>
        </div>
        <div class="actions">
          <button id="runButton" type="submit">Run Simulation</button>
        </div>
      </form>
    </aside>
    <section class="results">
      <div class="topology-strip" aria-label="Topology drawings">
        <figure class="topology-card">
          <b>Xfly6S</b>
          <div class="topology-image-frame">
            <img src="@@BASE_PATH@@/assets/xfly6s.png" alt="Xfly6S topology drawing">
          </div>
        </figure>
        <figure class="topology-card">
          <b>Xfly8S</b>
          <div class="topology-image-frame">
            <img src="@@BASE_PATH@@/assets/xfly8s.png" alt="Xfly8S topology drawing">
          </div>
        </figure>
        <figure class="topology-card">
          <b>C3L</b>
          <div class="topology-image-frame">
            <img src="@@BASE_PATH@@/assets/c3l.png" alt="C3L topology drawing">
          </div>
        </figure>
      </div>
      <div class="meta" id="summaryMetrics">
        <div class="metric"><b>Target Vout</b><span>-</span></div>
        <div class="metric"><b>Target Iout</b><span>-</span></div>
        <div class="metric"><b>Best Efficiency</b><span>-</span></div>
        <div class="metric"><b>Run Time</b><span>-</span></div>
      </div>
      <div class="plot-wrap" id="plotWrap">
        <div class="placeholder">Run a simulation to render the comparison plot.</div>
      </div>
      <table id="metricsTable" hidden>
        <thead>
          <tr>
            <th>Topology</th>
            <th>Inferred Duty</th>
            <th>Efficiency (%)</th>
            <th>Gate Loss (mW)</th>
            <th>Vout Avg (V)</th>
            <th>Iout Avg (A)</th>
            <th>IL1 Avg (A)</th>
            <th>IL2 Avg (A)</th>
            <th>Delta (A)</th>
            <th>Sum Ripple (A)</th>
            <th>Cfly Avg (V)</th>
            <th>Cfly Ripple (mV)</th>
          </tr>
        </thead>
        <tbody></tbody>
      </table>
      <div class="panel sweep-panel" id="sweepPanel">
        <div class="sweep-header">
          <h2>Efficiency Sweep</h2>
          <div id="sweepStatus" class="sweep-status">Runs after the comparison plot.</div>
        </div>
        <div class="sweep-progress-track" aria-hidden="true">
          <div id="sweepProgressFill" class="sweep-progress-fill"></div>
        </div>
        <div id="sweepCharts" class="sweep-grid">
          <div class="placeholder">Load sweep: 20%, 40%, 60%, 80%, 100%. Output sweep: 0.65 V, 0.75 V, 0.85 V.</div>
        </div>
      </div>
    </section>
  </main>
  <script>
    const form = document.getElementById('controls');
    const statusEl = document.getElementById('status');
    const runButton = document.getElementById('runButton');
    const plotWrap = document.getElementById('plotWrap');
    const metricsTable = document.getElementById('metricsTable');
    const metricsBody = metricsTable.querySelector('tbody');
    const summaryMetrics = document.getElementById('summaryMetrics');
    const sweepStatus = document.getElementById('sweepStatus');
    const sweepProgressFill = document.getElementById('sweepProgressFill');
    const sweepCharts = document.getElementById('sweepCharts');
    const targetVout = document.getElementById('targetVout');
    const k = document.getElementById('k');
    const targetVoutValue = document.getElementById('targetVoutValue');
    const kValue = document.getElementById('kValue');
    const sweepLoads = [20, 40, 60, 80, 100];
    const sweepOutputs = [0.65, 0.75, 0.85];
    const sweepTopologies = ['xfly6s', 'xfly8s', 'c3l'];
    const sweepConcurrency = 3;
    const topologyLabels = {xfly6s: 'Xfly6S', xfly8s: 'Xfly8S', c3l: 'C3L'};
    const outputColors = {'0.65': '#2563eb', '0.75': '#15803d', '0.85': '#b45309'};
    const appBasePath = @@BASE_PATH_JSON@@;

    function appUrl(path) {
      const clean = String(path || '').replace(/^\/+/, '');
      return appBasePath ? `${appBasePath}/${clean}` : `/${clean}`;
    }

    function updateLabels() {
      targetVoutValue.textContent = `${Number(targetVout.value).toFixed(2)} V`;
      kValue.textContent = Number(k.value).toFixed(2);
    }
    targetVout.addEventListener('input', updateLabels);
    k.addEventListener('input', updateLabels);

    function fmt(value, digits = 4) {
      if (value === null || value === undefined || Number.isNaN(value)) return '-';
      return Number(value).toFixed(digits);
    }

    function setSummary(items, settings, elapsed) {
      if (!items.length) return;
      const efficiencies = items.map(m => m.efficiency_pct).filter(Number.isFinite);
      const bestEfficiency = efficiencies.length ? Math.max(...efficiencies) : null;
      summaryMetrics.innerHTML = `
        <div class="metric"><b>Target Vout</b><span>${fmt(settings.target_vout, 3)} V</span></div>
        <div class="metric"><b>Target Iout</b><span>${fmt(settings.iout_target, 3)} A</span></div>
        <div class="metric"><b>Best Efficiency</b><span>${fmt(bestEfficiency, 2)} %</span></div>
        <div class="metric"><b>Run Time</b><span>${fmt(elapsed, 2)} s</span></div>
      `;
    }

    function renderMetrics(items) {
      metricsBody.innerHTML = '';
      for (const item of items) {
        const row = document.createElement('tr');
        row.innerHTML = `
          <td>${item.label}</td>
          <td>${fmt(item.inferred_duty, 4)}</td>
          <td>${fmt(item.efficiency_pct, 2)}</td>
          <td>${fmt(item.gate_loss_w * 1000, 2)}</td>
          <td>${fmt(item.vout_avg, 5)}</td>
          <td>${fmt(item.iout_load_avg, 4)}</td>
          <td>${fmt(item.il1_avg, 4)}</td>
          <td>${fmt(item.il2_avg, 4)}</td>
          <td>${fmt(item.phase_delta, 4)}</td>
          <td>${fmt(item.iout_pp, 3)}</td>
          <td>${item.cfly_avg.map(v => fmt(v, 3)).join(' / ')}</td>
          <td>${item.cfly_pp.map(v => fmt(v * 1000, 1)).join(' / ')}</td>
        `;
        metricsBody.appendChild(row);
      }
      metricsTable.hidden = false;
    }

    function resetSweep() {
      sweepStatus.textContent = 'Waiting for comparison run...';
      sweepProgressFill.style.width = '0%';
      sweepCharts.innerHTML = '<div class="placeholder">Efficiency sweep will start after the comparison plot is rendered.</div>';
    }

    function escapeHtml(value) {
      return String(value).replace(/[&<>"']/g, (char) => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
      }[char]));
    }

    function chartForTopology(topology, items) {
      const width = 420;
      const height = 270;
      const left = 48;
      const right = 18;
      const top = 18;
      const bottom = 42;
      const values = items.map(item => item.efficiency_pct).filter(Number.isFinite);
      let yMin = values.length ? Math.floor(Math.min(...values) - 1) : 0;
      let yMax = values.length ? Math.ceil(Math.max(...values) + 1) : 100;
      if (yMax - yMin < 4) {
        yMin -= 2;
        yMax += 2;
      }
      yMin = Math.max(0, yMin);
      if (yMax <= yMin) yMax = yMin + 1;
      const x = (load) => left + ((load - 20) / 80) * (width - left - right);
      const y = (eff) => height - bottom - ((eff - yMin) / (yMax - yMin)) * (height - top - bottom);
      const ticks = [yMin, yMin + (yMax - yMin) * 0.25, yMin + (yMax - yMin) * 0.5, yMin + (yMax - yMin) * 0.75, yMax];
      const grid = ticks.map(tick => {
        const yy = y(tick);
        return `<line x1="${left}" y1="${yy}" x2="${width - right}" y2="${yy}" stroke="#e5ebef"/>` +
          `<text x="${left - 8}" y="${yy + 4}" text-anchor="end" font-size="11" fill="#65727d">${tick.toFixed(0)}</text>`;
      }).join('');
      const xTicks = sweepLoads.map(load => (
        `<line x1="${x(load)}" y1="${height - bottom}" x2="${x(load)}" y2="${height - bottom + 4}" stroke="#65727d"/>` +
        `<text x="${x(load)}" y="${height - bottom + 19}" text-anchor="middle" font-size="11" fill="#65727d">${load}</text>`
      )).join('');
      const lines = sweepOutputs.map(vout => {
        const key = vout.toFixed(2);
        const points = sweepLoads.map(load => {
          const match = items.find(item => item.load_pct === load && Number(item.target_vout).toFixed(2) === key);
          if (!match || !Number.isFinite(match.efficiency_pct)) return null;
          return `${x(load).toFixed(1)},${y(match.efficiency_pct).toFixed(1)}`;
        }).filter(Boolean);
        const circles = points.map(point => {
          const [cx, cy] = point.split(',');
          return `<circle cx="${cx}" cy="${cy}" r="3.2" fill="${outputColors[key]}"/>`;
        }).join('');
        return points.length
          ? `<polyline points="${points.join(' ')}" fill="none" stroke="${outputColors[key]}" stroke-width="2.4"/>${circles}`
          : '';
      }).join('');
      const legend = sweepOutputs.map(vout => {
        const key = vout.toFixed(2);
        return `<span><i style="background:${outputColors[key]}"></i>${key} V</span>`;
      }).join('');
      return `
        <div class="sweep-chart">
          <h3>${escapeHtml(topologyLabels[topology])}</h3>
          <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${escapeHtml(topologyLabels[topology])} efficiency sweep">
            <rect x="0" y="0" width="${width}" height="${height}" fill="#ffffff"/>
            ${grid}
            <line x1="${left}" y1="${top}" x2="${left}" y2="${height - bottom}" stroke="#31414c"/>
            <line x1="${left}" y1="${height - bottom}" x2="${width - right}" y2="${height - bottom}" stroke="#31414c"/>
            ${xTicks}
            <text x="${width / 2}" y="${height - 8}" text-anchor="middle" font-size="12" fill="#65727d">Load (%)</text>
            <text x="14" y="${height / 2}" transform="rotate(-90 14 ${height / 2})" text-anchor="middle" font-size="12" fill="#65727d">Efficiency (%)</text>
            ${lines}
          </svg>
          <div class="legend">${legend}</div>
        </div>`;
    }

    function renderSweepCharts(items) {
      sweepCharts.innerHTML = sweepTopologies.map(topology => chartForTopology(
        topology,
        items.filter(item => item.key === topology),
      )).join('');
    }

    async function runEfficiencySweep(basePayload) {
      const started = Date.now();
      const baseCurrent = basePayload.output_current_a;
      const jobs = sweepTopologies.flatMap(topology => sweepOutputs.flatMap(target => (
        sweepLoads.map(load => ({topology, target, load}))
      )));
      const total = jobs.length;
      const workerCount = Math.min(sweepConcurrency, total);
      const results = [];
      let complete = 0;
      let active = 0;
      let nextJob = 0;
      sweepCharts.innerHTML = '';
      sweepProgressFill.style.width = '0%';
      sweepStatus.textContent = `Sweep running: 0 / ${total} (${workerCount} parallel)`;

      function setSweepStatus(job = null) {
        const elapsed = ((Date.now() - started) / 1000).toFixed(1);
        const tail = job
          ? ` - ${topologyLabels[job.topology]}, ${job.target.toFixed(2)} V, ${job.load}% load`
          : '';
        sweepStatus.textContent = `Sweep running: ${complete} / ${total}, ${active} active, ${elapsed} s${tail}`;
      }

      async function runJob(job) {
        const response = await fetch(appUrl('/api/sweep-case'), {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            ...basePayload,
            topology: job.topology,
            target_vout: job.target,
            output_current_a: baseCurrent * job.load / 100,
            load_pct: job.load,
          }),
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Sweep case failed');
        return data.metric;
      }

      async function runWorker() {
        while (nextJob < jobs.length) {
          const job = jobs[nextJob];
          nextJob += 1;
          active += 1;
          setSweepStatus(job);
          try {
            results.push(await runJob(job));
            complete += 1;
            sweepProgressFill.style.width = `${Math.round((complete / total) * 100)}%`;
          } finally {
            active -= 1;
            setSweepStatus();
          }
        }
      }

      await Promise.all(Array.from({length: workerCount}, () => runWorker()));
      const elapsed = ((Date.now() - started) / 1000).toFixed(1);
      sweepStatus.textContent = `Sweep complete: ${complete} / ${total}, ${elapsed} s`;
      renderSweepCharts(results);
    }

    function showProgress(topologies) {
      const started = Date.now();
      metricsTable.hidden = true;
      const topologyText = topologies.map(key => topologyLabels[key] || key).join(' / ');
      plotWrap.innerHTML = `
        <div class="progress-card" role="status" aria-live="polite">
          <div class="progress-title">
            <strong>Running NGSpice</strong>
            <span id="elapsedTime">0.0 s</span>
          </div>
          <div class="progress-track" aria-hidden="true"></div>
          <div class="progress-meta">Simulating ${topologyText}</div>
        </div>
      `;
      const elapsedEl = document.getElementById('elapsedTime');
      const timer = window.setInterval(() => {
        const elapsed = (Date.now() - started) / 1000;
        elapsedEl.textContent = `${elapsed.toFixed(1)} s`;
        statusEl.textContent = `Running ngspice... ${elapsed.toFixed(1)} s`;
      }, 100);
      return () => window.clearInterval(timer);
    }

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const topologies = [...form.querySelectorAll('input[name="topology"]:checked')].map(x => x.value);
      if (!topologies.length) {
        statusEl.innerHTML = '<span class="error">Select at least one topology.</span>';
        return;
      }
      const payload = {
        target_vout: Number(targetVout.value),
        output_current_a: Number(document.getElementById('iout').value),
        input_voltage_v: Number(document.getElementById('vin').value),
        lout_nh: Number(document.getElementById('lout').value),
        cfly_nf: Number(document.getElementById('cfly').value),
        frequency_mhz_by_topology: {
          xfly6s: Number(document.getElementById('fswXfly6s').value),
          xfly8s: Number(document.getElementById('fswXfly8s').value),
          c3l: Number(document.getElementById('fswC3l').value),
        },
        coupling: Number(k.value),
        dcr1_mohm: Number(document.getElementById('dcr1').value),
        dcr2_mohm: Number(document.getElementById('dcr2').value),
        switch_ron_mohm: Number(document.getElementById('ron').value),
        switch_coff_pf: Number(document.getElementById('coff').value),
        gate_drive_v: Number(document.getElementById('gateDrive').value),
        gate_cap_pf: Number(document.getElementById('gateCap').value),
        stop_us: Number(document.getElementById('stop').value),
        max_step_ps: Number(document.getElementById('step').value),
        topologies,
      };

      runButton.disabled = true;
      statusEl.textContent = 'Running ngspice...';
      resetSweep();
      let stopProgress = showProgress(topologies);
      try {
        const response = await fetch(appUrl('/api/run'), {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(payload),
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Simulation failed');
        stopProgress();
        stopProgress = null;
        statusEl.textContent = `Run ${data.run_id}`;
        plotWrap.innerHTML = `<img src="${appUrl(data.plot_url)}?t=${Date.now()}" alt="Comparison plot">`;
        renderMetrics(data.metrics);
        setSummary(data.metrics, data.settings, data.elapsed_s);
        await runEfficiencySweep(payload);
        statusEl.textContent = `Run ${data.run_id} + sweep complete`;
      } catch (error) {
        statusEl.innerHTML = `<span class="error">${error.message}</span>`;
        if (stopProgress) {
          plotWrap.innerHTML = `<div class="placeholder error">${error.message}</div>`;
        } else {
          sweepStatus.innerHTML = `<span class="error">${error.message}</span>`;
        }
      } finally {
        if (stopProgress) stopProgress();
        runButton.disabled = false;
      }
    });
    updateLabels();
  </script>
</body>
</html>
"""


def clamp_float(value: Any, lo: float, hi: float, default: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = default
    return min(max(number, lo), hi)


def format_spice_mohm(value_mohm: float) -> str:
    return f"{value_mohm:g}m"


def format_spice_pf(value_pf: float) -> str:
    return f"{value_pf:g}p"


def format_spice_nf(value_nf: float) -> str:
    return f"{value_nf:g}n"


def format_spice_nh(value_nh: float) -> str:
    return f"{value_nh:g}n"


def format_spice_mhz(value_mhz: float) -> str:
    return f"{value_mhz:g}Meg"


def replace_switch_model_resistance(text: str, switch_ron_mohm: float) -> str:
    half_ron = format_spice_mohm(switch_ron_mohm / 2.0)
    next_text, count = re.subn(r"RD=\S+\s+RS=\S+", f"RD={half_ron} RS={half_ron}", text, count=1)
    if count != 1:
        raise ValueError("Could not replace NMOS switch RD/RS values")
    return next_text


def infer_topology_duty(topology: str, settings: dict[str, Any]) -> tuple[float, float]:
    meta = TOPOLOGIES[topology]
    target = settings["target_vout"]
    rload = settings["rload"]
    vhigh = settings["input_voltage_v"] / 2.0
    average_dcr = 0.5 * (settings["dcr1_mohm"] + settings["dcr2_mohm"]) * 1e-3
    conduction_factor = 1.0 + average_dcr / (2.0 * rload)
    raw_duty = target * conduction_factor / (vhigh * meta["duty_gain"])
    duty = min(max(raw_duty, MIN_DUTY), MAX_DUTY)
    return duty, raw_duty


def checked_replace(text: str, old: str, new: str) -> str:
    if old not in text:
        raise ValueError(f"Expected text not found: {old}")
    return text.replace(old, new)


def replace_param(text: str, name: str, value: str) -> str:
    pattern = re.compile(rf"^\.param\s+{re.escape(name)}=.*$", re.MULTILINE)
    next_text, count = pattern.subn(f".param {name}={value}", text, count=1)
    if count != 1:
        raise ValueError(f"Could not replace .param {name}")
    return next_text


def replace_switching_frequency(text: str, value_mhz: float) -> str:
    if ".param FSW_XFLY=" in text:
        return replace_param(text, "FSW_XFLY", format_spice_mhz(value_mhz * 2.0))
    return replace_param(text, "FSW", format_spice_mhz(value_mhz))


def frequency_settings_from_payload(payload: dict[str, Any]) -> dict[str, float]:
    has_shared_default = payload.get("switching_frequency_mhz") is not None
    shared_default = clamp_float(
        payload.get("switching_frequency_mhz"), 1.0, 500.0, DEFAULT_SWITCHING_FREQUENCY_MHZ
    )
    payload_map = payload.get("frequency_mhz_by_topology")
    if not isinstance(payload_map, dict):
        payload_map = {}
    return {
        topology: clamp_float(
            payload_map.get(topology),
            1.0,
            500.0,
            shared_default if has_shared_default else DEFAULT_FREQUENCY_BY_TOPOLOGY_MHZ[topology],
        )
        for topology in TOPOLOGIES
    }


def prepare_deck(topology: str, settings: dict[str, float], run_dir: Path, case_id: str | None = None) -> Path:
    meta = TOPOLOGIES[topology]
    case_id = case_id or topology
    text = meta["template"].read_text()

    dcr1 = format_spice_mohm(settings["dcr1_mohm"])
    dcr2 = format_spice_mohm(settings["dcr2_mohm"])
    duty = f"{settings['duty_by_topology'][topology]:.6g}"
    coupling = f"{settings['coupling']:.6g}"
    stop = f"{settings['stop_us']:.6g}u"
    step = f"{settings['max_step_ps']:.6g}p"

    text = replace_param(text, "VIN", f"{settings['input_voltage_v']:.6g}")
    text = replace_param(text, "VDRV", f"{settings['gate_drive_v']:.6g}")
    text = replace_switching_frequency(text, settings["frequency_by_topology_mhz"][topology])
    text = replace_param(text, "VOUT_TARGET", f"{settings['target_vout']:.6g}")
    text = replace_param(text, "IOUT_NOM", f"{settings['iout_target']:.6g}")
    text = replace_param(text, "DUTY", duty)
    text = replace_param(text, "LOUT", format_spice_nh(settings["lout_nh"]))
    text = replace_param(text, "KCOUP", coupling)
    text = replace_param(text, "CFLY", format_spice_nf(settings["cfly_nf"]))
    text = replace_param(text, "COFF", format_spice_pf(settings["switch_coff_pf"]))
    text = replace_switch_model_resistance(text, settings["switch_ron_mohm"])
    if ".param LDCR1=" not in text:
        text = checked_replace(text, ".param LDCR=20m", f".param LDCR=20m\n.param LDCR1={dcr1}\n.param LDCR2={dcr2}")
    else:
        text = replace_param(text, "LDCR1", dcr1)
        text = replace_param(text, "LDCR2", dcr2)
    text = text.replace("Rl1 l_sw l1_in {LDCR}", "Rl1 l_sw l1_in {LDCR1}")
    text = text.replace("Rl2 r_sw l2_in {LDCR}", "Rl2 r_sw l2_in {LDCR2}")

    text = re.sub(r"^\.tran\s+.+$", f".tran {step} {stop} 0 {step} uic", text, count=1, flags=re.MULTILINE)
    raw_rel = f"output/xfly_gui/{run_dir.name}/{case_id}.raw"
    csv_rel = f"output/xfly_gui/{run_dir.name}/{case_id}_timeseries.csv"
    text = text.replace(meta["raw_old"], raw_rel)
    text = text.replace(meta["csv_old"], csv_rel)
    text = text.replace("FROM=1.8u TO=2u", f"FROM={settings['measure_from_us']:.6g}u TO={settings['stop_us']:.6g}u")
    text = checked_replace(text, ".save v(vout)", ".save i(Vvin) v(cin_int) v(co_int) v(vout)")

    deck_path = run_dir / f"{case_id}.cir"
    deck_path.write_text(text)
    return deck_path


def run_ngspice(deck_path: Path, timeout_s: float = 120.0) -> str:
    proc = subprocess.run(
        ["ngspice", "-b", str(deck_path.relative_to(REPO_ROOT))],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=timeout_s,
        check=False,
    )
    log_path = deck_path.with_suffix(".log")
    log_path.write_text(proc.stdout)
    if proc.returncode != 0:
        tail = "\n".join(proc.stdout.splitlines()[-40:])
        raise RuntimeError(f"ngspice failed for {deck_path.name}\n{tail}")
    return proc.stdout


def read_selected_ascii_raw(path: Path, selected: list[str]) -> dict[str, np.ndarray]:
    with path.open() as handle:
        nvars = None
        npoints = None
        names: list[str] = []
        for line in handle:
            if line.startswith("No. Variables:"):
                nvars = int(line.split(":", 1)[1])
            elif line.startswith("No. Points:"):
                npoints = int(line.split(":", 1)[1])
            elif line.startswith("Variables:"):
                if nvars is None:
                    raise ValueError(f"{path}: missing No. Variables before Variables")
                for _ in range(nvars):
                    names.append(next(handle).split()[1])
            elif line.startswith("Values:"):
                break

        if nvars is None or npoints is None:
            raise ValueError(f"{path}: missing raw-file dimensions")
        missing = [name for name in selected if name not in names]
        if missing:
            raise ValueError(f"{path}: missing variables {missing}")

        selected_idx = {names.index(name): name for name in selected}
        data = {name: np.empty(npoints, dtype=np.float64) for name in selected}
        point = 0
        while point < npoints:
            line = handle.readline()
            if not line:
                break
            if not line.strip():
                continue
            parts = line.split()
            if 0 in selected_idx:
                data[selected_idx[0]][point] = float(parts[1])
            for var_idx in range(1, nvars):
                value = float(handle.readline().strip())
                if var_idx in selected_idx:
                    data[selected_idx[var_idx]][point] = value
            point += 1

    if point != npoints:
        raise ValueError(f"{path}: expected {npoints} points, parsed {point}")
    return data


def time_average(t: np.ndarray, y: np.ndarray, mask: np.ndarray) -> float:
    tm = t[mask]
    if tm.size < 2:
        return float(np.mean(y[mask])) if np.any(mask) else float("nan")
    return float(np.trapezoid(y[mask], tm) / (tm[-1] - tm[0]))


def peak_to_peak(y: np.ndarray) -> float:
    return float(np.max(y) - np.min(y))


def finite_or_none(value: float) -> float | None:
    return float(value) if np.isfinite(value) else None


def gate_drive_loss(topology: str, settings: dict[str, float]) -> float:
    switch_count = float(TOPOLOGIES[topology]["switch_count"])
    fsw_hz = settings["frequency_by_topology_mhz"][topology] * 1e6
    gate_cap_f = settings["gate_cap_pf"] * 1e-12
    return switch_count * gate_cap_f * settings["gate_drive_v"] ** 2 * fsw_hz


def storage_delta_power(
    t: np.ndarray,
    mask: np.ndarray,
    cin: np.ndarray,
    co: np.ndarray,
    caps: list[tuple[str, np.ndarray]],
    il1: np.ndarray,
    il2: np.ndarray,
    settings: dict[str, float],
) -> float:
    indices = np.flatnonzero(mask)
    if indices.size < 2:
        return 0.0
    start = int(indices[0])
    stop = int(indices[-1])
    dt = t[stop] - t[start]
    if dt <= 0.0:
        return 0.0

    def stored_energy(idx: int) -> float:
        cap_energy = 0.5 * CIN * cin[idx] ** 2 + 0.5 * COUT * co[idx] ** 2
        cap_energy += sum(0.5 * settings["cfly_f"] * cap[idx] ** 2 for _, cap in caps)
        inductor_energy = 0.5 * settings["lout_h"] * (il1[idx] ** 2 + il2[idx] ** 2)
        return float(cap_energy + inductor_energy)

    return (stored_energy(stop) - stored_energy(start)) / dt


def analyze_case(topology: str, run_dir: Path, settings: dict[str, float], case_id: str | None = None) -> dict[str, Any]:
    meta = TOPOLOGIES[topology]
    case_id = case_id or topology
    raw_path = run_dir / f"{case_id}.raw"
    d = read_selected_ascii_raw(raw_path, meta["required"])
    t = d["time"]
    cin = d["v(cin_int)"]
    co = d["v(co_int)"]
    il1 = d["i(l1)"]
    il2 = d["i(vl2sense)"]
    ivin = d["i(vvin)"]
    iout = il1 + il2
    vout = d["v(vout)"]
    pin = -settings["input_voltage_v"] * ivin
    pout = np.square(vout) / settings["rload"]
    caps = [(label, d[pos] - d[neg]) for label, pos, neg in meta["caps"]]
    mask = (t >= settings["measure_from_us"] * 1e-6) & (t <= settings["stop_us"] * 1e-6)
    if np.count_nonzero(mask) < 3:
        mask = t >= max(t[-1] - 0.2e-6, t[0])

    cap_avg = [time_average(t, cap, mask) for _, cap in caps]
    cap_pp = [peak_to_peak(cap[mask]) for _, cap in caps]
    il1_avg = time_average(t, il1, mask)
    il2_avg = time_average(t, il2, mask)
    iout_avg = time_average(t, iout, mask)
    pin_avg = time_average(t, pin, mask)
    pout_avg = time_average(t, pout, mask)
    p_storage = storage_delta_power(t, mask, cin, co, caps, il1, il2, settings)
    pin_power_stage_avg = pin_avg - p_storage
    p_gate = gate_drive_loss(topology, settings)
    pin_total_avg = pin_power_stage_avg + p_gate
    efficiency_pct = 100.0 * pout_avg / pin_total_avg if pin_total_avg > 0.0 else float("nan")

    return {
        "key": topology,
        "label": meta["label"],
        "time": t,
        "vout": vout,
        "il1": il1,
        "il2": il2,
        "iout": iout,
        "caps": caps,
        "metrics": {
            "key": topology,
            "label": meta["label"],
            "inferred_duty": settings["duty_by_topology"][topology],
            "unclamped_duty": settings["unclamped_duty_by_topology"][topology],
            "vout_avg": time_average(t, vout, mask),
            "vout_pp": peak_to_peak(vout[mask]),
            "iout_load_avg": time_average(t, vout, mask) / settings["rload"],
            "iout_inductor_sum_avg": iout_avg,
            "pin_avg": finite_or_none(pin_total_avg),
            "pin_power_stage_avg": finite_or_none(pin_power_stage_avg),
            "pin_source_avg": finite_or_none(pin_avg),
            "storage_delta_power": finite_or_none(p_storage),
            "gate_loss_w": finite_or_none(p_gate),
            "pout_avg": finite_or_none(pout_avg),
            "efficiency_pct": finite_or_none(efficiency_pct),
            "iout_pp": peak_to_peak(iout[mask]),
            "il1_avg": il1_avg,
            "il2_avg": il2_avg,
            "phase_delta": abs(il1_avg - il2_avg),
            "cfly_avg": cap_avg,
            "cfly_pp": cap_pp,
            "points": int(len(t)),
        },
    }


def downsample_slice(values: np.ndarray, target: int = 9000) -> slice:
    return slice(None, None, max(1, len(values) // target))


def make_plot(cases: list[dict[str, Any]], run_dir: Path, settings: dict[str, float]) -> Path:
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.grid": True,
            "grid.alpha": 0.28,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
        }
    )

    cols = len(cases)
    fig, axes = plt.subplots(3, cols, figsize=(5.2 * cols, 9.2), squeeze=False)
    duty_text = ", ".join(f"{case['label']} D={settings['duty_by_topology'][case['key']]:.3f}" for case in cases)
    freq_text = ", ".join(
        f"{case['label']} F={settings['frequency_by_topology_mhz'][case['key']]:.1f} MHz" for case in cases
    )
    fig.suptitle(
        (
            f"Vin={settings['input_voltage_v']:.2f} V, Vout target={settings['target_vout']:.3f} V, "
            f"Iout target={settings['iout_target']:.3f} A, K={settings['coupling']:.2f}, "
            f"{freq_text}; "
            f"L={settings['lout_nh']:.2f} nH, Cfly={settings['cfly_nf']:.1f} nF, "
            f"L1/L2 DCR={settings['dcr1_mohm']:.1f}/{settings['dcr2_mohm']:.1f} mohm, "
            f"Ron={settings['switch_ron_mohm']:.1f} mohm, Coss={settings['switch_coff_pf']:.1f} pF, "
            f"Vdrv={settings['gate_drive_v']:.2f} V, Cgate={settings['gate_cap_pf']:.1f} pF; {duty_text}"
        ),
        fontsize=10,
        fontweight="bold",
    )
    final_window = min(120e-9, settings["stop_us"] * 1e-6 / 5)
    vhigh = settings["input_voltage_v"] / 2.0

    for col, case in enumerate(cases):
        t = case["time"]
        full = downsample_slice(t)
        final = t >= max(t[-1] - final_window, t[0])
        x_full = t[full] * 1e6
        x_final = (t[final] - t[final][0]) * 1e9
        cap_colors = ("#15803d", "#b45309", "#7c3aed")

        ax = axes[0, col]
        ax.plot(x_full, case["vout"][full], label="Vout", color="#2563eb", linewidth=1.1)
        ax.axvspan(settings["measure_from_us"], settings["stop_us"], color="#d97706", alpha=0.12)
        ax.set_title(f"{case['label']} Vout + Cfly Transient")
        ax.set_xlabel("Time (us)")
        ax.set_ylabel("Voltage (V)" if col == 0 else "")
        for idx, (label, cap) in enumerate(case["caps"]):
            ax.plot(
                x_full,
                cap[full],
                label=label,
                color=cap_colors[idx % len(cap_colors)],
                linewidth=0.95,
                alpha=0.84,
            )
        ax.legend(loc="best", fontsize=7, frameon=False)

        ax = axes[1, col]
        ax.plot(x_final, case["il1"][final], label="i(L1)", color="#15803d", linewidth=1.1)
        ax.plot(x_final, case["il2"][final], label="i(L2)", color="#b45309", linewidth=1.1)
        ax.plot(x_final, case["iout"][final], label="sum", color="#334155", linewidth=0.9, alpha=0.78)
        ax.set_title(f"{case['label']} Phase Currents")
        ax.set_xlabel("Final window (ns)")
        ax.set_ylabel("Current (A)" if col == 0 else "")
        ax.legend(loc="best", fontsize=8, frameon=False)

        ax = axes[2, col]
        for idx, (label, cap) in enumerate(case["caps"]):
            ax.plot(x_final, cap[final], label=label, color=cap_colors[idx % len(cap_colors)], linewidth=1.15)
        ax.axhline(vhigh, color="#111827", alpha=0.38, linewidth=0.8)
        ax.set_title(f"{case['label']} Cfly Zoom")
        ax.set_xlabel("Final window (ns)")
        ax.set_ylabel("Cfly (V)" if col == 0 else "")
        ax.legend(loc="best", fontsize=8, frameon=False)

    fig.tight_layout(rect=(0, 0, 1, 0.965))
    out = run_dir / "comparison.png"
    fig.savefig(out, dpi=180)
    plt.close(fig)
    return out


def settings_for_operating_point(base_settings: dict[str, Any], topologies: list[str]) -> dict[str, Any]:
    settings = dict(base_settings)
    settings["rload"] = settings["target_vout"] / settings["iout_target"]

    duty_by_topology: dict[str, float] = {}
    unclamped_duty_by_topology: dict[str, float] = {}
    for topology in topologies:
        duty, raw_duty = infer_topology_duty(topology, settings)
        duty_by_topology[topology] = duty
        unclamped_duty_by_topology[topology] = raw_duty
    settings["duty_by_topology"] = duty_by_topology
    settings["unclamped_duty_by_topology"] = unclamped_duty_by_topology
    return settings


def settings_from_payload(payload: dict[str, Any], topologies: list[str]) -> dict[str, Any]:
    stop_us = clamp_float(payload.get("stop_us"), 0.5, 20.0, 4.0)
    measure_width_us = min(0.2, stop_us * 0.25)
    base_settings = {
        "input_voltage_v": clamp_float(payload.get("input_voltage_v"), 1.0, 12.0, DEFAULT_VIN),
        "target_vout": clamp_float(payload.get("target_vout"), 0.30, 1.10, 0.65),
        "iout_target": clamp_float(payload.get("output_current_a"), 0.1, 40.0, DEFAULT_IOUT_TARGET),
        "lout_nh": clamp_float(payload.get("lout_nh"), 0.2, 50.0, DEFAULT_LOUT_NH),
        "cfly_nf": clamp_float(payload.get("cfly_nf"), 1.0, 2000.0, DEFAULT_CFLY_NF),
        "frequency_by_topology_mhz": frequency_settings_from_payload(payload),
        "coupling": clamp_float(payload.get("coupling"), 0.0, 0.95, 0.70),
        "dcr1_mohm": clamp_float(payload.get("dcr1_mohm"), 1.0, 100.0, 20.0),
        "dcr2_mohm": clamp_float(payload.get("dcr2_mohm"), 1.0, 100.0, 20.0),
        "switch_ron_mohm": clamp_float(payload.get("switch_ron_mohm"), 0.2, 100.0, 30.0),
        "switch_coff_pf": clamp_float(payload.get("switch_coff_pf"), 0.0, 500.0, 20.0),
        "gate_drive_v": clamp_float(payload.get("gate_drive_v"), 1.0, 10.0, DEFAULT_GATE_DRIVE_V),
        "gate_cap_pf": clamp_float(payload.get("gate_cap_pf"), 0.0, 1000.0, DEFAULT_GATE_CAP_PF),
        "stop_us": stop_us,
        "max_step_ps": clamp_float(payload.get("max_step_ps"), 5.0, 200.0, DEFAULT_MAX_STEP_PS),
        "measure_from_us": max(0.0, stop_us - measure_width_us),
    }
    base_settings["lout_h"] = base_settings["lout_nh"] * 1e-9
    base_settings["cfly_f"] = base_settings["cfly_nf"] * 1e-9
    return settings_for_operating_point(base_settings, topologies)


def run_simulation(payload: dict[str, Any]) -> dict[str, Any]:
    topologies = payload.get("topologies") or ["xfly6s", "xfly8s", "c3l"]
    topologies = [top for top in topologies if top in TOPOLOGIES]
    if not topologies:
        raise ValueError("Select at least one topology.")

    settings = settings_from_payload(payload, topologies)

    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    run_id = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:8]
    run_dir = RUN_ROOT / run_id
    run_dir.mkdir(parents=True)
    (run_dir / "settings.json").write_text(json.dumps({"topologies": topologies, **settings}, indent=2))

    started = time.perf_counter()
    cases: list[dict[str, Any]] = []
    for topology in topologies:
        deck = prepare_deck(topology, settings, run_dir)
        run_ngspice(deck)
        cases.append(analyze_case(topology, run_dir, settings))

    plot_path = make_plot(cases, run_dir, settings)
    elapsed = time.perf_counter() - started

    summary = {
        "run_id": run_id,
        "elapsed_s": elapsed,
        "settings": settings,
        "metrics": [case["metrics"] for case in cases],
        "plot_url": f"/runs/{run_id}/{plot_path.name}",
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def run_sweep_case(payload: dict[str, Any]) -> dict[str, Any]:
    topology = payload.get("topology")
    if topology not in TOPOLOGIES:
        raise ValueError("Select one valid topology for the sweep case.")

    settings = settings_from_payload(payload, [topology])

    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    run_id = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:8]
    run_dir = RUN_ROOT / run_id
    run_dir.mkdir(parents=True)
    (run_dir / "settings.json").write_text(json.dumps({"topologies": [topology], **settings}, indent=2))

    started = time.perf_counter()
    deck = prepare_deck(topology, settings, run_dir)
    run_ngspice(deck)
    case = analyze_case(topology, run_dir, settings)
    elapsed = time.perf_counter() - started
    metric = case["metrics"]
    metric["target_vout"] = settings["target_vout"]
    metric["load_pct"] = int(clamp_float(payload.get("load_pct"), 0.0, 100.0, 100.0))
    metric["target_iout"] = settings["iout_target"]

    summary = {
        "run_id": run_id,
        "elapsed_s": elapsed,
        "settings": settings,
        "metric": metric,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    return summary


class Handler(BaseHTTPRequestHandler):
    server_version = "XflyCompareGUI/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"{self.address_string()} - {fmt % args}")

    @property
    def base_path(self) -> str:
        return getattr(self.server, "base_path", "")

    def strip_base_path(self, raw_path: str) -> str | None:
        if raw_path == "/healthz":
            return raw_path
        base_path = self.base_path
        if not base_path:
            return raw_path
        if raw_path == base_path:
            return "/"
        if raw_path.startswith(f"{base_path}/"):
            return raw_path[len(base_path) :] or "/"
        return None

    def redirect_to_base_slash(self) -> bool:
        base_path = self.base_path
        if not base_path:
            return False
        raw_path = unquote(self.path.split("?", 1)[0])
        if raw_path != base_path:
            return False
        self.send_response(HTTPStatus.MOVED_PERMANENTLY)
        self.send_header("Location", f"{base_path}/")
        self.send_header("Content-Length", "0")
        self.end_headers()
        return True

    def send_bytes(self, body: bytes, content_type: str, status: HTTPStatus = HTTPStatus.OK) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        self.send_bytes(json.dumps(payload).encode("utf-8"), "application/json", status)

    def do_GET(self) -> None:
        if self.redirect_to_base_slash():
            return
        raw_path = unquote(self.path.split("?", 1)[0])
        path = self.strip_base_path(raw_path)
        if path is None:
            self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return
        if path in ("/", "/index.html"):
            self.send_bytes(render_html(self.base_path).encode("utf-8"), "text/html; charset=utf-8")
            return
        if path == "/healthz":
            self.send_json({"ok": True})
            return
        if path.startswith("/assets/"):
            rel = path.removeprefix("/assets/")
            target = (ASSET_DIR / rel).resolve()
            try:
                target.relative_to(ASSET_DIR.resolve())
            except ValueError:
                self.send_json({"error": "Invalid path"}, HTTPStatus.BAD_REQUEST)
                return
            if not target.exists() or not target.is_file():
                self.send_json({"error": "File not found"}, HTTPStatus.NOT_FOUND)
                return
            ctype = "image/png" if target.suffix.lower() == ".png" else "application/octet-stream"
            self.send_bytes(target.read_bytes(), ctype)
            return
        if path.startswith("/runs/"):
            rel = path.removeprefix("/runs/")
            target = (RUN_ROOT / rel).resolve()
            try:
                target.relative_to(RUN_ROOT.resolve())
            except ValueError:
                self.send_json({"error": "Invalid path"}, HTTPStatus.BAD_REQUEST)
                return
            if not target.exists() or not target.is_file():
                self.send_json({"error": "File not found"}, HTTPStatus.NOT_FOUND)
                return
            ctype = "image/png" if target.suffix == ".png" else "application/octet-stream"
            self.send_bytes(target.read_bytes(), ctype)
            return
        self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        raw_path = unquote(self.path.split("?", 1)[0])
        path = self.strip_base_path(raw_path)
        if path not in ("/api/run", "/api/sweep-case"):
            self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            result = run_sweep_case(payload) if path == "/api/sweep-case" else run_simulation(payload)
            self.send_json(result)
        except subprocess.TimeoutExpired as exc:
            self.send_json({"error": f"ngspice timed out after {exc.timeout} s"}, HTTPStatus.INTERNAL_SERVER_ERROR)
        except Exception as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)


class LaunchHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], handler: type[BaseHTTPRequestHandler], base_path: str = ""):
        self.base_path = base_path
        super().__init__(server_address, handler)


def env_int(name: str, default: int) -> int:
    value = os.environ.get(name)
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        raise SystemExit(f"{name} must be an integer, got {value!r}") from None


def default_port_from_env() -> int:
    if os.environ.get("PORT"):
        return env_int("PORT", DEFAULT_PORT)
    return env_int("XFLY_GUI_PORT", DEFAULT_PORT)


def require_ngspice(skip_check: bool) -> None:
    if skip_check:
        return
    if shutil.which("ngspice"):
        return
    raise SystemExit(
        "ngspice was not found on PATH. Install ngspice first, or launch with "
        "--skip-ngspice-check to open the UI without running simulations."
    )


def make_http_server(host: str, port: int, auto_port: bool, base_path: str = "") -> LaunchHTTPServer:
    candidate = port
    while True:
        try:
            return LaunchHTTPServer((host, candidate), Handler, base_path=base_path)
        except OSError as exc:
            if not auto_port or candidate == 0:
                raise SystemExit(f"Could not bind http://{host}:{candidate}: {exc}") from exc
            candidate += 1
            if candidate > 65535:
                raise SystemExit(f"No available port found at or above {port}") from exc


def display_host(host: str) -> str:
    if host in ("0.0.0.0", "::", ""):
        return "127.0.0.1"
    return host


def format_url(host: str, port: int) -> str:
    shown_host = display_host(host)
    if ":" in shown_host and not shown_host.startswith("["):
        shown_host = f"[{shown_host}]"
    return f"http://{shown_host}:{port}"


def normalize_base_path(value: str | None) -> str:
    if not value or value == "/":
        return ""
    value = value.strip()
    if not value:
        return ""
    if not value.startswith("/"):
        value = f"/{value}"
    return value.rstrip("/")


def render_html(base_path: str) -> str:
    return (
        HTML.replace("@@BASE_PATH@@", html_escape(base_path))
        .replace("@@BASE_PATH_JSON@@", json.dumps(base_path))
    )


def display_url(host: str, port: int, base_path: str = "") -> str:
    return f"{format_url(host, port)}{base_path or ''}/"


def local_share_urls(port: int, base_path: str = "") -> list[str]:
    addresses: set[str] = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            address = info[4][0]
            if not address.startswith("127."):
                addresses.add(address)
    except OSError:
        pass
    return [f"http://{address}:{port}{base_path or ''}/" for address in sorted(addresses)]


def maybe_open_browser(url: str, enabled: bool) -> None:
    if not enabled:
        return
    try:
        webbrowser.open(url)
    except Exception as exc:
        print(f"Could not open browser automatically: {exc}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=os.environ.get("XFLY_GUI_HOST", DEFAULT_HOST))
    parser.add_argument("--port", type=int, default=default_port_from_env())
    parser.add_argument("--share", action="store_true", help="Listen on all interfaces for LAN/VPN access.")
    parser.add_argument("--auto-port", dest="auto_port", action="store_true", help="Try the next port if busy.")
    parser.add_argument("--no-auto-port", dest="auto_port", action="store_false")
    parser.set_defaults(auto_port=False)
    parser.add_argument("--open", dest="open_browser", action="store_true", help="Open the local URL in a browser.")
    parser.add_argument("--no-open", dest="open_browser", action="store_false")
    parser.set_defaults(open_browser=False)
    parser.add_argument(
        "--base-path",
        default=os.environ.get("XFLY_GUI_BASE_PATH", ""),
        help="URL path prefix when the app is mounted behind a reverse proxy, e.g. /xfly-compare.",
    )
    parser.add_argument("--skip-ngspice-check", action="store_true", help="Launch even if ngspice is not on PATH.")
    parser.add_argument("--once", action="store_true", help="Run one default simulation and exit.")
    args = parser.parse_args()
    if args.share:
        args.host = "0.0.0.0"
    args.base_path = normalize_base_path(args.base_path)

    require_ngspice(args.skip_ngspice_check)

    if args.once:
        result = run_simulation(
            {
                "target_vout": 0.65,
                "output_current_a": 4.0,
                "input_voltage_v": 3.6,
                "lout_nh": 3.0,
                "cfly_nf": 100.0,
                "frequency_mhz_by_topology": {"xfly6s": 100.0, "xfly8s": 50.0, "c3l": 50.0},
                "coupling": 0.70,
                "dcr1_mohm": 20,
                "dcr2_mohm": 20,
                "switch_ron_mohm": 30,
                "switch_coff_pf": 20,
                "gate_drive_v": DEFAULT_GATE_DRIVE_V,
                "gate_cap_pf": DEFAULT_GATE_CAP_PF,
                "stop_us": 4.0,
                "max_step_ps": DEFAULT_MAX_STEP_PS,
                "topologies": ["xfly6s", "xfly8s", "c3l"],
            }
        )
        print(json.dumps(result, indent=2))
        return

    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    httpd = make_http_server(args.host, args.port, args.auto_port, args.base_path)
    actual_port = int(httpd.server_address[1])
    local_url = display_url(args.host, actual_port, args.base_path)
    print(f"Serving Xfly/C3L GUI at {local_url}")
    if args.share:
        share_urls = local_share_urls(actual_port, args.base_path)
        if share_urls:
            print("LAN/VPN URLs:")
            for url in share_urls:
                print(f"  {url}")
        else:
            print(f"LAN/VPN URL: http://<your-machine-ip>:{actual_port}{args.base_path}/")
    print(f"Run outputs: {RUN_ROOT}")
    maybe_open_browser(local_url, args.open_browser)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server")


if __name__ == "__main__":
    main()
