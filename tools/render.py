"""Run with Blender's Python via render.cmd. No command defaults to check."""

import argparse
import os
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from frames import (BLEND, FRAMES, OUTPUT, TESTS, WIDTH, HEIGHT, FPS, PATTERN,
                    SAMPLES, THRESHOLD, log, partial_path, revision, valid_png)


def select_device(scene, requested):
    want, sep, index = requested.strip().upper().partition(":")
    order = ("OPTIX", "CUDA", "HIP", "ONEAPI")
    if want not in (*order, "AUTO", "CPU"):
        raise ValueError("Device must be AUTO, OPTIX, CUDA, HIP, ONEAPI or CPU.")
    if sep and (not index.isdecimal() or want in ("AUTO", "CPU")):
        raise ValueError("Use an explicit backend with one GPU index, e.g. OPTIX:0.")
    prefs = bpy.context.preferences.addons["cycles"].preferences
    available = {d[0] for d in prefs.get_device_types(bpy.context)}
    for backend in (order if want == "AUTO" else (want,)):
        if backend not in available:
            continue
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
            devices = [d for d in prefs.devices if d.type == backend]
            if not devices:
                continue
            log(backend, " / ".join(f"{i}: {g.name}" for i, g in enumerate(devices)))
            if sep and int(index) >= len(devices):
                raise ValueError(f"No device numbered {index} for {backend}.")
            selected = [devices[int(index)]] if sep else devices
            ids = {d.id for d in selected}
            for d in prefs.devices:
                d.use = (d.type == backend and d.id in ids)
            scene.cycles.device = "GPU"
            log("Active:", backend, ", ".join(d.name for d in selected))
            return
        except (TypeError, RuntimeError) as exc:
            if want != "AUTO":
                raise
            log("Skipping", backend, exc)
    if want not in ("AUTO", "CPU"):
        raise RuntimeError("Requested backend is unavailable. Update GPU drivers or use AUTO / CPU.")
    scene.cycles.device = "CPU"
    log("Active: CPU" + (" (no supported GPU detected)" if want == "AUTO" else ""))


def configure(s, device):
    r = s.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = WIDTH, HEIGHT, 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    r.fps, r.fps_base = FPS, 1.0
    r.use_border = r.use_crop_to_border = r.use_sequencer = False
    r.use_placeholder = r.film_transparent = r.use_multiview = False
    r.use_file_extension = r.use_overwrite = True
    r.use_persistent_data = os.environ.get("JLU_PERSISTENT", "1") != "0"
    image = r.image_settings
    image.file_format, image.color_mode, image.color_depth = "PNG", "RGB", "16"
    image.compression = 15
    s.frame_start = 1
    s.frame_step = 1
    c = s.cycles
    c.samples = SAMPLES
    c.use_adaptive_sampling = True
    c.adaptive_threshold = THRESHOLD
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    c.denoising_quality = "HIGH"
    c.denoising_use_gpu = False
    c.time_limit = 0
    for layer in s.view_layers:
        layer.samples = 0
    select_device(s, device)


def preflight(s):
    if not s.camera or s.camera.type != "CAMERA" or not any(v.use for v in s.view_layers):
        raise RuntimeError("No active camera or enabled view layer.")
    if not any(o.type == "MESH" and not o.hide_render for o in s.objects):
        raise RuntimeError("No renderable meshes found.")
    missing = []
    blocks = [im for im in bpy.data.images if im.source == "FILE"]
    blocks += [font for font in bpy.data.fonts if font.filepath != "<builtin>"]
    blocks += list(bpy.data.libraries)
    for block in blocks:
        if not block.filepath or getattr(block, "packed_file", None):
            continue
        path = bpy.path.abspath(block.filepath, library=block.library)
        if not os.path.isfile(path):
            missing.append(path)
    if missing:
        raise FileNotFoundError("Missing project assets:\n" + "\n".join(sorted(set(missing))))
    log("Blender", bpy.app.version_string, "|", s.name, "| camera", s.camera.name,
        "| objects", len(s.objects))
    log(f"Frames 1-{s.frame_end}, {s.frame_end / FPS:.2f} s at {FPS} fps | "
        f"{WIDTH}x{HEIGHT} RGB PNG 16-bit | Cycles {SAMPLES} samples, "
        f"threshold {THRESHOLD}, OIDN HIGH")
    log("View:", s.view_settings.view_transform, "| Output:", OUTPUT)
    parent = next((p for p in (OUTPUT, *OUTPUT.parents) if p.is_dir()), None)
    if not parent or not os.access(parent, os.W_OK) or (OUTPUT.exists() and not OUTPUT.is_dir()):
        raise RuntimeError("Set JLU_OUTPUT to a writable directory.")
    log(f"Disk free {shutil.disk_usage(parent).free / 2**30:.1f} GiB, "
        f"full sequence before PNG compression ~{WIDTH * HEIGHT * s.frame_end * 6 / 2**30:.1f} GiB.")


def generate(s, first, last, trial):
    directory = TESTS if trial else FRAMES
    directory.mkdir(parents=True, exist_ok=True)
    if not trial:
        revision(s.frame_end, record=True)
    skipped = 0
    for frame in range(first, last + 1):
        target = directory / (PATTERN % frame)
        if not trial and target.exists():
            if valid_png(target):
                skipped += 1
                if skipped % 24 == 0:
                    log("Validated existing frames:", skipped, "| through", frame)
                continue
            log("Incomplete or damaged PNG, replacing after successful render:", target)
        tmp = partial_path(target)
        log(f"Rendering frame {frame}/{last} to", target)
        s.frame_set(frame)
        s.render.filepath = str(tmp)
        status = bpy.ops.render.render(write_still=True, scene=s.name)
        if "FINISHED" not in status or not valid_png(tmp):
            raise RuntimeError(f"Frame {frame} did not complete. Check Blender output and disk space.")
        os.replace(tmp, target)
    log("Complete:", last - first + 1 - skipped, "written,", skipped, "verified and retained.")


def main(args):
    if not bpy.data.filepath or not BLEND.is_file() or not BLEND.samefile(bpy.data.filepath):
        raise RuntimeError("Open this folder's JLU.blend with render.cmd.")
    s = bpy.context.scene
    if s.frame_end < 1:
        raise ValueError("Invalid frame_end.")
    if args and args[0].lower() == "encode":
        from encode import encode
        return encode(s.frame_end, args[1:])
    p = argparse.ArgumentParser(prog="render.cmd")
    p.add_argument("command", nargs="?", default="check", type=str.lower,
                   choices=("check", "test", "all", "range"))
    p.add_argument("frames", nargs="*", type=int)
    p.add_argument("--device", default=os.environ.get("JLU_DEVICE", "AUTO"))
    opt = p.parse_args(args)
    n = {"check": 0, "test": 1, "all": 0, "range": 2}[opt.command]
    if len(opt.frames) != n:
        p.error(f"{opt.command} expects {n} frame number(s)")
    first = opt.frames[0] if n else 1
    last = opt.frames[-1] if n else s.frame_end
    if not 1 <= first <= last <= s.frame_end:
        p.error(f"Frames must be in ascending order within 1-{s.frame_end}.")
    configure(s, opt.device)
    preflight(s)
    if opt.command == "check":
        log("Check passed. No render requested.")
        return
    generate(s, first, last, opt.command == "test")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
