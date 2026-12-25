"""Render the film with the make-video tools. Run in the skill's shell setup: python -B render.py"""
import json, os, subprocess, sys
from pathlib import Path
from tools.video.video_compose import VideoCompose

v = Path(os.environ["VIDEO_DIR"])
marks = [("documentar", 0), ("ponto", 9), ("memoria", 15), ("reduzir", 24), ("ideia", 31), ("octree", 36), ("camera", 45), ("rust", 52), ("registro", 58), ("corte", 69),
         ("classes", 73.2), ("comparacao", 77.2), ("ortofoto", 81.6), ("render", 85.6), ("voo", 94.6), ("funcoes", 104.2), ("gravacao", 109.2), ("versoes", 116.2), ("simbolo", 121.5), ("logos", 134.8)]
ends = [t for _, t in marks[1:]] + [142.1]
os.environ["VIDEO_STUDIO_GPU"] = "1"  # three.js draws the points on the graphics card
music = str(v / "assets/trilha.wav")
ed = {
    "version": "1.0", "render_runtime": "remotion", "composition_mode": "atelier",
    "cuts": [{"id": n, "source": "atelier", "in_seconds": a, "out_seconds": b} for (n, a), b in zip(marks, ends)],
    "bespoke": {"entry": str(v / "nebula-three-atelier/index.tsx"), "composition_id": "Film", "public_dir": str(v / "public"),
                "art_direction": "LInA colours and type; one cloud of points, colour arrives with Nebula", "crf": 18, "concurrency": 8},
    "audio": {"music": {"src": music}},
}
(v / "render_props.json").write_text(json.dumps(ed, ensure_ascii=False, indent=1), encoding="utf-8")
r = VideoCompose().execute({"operation": "render", "edit_decisions": ed, "audio_path": music, "output_path": str(v / "output/final.mp4")})
print(r.success, r.error)
if not r.success:
    sys.exit(1)
subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(v / "output/final.mp4"), "-vf", "scale=720:-2", "-crf", "21", "-c:a", "copy", str(v / "output/final-phone.mp4")], check=True)
