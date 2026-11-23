"""
4_postprocess_video.py
----------------------
Takes the raw talking-head video from SadTalker and produces a
polished Instagram Reel:
  - Scales to 9:16 (1080x1920) with blurred background fill
  - Adds background music (looped/faded)
  - Burns in auto-generated subtitles from the script text
  - Adds a Meesho-style CTA bar at the bottom
  - Outputs final_reel.mp4

Requirements:
    pip install moviepy Pillow
    ffmpeg must be in PATH (installed via apt or brew)

Usage:
    python 4_postprocess_video.py \
        --video output/talking_head.mp4 \
        --script output/script.txt \
        --music assets/bg_music.mp3 \
        --output output/final_reel.mp4
"""

import argparse
import os
import textwrap
import subprocess
import sys

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--video",  default="output/talking_head.mp4")
    p.add_argument("--script", default="output/script.txt")
    p.add_argument("--music",  default="assets/bg_music.mp3")
    p.add_argument("--output", default="output/final_reel.mp4")
    p.add_argument("--cta",    default="Comment LINK to get the product link! 🛍️")
    return p.parse_args()

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

REEL_W, REEL_H = 1080, 1920   # 9:16
FACE_H         = 1080          # face video will be centered in top ~56% of frame
FONT           = "DejaVuSans-Bold"
SUBTITLE_FONT_SIZE = 52
CTA_FONT_SIZE      = 44
CTA_BAR_H          = 110
BG_MUSIC_VOLUME    = 0.15      # keep music quiet under voice


def build_subtitle_clips(script_text: str, video_duration: float):
    """
    Split the script into ~6-word chunks and time them evenly across the video.
    Returns a list of moviepy TextClip objects.
    """
    from moviepy.editor import TextClip

    words  = script_text.split()
    chunks = [" ".join(words[i:i+6]) for i in range(0, len(words), 6)]
    if not chunks:
        return []

    clip_dur   = video_duration / len(chunks)
    sub_clips  = []

    for idx, chunk in enumerate(chunks):
        wrapped = textwrap.fill(chunk, width=28)
        tc = (
            TextClip(
                wrapped,
                fontsize=SUBTITLE_FONT_SIZE,
                font=FONT,
                color="white",
                stroke_color="black",
                stroke_width=3,
                method="caption",
                size=(REEL_W - 80, None),
                align="center",
            )
            .set_start(idx * clip_dur)
            .set_duration(clip_dur)
            .set_position(("center", REEL_H - CTA_BAR_H - 180))
        )
        sub_clips.append(tc)

    return sub_clips


def build_cta_bar(cta_text: str, duration: float):
    """Solid pink bar with white CTA text pinned to bottom."""
    from moviepy.editor import TextClip, ColorClip, CompositeVideoClip

    bar = ColorClip(
        size=(REEL_W, CTA_BAR_H),
        color=(233, 30, 99),   # Meesho pink
        duration=duration,
    ).set_position(("center", REEL_H - CTA_BAR_H))

    txt = (
        TextClip(
            cta_text,
            fontsize=CTA_FONT_SIZE,
            font=FONT,
            color="white",
            method="label",
        )
        .set_duration(duration)
        .set_position(("center", REEL_H - CTA_BAR_H + 18))
    )

    return [bar, txt]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    args = parse_args()

    # Lazy import so missing package gives a clear error
    try:
        from moviepy.editor import (
            VideoFileClip, AudioFileClip,
            CompositeVideoClip, CompositeAudioClip,
            ColorClip,
        )
    except ImportError:
        sys.exit("moviepy not installed. Run: pip install moviepy")

    print("▶  Loading talking-head video …")
    face_clip = VideoFileClip(args.video)
    duration  = face_clip.duration

    # ── 1. Scale face video, keep aspect ratio, centre on 9:16 canvas ──────
    scale   = min(REEL_W / face_clip.w, FACE_H / face_clip.h)
    fw      = int(face_clip.w * scale)
    fh      = int(face_clip.h * scale)
    face_clip = face_clip.resize((fw, fh))

    # Blurred background = face clip scaled to fill full frame, heavily blurred
    # (we use ffmpeg for the blur because moviepy's blur is slow)
    bg_path = "output/_bg_blur.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-i", args.video,
        "-vf", f"scale={REEL_W}:{REEL_H}:force_original_aspect_ratio=increase,"
               f"crop={REEL_W}:{REEL_H},boxblur=20:5",
        "-an", "-t", str(duration), bg_path,
    ], check=True, capture_output=True)

    bg_clip = VideoFileClip(bg_path).set_position((0, 0))

    # Centre face in upper portion of frame
    x_off = (REEL_W - fw) // 2
    y_off = (REEL_H - CTA_BAR_H - fh) // 2
    face_positioned = face_clip.set_position((x_off, y_off))

    # ── 2. Subtitles ────────────────────────────────────────────────────────
    script_text = ""
    if os.path.exists(args.script):
        with open(args.script) as f:
            script_text = f.read()
    sub_clips = build_subtitle_clips(script_text, duration)

    # ── 3. CTA bar ──────────────────────────────────────────────────────────
    cta_layers = build_cta_bar(args.cta, duration)

    # ── 4. Composite video ──────────────────────────────────────────────────
    all_layers = [bg_clip, face_positioned] + sub_clips + cta_layers
    final_video = CompositeVideoClip(all_layers, size=(REEL_W, REEL_H))

    # ── 5. Audio: original voice + background music ─────────────────────────
    if os.path.exists(args.music):
        print("▶  Mixing background music …")
        bg_music = (
            AudioFileClip(args.music)
            .audio_loop(duration=duration)
            .volumex(BG_MUSIC_VOLUME)
        )
        mixed_audio = CompositeAudioClip([face_clip.audio, bg_music])
        final_video = final_video.set_audio(mixed_audio)
    else:
        print("⚠  No background music found at", args.music, "— skipping.")
        final_video = final_video.set_audio(face_clip.audio)

    # ── 6. Export ────────────────────────────────────────────────────────────
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    print(f"▶  Rendering final Reel → {args.output} …")
    final_video.write_videofile(
        args.output,
        fps=30,
        codec="libx264",
        audio_codec="aac",
        bitrate="4000k",
        threads=4,
        preset="fast",
    )
    print("✅  Done:", args.output)


if __name__ == "__main__":
    main()
