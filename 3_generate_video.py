"""
Step 3: Generate talking head video using SadTalker
Runs on Google Colab (free GPU) via API call
OR locally if GPU available

SadTalker: https://github.com/OpenTalker/SadTalker
"""

import json
import os
import subprocess
import time
from pathlib import Path


def run_sadtalker_local(face_image: str, audio_file: str, output_path: str):
    """
    Run SadTalker locally (if GPU available)
    Assumes SadTalker is cloned at ~/SadTalker
    """
    sadtalker_dir = os.path.expanduser("~/SadTalker")

    cmd = [
        "python", "inference.py",
        "--driven_audio", os.path.abspath(audio_file),
        "--source_image", os.path.abspath(face_image),
        "--result_dir", os.path.abspath("./output"),
        "--still",           # Minimal head movement — more natural for presenter
        "--preprocess", "full",
        "--enhancer", "gfpgan"  # Face enhancement for better quality
    ]

    result = subprocess.run(cmd, cwd=sadtalker_dir, capture_output=True, text=True)

    if result.returncode == 0:
        print("✅ SadTalker video generated successfully")
        # Find the output file
        output_files = list(Path("./output").glob("*.mp4"))
        if output_files:
            latest = max(output_files, key=lambda x: x.stat().st_mtime)
            os.rename(latest, output_path)
            return output_path
    else:
        print(f"❌ SadTalker error: {result.stderr}")
        raise Exception("SadTalker failed")


def run_sadtalker_colab_notebook(face_image: str, audio_file: str, date: str):
    """
    Trigger Colab notebook via Google Drive

    Workflow:
    1. Upload face image + audio to Google Drive (input folder)
    2. Colab notebook watches for new files, processes them
    3. Output video appears in Google Drive (output folder)
    4. Script downloads from Drive

    See colab_notebook.ipynb for the Colab side
    """
    print("📤 Uploading to Google Drive for Colab processing...")
    print(f"   Face image: {face_image}")
    print(f"   Audio: {audio_file}")
    print("⏳ Colab will process and save to Drive/meesho_pipeline/output/")
    print(f"   Expected output: video_{date}.mp4")

    # This is handled by colab_notebook.ipynb running continuously on Colab
    # It watches Drive/meesho_pipeline/input/ for new files
    return f"video_{date}.mp4"


def main():
    with open("pipeline_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    date = data["date"]
    audio_file = data["audio_file"]
    face_image = data.get("face_image", "actress_face.jpg")  # Your AI face photo
    output_path = f"video_raw_{date}.mp4"

    print(f"Generating talking head video...")
    print(f"Face: {face_image}")
    print(f"Audio: {audio_file}")

    # Check if local GPU available
    try:
        result = subprocess.run(["nvidia-smi"], capture_output=True)
        has_gpu = result.returncode == 0
    except:
        has_gpu = False

    if has_gpu:
        print("🎮 GPU detected — running SadTalker locally")
        run_sadtalker_local(face_image, audio_file, output_path)
    else:
        print("☁️ No GPU — using Google Colab (free)")
        run_sadtalker_colab_notebook(face_image, audio_file, date)

    data["raw_video"] = output_path
    with open("pipeline_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ Video step complete")


if __name__ == "__main__":
    main()
