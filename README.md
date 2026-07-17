# OpenPELS

**An open-source power electronics librarian system for training AI design co-pilots.**

[Read the OpenPELS paper](OPEN-PELS.pdf) | [Browse the catalog](catalog/README.md) | [Explore the source library](library/README.md)

OpenPELS turns power electronics simulation files, schematics, documentation, annotations, and results into searchable, reviewable engineering records. It preserves native simulator assets while adding manifests, schematic previews, validation status, machine-readable structure, and human feedback that can be reused by engineers and AI agents.

The goal is not to replace engineering judgment. OpenPELS provides a data-centric workflow in which automation proposes structure, simulations generate evidence, and experts review connectivity, assumptions, and results before a model is treated as validated.

## Why OpenPELS?

Power electronics models are often scattered across simulator projects, drawings, screenshots, PDFs, vendor libraries, and partially documented output folders. Even useful designs can be difficult to search, reproduce, compare, or pass into an automated workflow.

OpenPELS addresses that gap by organizing each concrete simulation model as a durable record containing:

- provenance and descriptive metadata;
- native source files and simulator-specific dependencies;
- schematic images and detected component/connectivity data;
- topology, application, keyword, and validation tags;
- run notes, plots, waveforms, and comparison evidence; and
- saved human corrections for future retrieval and training.

This creates an agentic data flywheel: a larger curated database supports better tools, better tools help more users inspect and extend the library, and their corrections produce higher-quality data.

## Repository at a Glance

The OpenPELS paper describes a database of more than 300 LTspice, NGspice, PLECS, and SIMPLIS examples. The generated index currently checked into this repository contains 299 model entries:

| Simulator | Entries |
| --- | ---: |
| LTspice | 43 |
| NGspice | 151 |
| PLECS | 92 |
| SIMPLIS | 13 |
| **Total** | **299** |

Each entry represents one complete simulator-specific model. Similar topologies in different tools remain separate because their assumptions, source formats, dependencies, numerical behavior, and reproduction paths may differ.

## How the Workflow Fits Together

1. **Collect native models.** Simulator projects and their supporting assets remain intact in `library/`.
2. **Build structured records.** The catalog builder creates indexed entries with manifests, descriptions, schematics, source files, run notes, and result locations.
3. **Recognize schematics.** The local analysis agent detects components and connectivity, then generates a draft netlist.
4. **Review and correct.** Engineers edit labels, bounding boxes, wiring, metadata, and validation status in the catalog manager.
5. **Simulate and cross-check.** Generated models and results are compared with source-derived references and expected behavior.
6. **Reuse the evidence.** Corrections, annotations, netlists, and verification decisions become searchable training data for later tools and skills.

OpenPELS introduces tokenization around existing artifacts instead of requiring every model to be converted into a universal format. Tokens can represent a topology netlist, component model, control block, schematic region, simulation package, source reference, or validation result. Native files remain the source of truth.

## Quick Start

### Browse the catalog locally

Python 3.10 or newer is recommended. The catalog browser itself uses the Python standard library.

```sh
git clone https://github.com/IEEE-PELS/OpenPELS.git
cd OpenPELS
python3 catalog/app/server.py --host 127.0.0.1 --port 8765
```

Open <http://127.0.0.1:8765/> to filter entries by simulator or status, inspect source files and schematics, edit metadata, and review saved results.

### Enable schematic recognition

Install the optional computer-vision dependencies:

```sh
python3 -m pip install -r catalog/requirements-schematic-analysis.txt
python3 catalog/app/server.py --host 127.0.0.1 --port 8765
```

The Analysis tab can detect component boxes, assign labels, rebuild connectivity, generate a draft SPICE netlist, and save human corrections. Recognition output is a proposal, not proof of electrical correctness; use source cross-checks, graph checks, simulation, and expert review before promotion.

### Rebuild the generated catalog

```sh
python3 catalog/tools/build_entries.py
```

