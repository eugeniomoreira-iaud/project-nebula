# Handoff: Nebula promo Reels

Temporary file. Delete it when the video is finished. Written 2026-12-24.

`GUIA.md` is the full guide (script, client decisions, visual system, recipes). This file only records the local setup and what is left.

The final film is no longer the one made here. It is `video/nebula-reels/output/final.mp4` (2 min 22 s, real Almofala cloud); see `video/nebula-reels/PLAN.md`. The setup and state below are about the Python version in this folder.

## Where things are

- **Code, fonts, logos, guide:** this folder, `docs/design/video/`.
- **Big files (not in git):** the owner's Google Drive, in the folder **`Nebula - vídeo e modelo de Almofala`**, at the top level of My Drive (UFC/iaud account). It holds:
  - `Nebula-completo-v5.mp4`: latest video of the Python version.
  - `Almofala-teste-1.mp4`: test video of the church model.
  - `almofala-sintetica-6M.laz`, `almofala-sintetica-800k.laz`, `almofala-sintetica-com-interior-750k.laz`: synthetic church clouds.
  - `GUIA.md`, `GUIA-v5.md` and the code and patch zips: older copies. The files in this repository are the ones to edit.
- **Generated, ignored by git:** `.venv/`, `cloud.npz` (738 MB), `libsplat.so`, `mv/`, `t2/v/`, `Nebula-completo.mp4`.

To find the Drive folder on a Mac with Google Drive for desktop (the "My Drive" name depends on the system language):

```bash
find ~/Library/CloudStorage/GoogleDrive-*/ -maxdepth 2 -type d -name 'Nebula - v*Almofala'
```

On Windows, look in the Google Drive letter (usually `G:`), under My Drive. Without the desktop app, search for the folder name with a Google Drive connector.

The render does not need anything from Drive: `almofala.py` generates the cloud.

## State

- The video of the Python version (v5) was rendered on a Mac (Apple clang, Python 3.13) on 2026-12-24. All 4143 frames were compared with `Nebula-completo-v5.mp4` at half size: mean SSIM 0.993, minimum 0.968. Length and audio level also match. The two are equivalent, so the new file was not added to Drive.
- One change to the code delivered with v5: `k.py` line 2 loads fonts from `fonts/` instead of `~/.fonts/`.
- Scene N15 still shows a placeholder for the screen recording.

## How to resume

Run from this folder. On a new computer, install `ffmpeg`, a C compiler and `uv`, then:

```bash
uv venv .venv --python 3.13 && uv pip install --python .venv numpy opencv-python pillow scipy
```

```bash
source .venv/bin/activate && bash ./monta.sh prepara
```

Render four scenes at a time, then assemble (about 15 min on a 10-core Mac with 24 GB; use `-P 2` with less memory):

```bash
printf '%s\n' 01 02 03 04 05 06 07 08 09 10 11 12 13 17 14 15 16 | xargs -P 4 -I{} bash ./monta.sh cena {} && bash ./monta.sh junta
```

The result is `Nebula-completo.mp4`. `exporta.py` (LAZ export) also needs `laspy[lazrs]`.

## Left to do

- [x] Run the full render and compare it with v5.
- [ ] Owner watches the full video and lists changes.
- [ ] Record the narration, then match word and scene timing to it (`GUIA.md`, section 9; for the final film, the times are in `video/nebula-reels/PLAN.md`).
- [ ] Decide between "laser" and "drone e SLAM" in the narration at 58 s.
- [ ] Record about 7 s of Nebula on screen, vertical, for 109 to 116 s of the final film. It currently shows a placeholder. Keep the master in `video/nebula-reels/captures/` and a copy in `video/nebula-reels/public/`.
- [x] Set up the real Almofala survey cloud: done in `video/nebula-reels/`.
- [ ] Confirm the logo grouping and each institution's usage rules.
- [ ] Listen to the provisional soundtrack; keep or replace it.
- [ ] Check on a phone that the Instagram interface does not cover the tags.
- [ ] Delete this file.
