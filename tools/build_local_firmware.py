#!/usr/bin/env python3
"""Build and validate a local 470-global Full BIN with ESP-IDF 6.1."""

import argparse
import filecmp
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

from atelier_build_version import build_version
from validate_release import validate


ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT, capture=False):
    result = subprocess.run(
        args, cwd=cwd, check=True, text=True, encoding="utf-8",
        stdout=subprocess.PIPE if capture else None,
    )
    return result.stdout.strip() if capture else None


def python(script, *args, cwd=ROOT, capture=False):
    return run(sys.executable, script, *args, cwd=cwd, capture=capture)


def upstream_tree(path, url, commit):
    if not (path / ".git").is_dir():
        path.mkdir()
        run("git", "init", "-q", cwd=path)
    if not (path / "CMakeLists.txt").is_file():
        run("git", "fetch", "--quiet", "--depth", "1", url, commit, cwd=path)
        run("git", "checkout", "--quiet", "--detach", "FETCH_HEAD", cwd=path)
    if run("git", "rev-parse", "HEAD", cwd=path, capture=True) != commit:
        raise ValueError(f"{path} has a different upstream revision. Select a fresh work directory.")


def copy_if_changed(source, target):
    if not target.is_file() or not filecmp.cmp(source, target, shallow=False):
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def overlay_firmware(firmware, work, version):
    overlay = ROOT / "overlay"
    files = sorted(path.relative_to(overlay) for path in overlay.rglob("*") if path.is_file())
    manifest = work / "overlay-files.txt"
    paths = {path.as_posix() for path in files}
    if manifest.exists() and set(manifest.read_text(encoding="utf-8").splitlines()) - paths:
        raise ValueError("Overlay files were removed. Select a fresh work directory.")
    manifest.write_text("\n".join(sorted(paths)) + "\n", encoding="utf-8")

    fonts = Path("main/assets/fonts/font.fontpack")
    for path in files:
        if path != fonts:
            copy_if_changed(overlay / path, firmware / path)

    with tempfile.TemporaryDirectory(dir=work) as temporary:
        pack = Path(temporary) / "font.fontpack"
        python(ROOT / "tools/build_atelier_fonts.py", "--base", overlay / fonts,
               "--fonts", ROOT / "fonts/atelier", "--output", pack)
        copy_if_changed(pack, firmware / fonts)

    cmake = firmware / "CMakeLists.txt"
    original = cmake.read_text(encoding="utf-8")
    updated, count = re.subn(r'set\(PROJECT_VER "[^"]+"\)', f'set(PROJECT_VER "{version}")', original)
    if count != 1:
        raise ValueError("Expected one PROJECT_VER in the upstream CMakeLists.txt.")
    if updated != original:
        cmake.write_text(updated, encoding="utf-8", newline="\n")


def windows_ninja_rules(build):
    # Windows' process command-line limit applies to GCC too. Keep long flag
    # lists in response files for these two targets only.
    rules = build / "CMakeFiles/rules.ninja"
    original = rules.read_text(encoding="utf-8")
    compilers = re.compile(
        r"(^rule (?:ASM|C|CXX)_COMPILER__(?:__idf_main|Metalio-E-Ink4-Plus\.2eelf)_unscanned_\n)"
        r"([^\n].*?)(?=\n\n|\Z)", re.M | re.S,
    )

    def response_file(match):
        header, body = match.groups()
        if "rspfile_content =" in body:
            return match[0]
        flags = "$DEFINES $INCLUDES $FLAGS"
        if flags not in body:
            raise ValueError(f"Unexpected Ninja compiler rule: {header.strip()}")
        body = body.replace("command = ccache ", "command = ", 1)
        body = body.replace(flags, '@"$out.rsp"', 1)
        return f"{header}{body}\n  rspfile = $out.rsp\n  rspfile_content = {flags}"

    updated, compiler_count = compilers.subn(response_file, original)
    # A single LTO job avoids handing Windows paths to Make's POSIX shell.
    linker = re.compile(r"(^rule CXX_EXECUTABLE_LINKER__Metalio-E-Ink4-Plus\.2eelf_\n  command = .*)", re.M)
    updated, linker_count = linker.subn(
        lambda match: match[0].replace("$LINK_FLAGS @$RSP_FILE", "$LINK_FLAGS -flto=1 @$RSP_FILE", 1),
        updated,
    )
    if compiler_count != 4 or linker_count != 1:
        raise ValueError("The generated Ninja rules do not match the ESP-IDF 6.1 build.")
    if updated != original:
        rules.write_text(updated, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-dir", type=Path, default=ROOT / "build/local-470-global",
                        help="dedicated directory for the upstream checkout and output")
    args = parser.parse_args()
    idf_path = os.environ.get("IDF_PATH")
    if not idf_path:
        parser.error("Activate the ESP-IDF 6.1 environment first.")
    idf_version = python(Path(idf_path) / "tools/idf.py", "--version", capture=True)
    if not re.search(r"^ESP-IDF v6\.1(?:\.0)?(?:-dirty)?$", idf_version, re.M):
        parser.error(f"ESP-IDF 6.1.0 is required, got {idf_version!r}.")

    workflow = yaml.safe_load((ROOT / ".github/workflows/build.yml").read_text(encoding="utf-8"))
    settings = workflow["env"]
    profile = settings["PROFILE"]
    if profile != "470-global":
        raise ValueError(f"Unsupported build profile: {profile}")
    version = build_version((ROOT / "VERSION").read_text(encoding="utf-8").strip())
    revision = run("git", "rev-parse", "--short", "HEAD", capture=True)
    if run("git", "status", "--porcelain", "--untracked-files=no", capture=True):
        revision += "-dirty"

    work = args.work_dir.resolve()
    work.mkdir(parents=True, exist_ok=True)
    firmware = work / "upstream"
    upstream_tree(firmware, settings["UPSTREAM_REPO"], settings["UPSTREAM_COMMIT"])
    overlay_firmware(firmware, work, version)

    build = firmware / "build" / profile
    board_tool = firmware / "tools/firmware/build_board.py"
    python(board_tool, profile, "reconfigure", cwd=firmware)
    python(firmware / "tools/checks/check_dependencies.py", "--root", firmware,
           "--compile-commands", build / "compile_commands.json", cwd=firmware)
    if os.name == "nt":
        windows_ninja_rules(build)
    python(board_tool, profile, cwd=firmware)

    out = work / "out"
    out.mkdir(exist_ok=True)
    image = out / f"monoleaf-full-{revision}.bin"
    with tempfile.TemporaryDirectory(dir=out) as temporary:
        merged = Path(temporary) / image.name
        python("-m", "esptool", "--chip", "esp32s31", "merge-bin", "-o", merged, "@flash_args", cwd=build)
        full = merged.read_bytes()
        app = (build / "Metalio-E-Ink4-Plus.bin").read_bytes()
        validate(full, app, version)
        merged.replace(image)
    print(f"Validated Full BIN: {image}")
    print(f"SHA-256: {hashlib.sha256(full).hexdigest()}")


if __name__ == "__main__":
    main()
