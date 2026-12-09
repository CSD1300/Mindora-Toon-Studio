#!/usr/bin/env python3
"""Render a MINDORA BEYOND animated video from a Gemini-generated project JSON."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0,str(ROOT / "scripts"))

from mindora2d import load_project, MindoraRenderer  # noqa: E402


def main() -> int:
    parser=argparse.ArgumentParser(description="Render a real frame-by-frame 2D MINDORA stickman video.")
    parser.add_argument("project",help="Path to the project JSON created from your script/voiceover")
    parser.add_argument("--preview-only",action="store_true",help="Create a storyboard contact sheet without rendering MP4")
    args=parser.parse_args()
    try:
        project,base=load_project(args.project)
        renderer=MindoraRenderer(project,base)
        if args.preview_only:
            preview=renderer.render_preview()
            print(f"Preview saved: {preview}")
        else:
            video,preview=renderer.render()
            print(f"Video saved:   {video}")
            print(f"Preview saved: {preview}")
            print(f"Duration:      {renderer.duration:.2f} seconds")
            print(f"Resolution:    {renderer.width}x{renderer.height} @ {renderer.fps} fps")
            print("Animation:     frame-by-frame 2D stickman rendering")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
