import os
import subprocess
from pathlib import Path

# 動画フォルダ
VIDEO_DIR = "dataset/スイング"  # 例: "dataset/スイング"

# 対象拡張子
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".mts", ".m2ts"}


def get_video_codec(video_path):
    """動画コーデック取得"""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=codec_name",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path)
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True
    )

    return result.stdout.strip()


def convert_to_h264(video_path):
    """H264へ変換"""
    
    temp_path = video_path.with_suffix(".tmp.mp4")

    cmd = [
        "ffmpeg",
        "-i", str(video_path),
        "-c:v", "libx264",
        "-c:a", "copy",
        str(temp_path)
    ]

    subprocess.run(cmd, check=True)

    os.remove(video_path)
    os.rename(temp_path, video_path)


for video_file in Path(VIDEO_DIR).rglob("*"):
    if video_file.suffix.lower() not in VIDEO_EXTS:
        continue

    codec = get_video_codec(video_file)

    print(f"{video_file.name}: {codec}")

    if codec != "h264":
        convert_to_h264(video_file)
    else:
        print("  → H264なのでスキップ")