The builder refreshes generated entries from the source library while preserving the original simulator folders. See [catalog/README.md](catalog/README.md) for the entry contract, status values, platform-specific schematic export commands, and benchmarking tools.

## Xfly6S / Xfly8S / C3L Case Study

The paper demonstrates OpenPELS on three buck-derived candidates for 4:1 DC-DC conversion: Xfly6S, Xfly8S, and the coupled three-level buck (C3L). An AI-assisted workflow interpreted hand-drawn schematics, generated NGspice decks, swept operating conditions, and compared current balancing, flying-capacitor balancing, startup behavior, and efficiency.

The study also exposes why human review is essential: an initially plausible Xfly8S reconstruction connected flying capacitors to the wrong switching nodes. The corrected topology, simulation decks, results, and explanations remain in the repository as reusable evidence rather than being discarded after the experiment.

Run the interactive comparison tool locally:

```sh
python3 -m pip install -r requirements-xfly-compare.txt
python3 launch_xfly_compare.py
```

Use `python3 launch_xfly_compare.py --share` only on a trusted LAN or VPN. Deployment guides are also available for [Google Cloud Run](cloudrun/README.md), [Hugging Face Spaces](huggingface/README.md), and an [internal Linux server](deploy/internal-server/README.md).

## Repository Layout

```text
OpenPELS/
|-- library/                 Native LTspice, NGspice, PLECS, and SIMPLIS assets
|-- catalog/
|   |-- entries/             Generated model records
|   |-- index.json           Machine-readable search index
|   |-- schema/              Manifest schema
|   |-- app/                 Local catalog and review interface
|   |-- annotations/         Human schematic-review data
|   `-- tools/               Build, export, and benchmark utilities
|-- skills/                  Simulator automation skills
|-- cloudrun/                Google Cloud Run deployment helper
|-- huggingface/             Hugging Face Spaces deployment helper
|-- deploy/                  Self-hosting configuration
|-- launch_xfly_compare.py   Case-study GUI launcher
`-- OPEN-PELS.pdf            Project paper and technical overview
```

Generated simulator outputs such as logs, raw waveforms, cache files, and `results/` folders are intentionally ignored. Keep reusable source models, documentation, schematic previews, and regeneration scripts under version control.

## Design Principles

- **One entry, one concrete simulation model.** Models are not collapsed into topology-only abstractions.
- **Preserve native assets.** Simulator-specific files and dependencies remain available for reproduction.
- **Treat human interaction as data.** Reviews, corrections, tags, and validation decisions are retained.
- **Prepare artifacts for tokenized reuse.** Models can be searched, compared, checked, and passed between tools.
- **Keep experts in the loop.** AI-generated schematics, netlists, and conclusions require engineering validation.
- **Allow incremental quality.** Entries can be added before full verification and promoted as evidence improves.

## Contributing

Contributions can include new simulation models, missing documentation, schematic exports, reproducible run scripts, validation results, metadata improvements, or corrected annotations. Please keep each model self-contained, record its provenance and external dependencies, and avoid committing generated logs or raw simulator output.

Before submitting a catalog change:

```sh
python3 catalog/tools/build_entries.py
git diff --check
```

If your contribution changes schematic-analysis behavior, also run the relevant benchmark commands documented in [catalog/README.md](catalog/README.md).

## Citation

If OpenPELS supports your research, please cite the project paper:

> Minjie Chen, "OpenPELS: An Open-Source Power Electronics Librarian System for Training AI Design Co-Pilots," 2026.

The full paper, including the architecture, design principles, database workflow, Xfly case study, and references, is available as [OPEN-PELS.pdf](OPEN-PELS.pdf).

## License

OpenPELS is released under the [MIT License](LICENSE). Individual simulator examples, third-party models, vendor files, and referenced assets may retain their original licenses or usage terms; review model-local attribution before redistribution or commercial use.
