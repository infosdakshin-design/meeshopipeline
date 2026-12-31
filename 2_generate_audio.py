"""
Step 2: Convert Malayalam script to audio using Google Text-to-Speech
Free tier — no billing needed for this volume
"""

import json
import os
from pathlib import Path


def generate_audio_gtts(script: str, output_path: str = "audio.mp3"):
    """
    Use gTTS (Google Text-to-Speech) — completely free, no API key needed
    pip install gtts
    """
    from gtts import gTTS

    tts = gTTS(text=script, lang='ml', slow=False)
    tts.save(output_path)
    print(f"✅ Audio saved to {output_path}")
    return output_path


def generate_audio_edge_tts(script: str, output_path: str = "audio.mp3"):
    """
    Alternative: Microsoft Edge TTS — free, higher quality
    pip install edge-tts
    Voice: ml-IN-MidhunNeural (male) or ml-IN-SobhanaNeural (female)
    """
    import asyncio
    import edge_tts

    async def _generate():
        communicate = edge_tts.Communicate(
            text=script,
            voice="ml-IN-SobhanaNeural"  # Female Malayalam voice — perfect for our persona
        )
        await communicate.save(output_path)

    asyncio.run(_generate())
    print(f"✅ Audio saved to {output_path} using Edge TTS (Sobhana - Malayalam female)")
    return output_path


def main():
    # Load script from previous step
    with open("pipeline_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    script = data["script"]
    date = data["date"]

    os.makedirs("output", exist_ok=True)
    output_path = f"output/audio_{date}.mp3"

    print(f"Converting script to Malayalam audio...")
    print(f"Script: {script[:100]}...")

    # Try Edge TTS first (better quality), fall back to gTTS
    try:
        generate_audio_edge_tts(script, output_path)
        method = "edge_tts"
    except Exception as e:
        print(f"Edge TTS failed ({e}), falling back to gTTS...")
        generate_audio_gtts(script, output_path)
        method = "gtts"

    # Update pipeline data
    data["audio_file"] = output_path
    data["tts_method"] = method

    with open("pipeline_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ Audio generation complete using {method}")


if __name__ == "__main__":
    main()
