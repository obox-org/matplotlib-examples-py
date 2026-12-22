#!/usr/bin/env python3
import argparse
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TARGET_MAP = {
    "win32-x64": ("x86_64-pc-windows-msvc", "index.dll", "index.pyd", "python314t", False),
    "win32-arm64": ("aarch64-pc-windows-msvc", "index.dll", "index.pyd", "python314t", False),
    "darwin-x64": ("x86_64-apple-darwin", "libindex.dylib", "index.so", "python3.14t", True),
    "darwin-arm64": ("aarch64-apple-darwin", "libindex.dylib", "index.so", "python3.14t", True),
    "linux-x64": ("x86_64-unknown-linux-gnu", "libindex.so", "index.so", "python3.14t", True),
    "linux-arm64": ("aarch64-unknown-linux-gnu", "libindex.so", "index.so", "python3.14t", True),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, choices=sorted(TARGET_MAP.keys()))
    parser.add_argument("--rust-target", default="")
    args = parser.parse_args()

    default_rust_target, built_name, out_name, lib_name, suppress_link = TARGET_MAP[args.target]
    rust_target = args.rust_target or default_rust_target

    cfg_dir = ROOT / "target"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = cfg_dir / f"pyo3-config-{rust_target}.txt"
    cfg_path.write_text(
        "\n".join(
            [
                "implementation=CPython",
                "version=3.14",
                "shared=true",
                "abi3=false",
                f"lib_name={lib_name}",
                "pointer_width=64",
                "build_flags=Py_GIL_DISABLED",
                f"suppress_build_script_link_lines={'true' if suppress_link else 'false'}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    env = dict(os.environ)
    env["PYO3_CONFIG_FILE"] = str(cfg_path)
    subprocess.run(
        ["cargo", "build", "--release", "--target", rust_target],
        cwd=ROOT,
        env=env,
        check=True,
    )

    built_path = ROOT / "target" / rust_target / "release" / built_name
    if not built_path.is_file():
        raise FileNotFoundError(f"Compiled binary not found: {built_path}")

    staged_bin = ROOT / out_name
    shutil.copy2(built_path, staged_bin)

    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    manifest["target"] = args.target
    manifest["main"] = out_name
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    out_dir = ROOT / "dist-oix"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{manifest['id']}-{manifest['version']}-{args.target}.oix"

    with zipfile.ZipFile(out_file, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("manifest.json", manifest_bytes)
        zf.write(staged_bin, out_name)
        for rel in ("index.html", "i18n/zh-CN.json", "i18n/en-US.json", "README.md"):
            p = ROOT / rel
            if p.is_file():
                zf.write(p, rel)

    staged_bin.unlink(missing_ok=True)
    print(f"Packed {out_file.name} ({out_file.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
