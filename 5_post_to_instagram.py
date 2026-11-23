"""
5_post_to_instagram.py
----------------------
Uploads the final Reel to Instagram using the Instagram Graph API.

Steps:
  1. Upload video to a public URL (GitHub Release asset via gh CLI)
  2. Create an IG media container (video upload)
  3. Poll until container is FINISHED
  4. Publish the container as a Reel

Requirements:
    pip install requests
    gh CLI must be installed and authenticated (for the upload step)

Environment variables (set as GitHub Secrets):
    INSTAGRAM_ACCESS_TOKEN   — long-lived token from Phase 1
    INSTAGRAM_USER_ID        — numeric IG user ID (17841460900732055)
    GITHUB_TOKEN             — auto-provided by GitHub Actions
    GITHUB_REPOSITORY        — auto-provided by GitHub Actions (owner/repo)

Usage:
    python 5_post_to_instagram.py \
        --video output/final_reel.mp4 \
        --caption "output/caption.txt"   # optional, falls back to default
"""

import argparse
import os
import sys
import time
import subprocess
import json
import requests

# ---------------------------------------------------------------------------
# Config from environment
# ---------------------------------------------------------------------------

ACCESS_TOKEN = os.environ.get("INSTAGRAM_ACCESS_TOKEN", "")
USER_ID      = os.environ.get("INSTAGRAM_USER_ID", "")
GH_TOKEN     = os.environ.get("GITHUB_TOKEN", "")
GH_REPO      = os.environ.get("GITHUB_REPOSITORY", "")   # owner/repo

GRAPH_BASE   = "https://graph.facebook.com/v19.0"

DEFAULT_CAPTION = (
    "🛍️ Meesho find you can't miss!\n"
    "💬 Comment LINK below and I'll send you the product link!\n"
    "#Meesho #MeeshoPicks #OnlineShopping #BudgetFashion "
    "#MeeshoFinds #AffordableStyle #IndianFashion"
)

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--video",   default="output/final_reel.mp4")
    p.add_argument("--caption", default="output/caption.txt",
                   help="Path to a text file with the post caption")
    return p.parse_args()

# ---------------------------------------------------------------------------
# Step 1: Upload video to a public URL via GitHub Release
# ---------------------------------------------------------------------------

def upload_to_github_release(video_path: str) -> str:
    """
    Creates a dated GitHub Release and uploads the video as an asset.
    Returns the public download URL.
    """
    if not GH_TOKEN or not GH_REPO:
        sys.exit("❌  GITHUB_TOKEN or GITHUB_REPOSITORY not set.")

    tag = f"reel-{int(time.time())}"
    print(f"▶  Creating GitHub release {tag} …")

    # Create release
    resp = requests.post(
        f"https://api.github.com/repos/{GH_REPO}/releases",
        headers={
            "Authorization": f"Bearer {GH_TOKEN}",
            "Accept": "application/vnd.github+json",
        },
        json={"tag_name": tag, "name": tag, "draft": False, "prerelease": True},
    )
    resp.raise_for_status()
    release = resp.json()
    upload_url = release["upload_url"].split("{")[0]  # strip template part

    print(f"▶  Uploading video to GitHub release …")
    file_name = os.path.basename(video_path)
    with open(video_path, "rb") as fh:
        up = requests.post(
            f"{upload_url}?name={file_name}",
            headers={
                "Authorization": f"Bearer {GH_TOKEN}",
                "Content-Type": "video/mp4",
            },
            data=fh,
        )
        up.raise_for_status()

    public_url = up.json()["browser_download_url"]
    print(f"✅  Video public URL: {public_url}")
    return public_url

# ---------------------------------------------------------------------------
# Step 2 & 3: Create IG media container and wait for it
# ---------------------------------------------------------------------------

def create_media_container(video_url: str, caption: str) -> str:
    """POST to IG API to create a Reels container. Returns container ID."""
    print("▶  Creating Instagram media container …")
    resp = requests.post(
        f"{GRAPH_BASE}/{USER_ID}/media",
        params={
            "media_type":   "REELS",
            "video_url":    video_url,
            "caption":      caption,
            "share_to_feed": "true",
            "access_token": ACCESS_TOKEN,
        },
    )
    data = resp.json()
    if "error" in data:
        sys.exit(f"❌  Container creation failed: {data['error']}")
    container_id = data["id"]
    print(f"✅  Container ID: {container_id}")
    return container_id


def wait_for_container(container_id: str, max_wait: int = 300) -> None:
    """Poll every 10 s until status is FINISHED (or timeout)."""
    print("▶  Waiting for video processing …")
    deadline = time.time() + max_wait
    while time.time() < deadline:
        resp = requests.get(
            f"{GRAPH_BASE}/{container_id}",
            params={
                "fields":       "status_code,status",
                "access_token": ACCESS_TOKEN,
            },
        )
        data = resp.json()
        status = data.get("status_code", "")
        print(f"   Status: {status}")
        if status == "FINISHED":
            print("✅  Video processing complete.")
            return
        if status == "ERROR":
            sys.exit(f"❌  IG processing error: {data}")
        time.sleep(10)
    sys.exit("❌  Timed out waiting for IG to process the video.")

# ---------------------------------------------------------------------------
# Step 4: Publish
# ---------------------------------------------------------------------------

def publish_container(container_id: str) -> str:
    """Publish the container as a live post. Returns media ID."""
    print("▶  Publishing Reel …")
    resp = requests.post(
        f"{GRAPH_BASE}/{USER_ID}/media_publish",
        params={
            "creation_id":  container_id,
            "access_token": ACCESS_TOKEN,
        },
    )
    data = resp.json()
    if "error" in data:
        sys.exit(f"❌  Publish failed: {data['error']}")
    media_id = data["id"]
    print(f"✅  Reel published! Media ID: {media_id}")
    return media_id

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    args = parse_args()

    if not ACCESS_TOKEN or not USER_ID:
        sys.exit("❌  INSTAGRAM_ACCESS_TOKEN or INSTAGRAM_USER_ID not set.")

    # Load caption
    caption = DEFAULT_CAPTION
    if os.path.exists(args.caption):
        with open(args.caption) as f:
            caption = f.read().strip() or DEFAULT_CAPTION

    if not os.path.exists(args.video):
        sys.exit(f"❌  Video not found: {args.video}")

    # 1. Upload video to public URL
    video_url = upload_to_github_release(args.video)

    # 2. Create container
    container_id = create_media_container(video_url, caption)

    # 3. Wait for processing
    wait_for_container(container_id)

    # 4. Publish
    media_id = publish_container(container_id)

    # 5. Save result
    result = {"media_id": media_id, "video_url": video_url, "caption": caption}
    with open("output/post_result.json", "w") as f:
        json.dump(result, f, indent=2)
    print("📄  Result saved to output/post_result.json")


if __name__ == "__main__":
    main()
