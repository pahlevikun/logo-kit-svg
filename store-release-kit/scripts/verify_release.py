#!/usr/bin/env python3
"""Validate a store release manifest against files and the bundled profiles."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

CONTRACTS = json.loads(Path(__file__).with_name("contracts.json").read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    return subprocess.check_output(args, stderr=subprocess.PIPE)


def resolve_file(root, entry):
    path = root / entry
    require(not Path(entry).is_absolute() and path.resolve().is_relative_to(root), "path escapes release folder")
    require(path.is_file(), "missing file")
    return path


def ratio(w, h):
    divisor = math.gcd(w, h)
    return w // divisor, h // divisor


def allowed_size(profile, w, h):
    if w <= 0 or h <= 0:
        return False
    if "sizes" in profile:
        return [w, h] in profile["sizes"]
    for dimension, value in (("width", w), ("height", h), ("side", w), ("side", h)):
        if dimension in profile and not profile[dimension][0] <= value <= profile[dimension][1]:
            return False
    return ratio(w, h) in {ratio(*pair) for pair in profile["ratios"]}


def check_group(profile, dimensions):
    low, high = profile["count"]
    require(low <= len(dimensions) <= high, f"expected {low}–{high} screenshots per set")
    require(all(allowed_size(profile, w, h) for w, h in dimensions), "set contains invalid dimensions")
    actual = {ratio(w, h) for w, h in dimensions}
    for options in profile.get("coverage", []):
        require(any(ratio(*option) in actual for option in options), f"missing display ratio from {options}")


def probe(path):
    return json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)))


def stream_hash(path, stream):
    return run("ffmpeg", "-v", "error", "-i", str(path), "-map", f"0:{stream}:0", "-c", "copy",
               "-f", "hash", "-hash", "sha256", "-").decode().strip()


def opaque_image(path, stream):
    codec = stream["codec_name"]
    if codec == "png":
        data = path.read_bytes()
        if len(data) < 33 or data[25] in (4, 6):
            return False
        offset = 8
        while offset + 12 <= len(data):
            size = int.from_bytes(data[offset:offset + 4], "big")
            kind = data[offset + 4:offset + 8]
            if kind == b"tRNS":
                return False
            if kind == b"IDAT":
                return True
            offset += size + 12
        return False
    return codec == "mjpeg"


def check_video(meta, profile, row, path):
    streams = meta["streams"]
    video, = [s for s in streams if s["codec_type"] == "video"]
    audio, = [s for s in streams if s["codec_type"] == "audio"]
    require(allowed_size(profile, video["width"], video["height"]), "video dimensions outside profile")
    video_duration = float(video["duration"])
    audio_duration = float(audio["duration"])
    fps = Fraction(video["avg_frame_rate"])
    lower, upper = profile["duration"]
    require(video_duration >= lower and (upper is None or video_duration <= upper), "video duration outside profile")
    require(video["codec_name"] == "h264" and video["pix_fmt"] == "yuv420p", "expected H.264 yuv420p")
    require(video["field_order"] == "progressive" and fps > 0, "expected progressive video")
    require(audio["codec_name"] == "aac" and audio["channels"] == 2, "expected AAC stereo")
    require(audio["sample_rate"] in ("44100", "48000"), "unexpected sample rate")
    require(abs(video_duration - audio_duration) <= 0.06, "audio and picture durations disagree")
    if profile.get("apple"):
        require(fps <= 30 and video["level"] <= 40 and path.stat().st_size <= 500_000_000, "Apple preview encoding limits exceeded")
    if "frames" in row:
        require(int(video["nb_frames"]) == row["frames"], "frame count differs from plan")
    return round(video_duration, 6), str(fps)


def verify(root, plan):
    groups, report, errors, seen = {}, [], [], set()
    require(plan.get("version") == 1 and plan.get("assets"), "expected a nonempty version 1 manifest")
    for row in plan["assets"]:
        try:
            path = resolve_file(root, row["file"])
            require(path.resolve() not in seen, "duplicate output file")
            seen.add(path.resolve())
            key = row["profile"]
            meta = probe(path)
            stream = next(s for s in meta["streams"] if s["codec_type"] == "video")
            dimensions = stream["width"], stream["height"]
            result = {"file": row["file"], "profile": key, "width": dimensions[0], "height": dimensions[1]}
            if key in CONTRACTS["image_profiles"]:
                profile = CONTRACTS["image_profiles"][key]
                require(path.suffix.lower() in (".png", ".jpg", ".jpeg"), "expected PNG or JPEG extension")
                require(opaque_image(path, stream), "expected opaque PNG or JPEG")
                require(not profile.get("png_only") or stream["codec_name"] == "png", "expected PNG")
                require(path.stat().st_size <= profile.get("max_bytes", sys.maxsize), "image exceeds byte limit")
                groups.setdefault((key, row["set"]), []).append(dimensions)
            else:
                result["duration"], result["fps"] = check_video(meta, CONTRACTS["video_profiles"][key], row, path)
                for name, stream_id in (("same_audio_as", "a"), ("same_video_as", "v")):
                    if name in row:
                        original = resolve_file(root, row[name])
                        require(stream_hash(path, stream_id) == stream_hash(original, stream_id), f"{name} differs")
            run("ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-")
            result["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            report.append(result)
        except (KeyError, ValueError, StopIteration, OSError, subprocess.CalledProcessError) as exc:
            errors.append(f"{row.get('file', '?')}: {exc}")
    for (key, group), dims in groups.items():
        try:
            check_group(CONTRACTS["image_profiles"][key], dims)
        except ValueError as exc:
            errors.append(f"{key}/{group}: {exc}")
    return report, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doctor", action="store_true")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    for executable in ("ffmpeg", "ffprobe"):
        if shutil.which(executable) is None:
            parser.exit(1, f"Missing {executable}\n")
    if args.doctor:
        for executable in ("ffmpeg", "ffprobe"):
            print(run(executable, "-version").decode().splitlines()[0])
        return
    if args.manifest is None:
        parser.error("--manifest is required")
    try:
        plan = json.loads(args.manifest.read_text(encoding="utf-8"))
        results, errors = verify(args.root.resolve(), plan)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")
    if args.report:
        args.report.write_text(json.dumps({"assets": results, "errors": errors}, indent=2) + "\n", encoding="utf-8")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print(f"Verified {len(results)} files. Store acceptance and visual review are separate.")


if __name__ == "__main__":
    main()
