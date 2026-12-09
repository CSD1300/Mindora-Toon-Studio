import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))

from mindora2d import MindoraRenderer, split_caption


def test_caption_chunks_stay_compact():
    chunks=split_caption("Overthinking makes you imagine problems that have not happened")
    assert all(1 <= len(chunk) <= 4 for chunk in chunks)
    assert [word for chunk in chunks for word in chunk] == "Overthinking makes you imagine problems that have not happened".split()


def test_frame_is_real_rgb_and_changes_over_time():
    project={
      "aspect_ratio":"16:9","width":640,"height":360,"fps":12,"captions":True,
      "output":"unused.mp4",
      "scenes":[{"duration":2,"background":"home","narration":"A person thinks before acting.",
        "characters":[{"x":.5,"y":.8,"action":"walk","expression":"worried"}],
        "props":[{"type":"thought_bubble","x":.72,"y":.3}]}]
    }
    renderer=MindoraRenderer(project,ROOT)
    a=renderer.render_frame(.2)
    b=renderer.render_frame(1.1)
    assert a.mode == "RGB"
    assert a.size == (640,360)
    assert a.tobytes() != b.tobytes()


def test_dimensions_are_made_h264_compatible():
    project={
      "aspect_ratio":"16:9","width":721,"height":405,"fps":12,
      "output":"unused.mp4", "scenes":[{"duration":1,"background":"abstract"}]
    }
    renderer=MindoraRenderer(project,ROOT)
    assert renderer.width == 720
    assert renderer.height == 404
