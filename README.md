# Nebula

<p>
  <a href="https://lina-ufc.com"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/design/brand/institutions/lina-assinatura-en-lateral-creme.svg">
    <img src="docs/design/brand/institutions/lina-assinatura-en-lateral-ferro.svg" alt="LInA, Laboratory of Information Modeling" height="56">
  </picture></a>
  &nbsp;&nbsp;&nbsp;
  <a href="https://www.ufc.br"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/design/brand/institutions/ufc-brasao1-horizontal-branco.png">
    <img src="docs/design/brand/institutions/ufc-brasao1-horizontal-cor.svg" alt="Federal University of Ceará" height="56">
  </picture></a>
</p>

An out-of-core point cloud viewer and toolkit for cultural heritage
documentation, built to handle multi-billion-point scans on a laptop.

Nebula is an academic research project at [LInA, the Laboratory of Information
Modeling: Art.Architecture.Environment](https://lina-ufc.com) of the Federal
University of Ceará (UFC), Brazil, developed by Prof. Eugênio Moreira within,
and funded by, the DocumentaCE project.

Documentation: <https://eugeniomoreira-iaud.github.io/project-nebula/>

## Research context

Digital documentation of built heritage produces very large point clouds.
Terrestrial laser scanning, SLAM, drone photogrammetry and close-range capture
of ornamented elements are combined and registered into one dataset per
building, and that dataset feeds cleaning, sections, segmentation,
characterisation and Heritage BIM (HBIM). A single building easily reaches
billions of points.

The tools commonly used for this work, such as CloudCompare, load whole clouds
into RAM and video memory, draw them without level of detail and run most
operations on one thread. In practice this limits a workstation to a few
hundred million points, so teams decimate, tile or split their data before they
can look at it, and lose detail and time on the way.

Nebula explores the opposite assumption: the cloud is bigger than memory.
Clouds live on disk as a multi-resolution octree and stream to the GPU on
demand, and processing uses every CPU core. The aim is to make the full
dataset usable on the hardware a research lab or a heritage office already
has.

### DocumentaCE

DocumentaCE is a digital documentation initiative for the built heritage of the
state of Ceará, Brazil, carried out since 2022 under the *Cientista Chefe da
Cultura* programme with support from SECULT-CE and FUNCAP and technical support
from IPHAN. Its point cloud processing workflow (registration, cleaning,
sections, segmentation) is the setting that motivates Nebula's features and
the scale it is designed for. Nebula is developed independently of any
heritage site or dataset; nothing in its core is specific to heritage.

## Goals

1. **Render** billions of points smoothly on an RTX-class laptop.
2. **Open** huge files in milliseconds after a one-time conversion.
3. **Process** with every core and the GPU: subsampling, normals, distances,
   registration, classification.

## Status

Nebula is research software under active development (version 0.6). The
desktop app converts, opens and renders clouds, and offers:

- navigation, clipping, sections, measurement and transforms, with undo;
- point classes and non-destructive edits (lasso, plane and filter
  selections), LAS/LAZ export and processing reports;
- registration by point pairs and automatic fine alignment (ICP);
- orthophoto export, georeferencing, saved views and camera paths;
- cloud-to-cloud and M3C2 distances, plane fitting and geometric features;
- ground, height above ground, vegetation, contour and plane classification;
- split, clone and merge.

Most features are tested on synthetic data. Acceptance on real GPU hardware and
on 2B+ point projects is still pending. Installers are not code-signed. Plans,
progress and open items: [`docs/plans/README.md`](docs/plans/README.md).

## Architecture

Cargo workspace:

| Crate | Purpose |
|---|---|
| `nebula-core` | On-disk octree format (Potree 2.0 compatible), memory-mapped reader, converter from LAS/LAZ, E57, PLY |
| `nebula-render` | wgpu renderer: LOD traversal, node streaming cache, eye-dome lighting, color modes |
| `nebula-app` | egui application: multi-cloud scene, navigation, segment, clip, measure, transform |

Specs live in `docs/specs/`, implementation plans in `docs/plans/`; finished rounds are under `done/`, superseded documents under `obsolete/`.
Agent rules: [`AGENTS.md`](AGENTS.md).

## Formats

Input: LAS/LAZ, E57, PLY (binary and ASCII). Attributes: position, RGB,
intensity, optional normals, arbitrary extra scalars.

Native storage: Potree 2.0 octree directory (`metadata.json`, `hierarchy.bin`,
`octree.bin`). Output opens directly in the Potree web viewer.

## Installing

Download an installer from the repository's GitHub Releases page:

- Windows: `nebula-<version>-x86_64-pc-windows-msvc-setup.exe` installs for the
  current user without administrator rights. The `.zip` holds a portable
  `nebula-app.exe`.
- macOS (Apple Silicon and Intel): open `nebula-<version>-universal-apple-darwin.dmg`
  and drag Nebula into Applications.

Builds are not code-signed, so the operating system warns on first launch:

- Windows SmartScreen ("Windows protected your PC"): click **More info**, then
  **Run anyway**.
- macOS Gatekeeper ("cannot be opened" or "unidentified developer"): right-click
  Nebula in Applications and choose **Open**. On macOS 15 and later, try to open
  it once, then go to System Settings > Privacy & Security and click
  **Open Anyway**. Alternatively, in Terminal:

  ```
  xattr -dr com.apple.quarantine /Applications/Nebula.app
  ```

## Building

The core library declares Rust 1.85. The desktop crates and their direct graphics
dependencies declare Rust 1.88. The current workspace lockfile is tested with
Rust 1.100.1, pinned in `rust-toolchain.toml`; this does not establish a
workspace-wide minimum supported version.

```
cargo build --locked --release
```

The viewer executable is `target/release/nebula-app.exe` (Windows release builds
open no console window). Run it by double-clicking it, or with:

```
cargo run --release -p nebula-app
```

## Feedback

Issues are open for bug reports, questions and suggestions. The project does
not accept code contributions for now.

When reporting a problem, turn on **Debug mode** in the status bar first. It
records a usage log (events and per-frame timings, JSON Lines) for each
session, and the setting persists across restarts. Each log starts with the app version, operating system, CPU, memory
and graphics adapter. The folder button next to the switch opens the log
folder: `%LOCALAPPDATA%\Nebula\logs` on Windows,
`~/Library/Application Support/Nebula/logs` on macOS. Send the `.jsonl` files
from there. Developers can still pass `--dev-log <file>` instead.

## AI-assisted development

Nebula is developed with AI coding assistants (Anthropic's Claude Code and
OpenAI's Codex) working from specifications and plans written and reviewed by
the author. The author directs the design, reviews the changes and is
responsible for the code, its tests and its results. The specifications and
plans are kept in [`docs/specs/`](docs/specs/) and [`docs/plans/`](docs/plans/);
the rules the assistants follow are in [`AGENTS.md`](AGENTS.md).

## How to cite

If you use Nebula in research or published work, please cite it. GitHub's
**Cite this repository** button reads [`CITATION.cff`](CITATION.cff).

> Moreira, E. (2026). *Nebula: an out-of-core point cloud viewer and toolkit
> for cultural heritage documentation* (Version 0.6.6) [Computer software].
> LInA, Federal University of Ceará. https://github.com/eugeniomoreira-iaud/project-nebula

## Author

Prof. Eugênio Moreira ([ORCID 0000-0001-8968-5533](https://orcid.org/0000-0001-8968-5533)),
LInA, Institute of Architecture and Urbanism and Design (IAUD), Federal
University of Ceará.

## Acknowledgements

Nebula is developed within, and funded by, the DocumentaCE project, under the
*Cientista Chefe da Cultura* programme of the State of Ceará, with support from
SECULT-CE and FUNCAP.

<p>
  <a href="https://lina-ufc.com"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/design/brand/institutions/documenta-ce-completo-branco.svg">
    <img src="docs/design/brand/institutions/documenta-ce-completo-cor.svg" alt="DocumentaCE" height="56">
  </picture></a>
  &nbsp;&nbsp;&nbsp;
  <a href="https://www.secult.ce.gov.br"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/design/brand/institutions/cientista-chefe-horizontal-branco-sobre-grafite.svg">
    <img src="docs/design/brand/institutions/cientista-chefe-horizontal-cor.svg" alt="Cientista Chefe: Cultura, Inovação e Inclusão Social no Ceará" height="56">
  </picture></a>
  &nbsp;&nbsp;&nbsp;
  <a href="https://www.funcap.ce.gov.br"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/design/brand/institutions/funcap-cor-sobre-branco.png">
    <img src="docs/design/brand/institutions/funcap-horizontal-cor.png" alt="FUNCAP" height="56">
  </picture></a>
</p>

## License

[Apache License 2.0](LICENSE). You may use, change and sell the code. If you
redistribute it, or a modified version, keep the attribution in [NOTICE](NOTICE).
Citing the work is a request, not a licence term.

## Third-party fonts

The app bundles Inter and JetBrains Mono (SIL Open Font License 1.1) and Roboto Slab (Apache License 2.0). Font files and their licence texts live in `crates/nebula-app/assets/fonts/`. Fonts are static instances of the upstream variable fonts; Inter's private-use character mappings are removed.
