"""Validate the complete sequence, then encode it without invoking any renderer."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import wave

from frames import FRAMES, OUTPUT, ROOT, FPS, PATTERN, log, partial_path, revision, valid_png


def ffmpeg_path():
    if os.environ.get("FFMPEG_EXE"):
        candidate = Path(os.environ["FFMPEG_EXE"].strip('"'))
        if candidate.is_file():
            return str(candidate.resolve())
    else:
        for sub in ("ffmpeg.exe", "tools/ffmpeg.exe", "ffmpeg/bin/ffmpeg.exe"):
            if (ROOT / sub).is_file():
                return str(ROOT / sub)
        found = shutil.which("ffmpeg")
        if found:
            return found
    raise FileNotFoundError("Set FFMPEG_EXE to the full path of ffmpeg.exe.")


def encode(last, args):
    p = argparse.ArgumentParser(prog="encode.cmd")
    p.add_argument("mode", nargs="?", type=str.lower, choices=("mp4", "prores"), default="mp4")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--silent", action="store_true", help="Write a separate movie without music or ambience.")
    opt = p.parse_args(args)
    exe = ffmpeg_path()
    h264 = opt.mode == "mp4"
    base = "JLU-silent" if opt.silent else "JLU"
    target = OUTPUT / (base + (".mp4" if h264 else ".mov"))
    audio_in = []
    audio_out = ["-map", "0:v:0", "-an"]
    if not opt.silent:
        wav = ROOT / "assets" / "score.wav"
        if not wav.is_file():
            raise FileNotFoundError("Missing assets/score.wav. Restore the file or use --silent.")
        with wave.open(str(wav), "rb") as sound:
            if (sound.getframerate(), sound.getnchannels(), sound.getsampwidth()) != (48000, 2, 2):
                raise ValueError("Expected a 48 kHz stereo 16-bit PCM score.")
            if sound.getnframes() * FPS != last * 48000:
                raise ValueError("Score duration differs from scene length. Use --silent or restore the original project.")
            sound.setpos(sound.getnframes() - 1)
            if len(sound.readframes(1)) != 4:
                raise ValueError("Incomplete score.wav. Restore the file or use --silent.")
        audio_in = ["-i", str(wav)]
        audio_out = ["-map", "0:v:0", "-map", "1:a:0", "-ar", "48000"]
        audio_out += ["-c:a", "aac", "-b:a", "256k"] if h264 else ["-c:a", "pcm_s16le"]
        audio_out += ["-metadata", "comment=Piano: Alexander Holm, Salamander Grand Piano v3, "
                      "via https://github.com/Tonejs/audio/tree/master/salamander "
                      "CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ "
                      "Transposed, filtered and mixed with synthesized ambience."]
    if target.exists() and not opt.overwrite:
        raise FileExistsError(f"{target} exists. Use --overwrite to replace the previous movie.")
    revision(last)
    invalid = []
    log(f"Validating 1-{last} from {FRAMES} ...")
    for n in range(1, last + 1):
        f = FRAMES / (PATTERN % n)
        if not f.is_file() or not valid_png(f):
            invalid.append(n)
        if n % 100 == 0:
            log("Inspected", n, "of", last)
    if invalid:
        sample = ", ".join(map(str, invalid[:16]))
        raise RuntimeError(f"{len(invalid)} missing or invalid frame(s), starting at {sample}. "
                           "Run render.cmd all to complete the sequence.")
    tmp = partial_path(target)
    pix = "yuv420p" if h264 else "yuv422p10le"
    codec = (["-c:v", "libx264", "-preset", "slow", "-crf", "15", "-movflags", "+faststart"]
             if h264 else ["-c:v", "prores_ks", "-profile:v", "3", "-vendor", "apl0"])
    # The input contains display-referred RGB values. Use the HD matrix and
    # limited-range YUV output. The original PNGs remain the archival master.
    filters = "scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int"
    cmd = [exe, "-hide_banner", "-nostdin", "-loglevel", "warning", "-stats", "-xerror",
           "-n", "-f", "image2", "-framerate", str(FPS), "-start_number", "1",
           "-start_number_range", "1", "-i", PATTERN, *audio_in, *audio_out,
           "-t", f"{last / FPS:.9f}",
           "-vf", filters, "-pix_fmt", pix, "-color_range", "tv", "-colorspace", "bt709",
           "-color_primaries", "bt709", "-color_trc", "bt709", *codec, str(tmp)]
    log("Encoding", opt.mode, "using", exe)
    subprocess.run(cmd, cwd=FRAMES, check=True)
    if not tmp.is_file() or not tmp.stat().st_size:
        raise RuntimeError("FFmpeg returned no video file.")
    os.replace(tmp, target)
    log("Saved", target)
