#!/usr/bin/env python3
"""Linux/GitHub Actions builder for the sa_modern Android ARM64 APK.

This script fetches the public engine/dependencies, applies the repository patch stack,
configures native/sa with the Android NDK, and packages android_sa into a debug APK.
It does not download or bundle GTA game data.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SDK = Path(os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME", ""))
NDK_VERSION = "28.2.13676358"
BUILD_TOOLS_VERSION = "36.0.0"
MIN_API = 26
TARGET_API = 36
ABI = "arm64-v8a"


def run(*args: object, cwd: Path | None = None, env: dict[str, str] | None = None,
        capture: bool = False) -> str:
    cmd = [str(a) for a in args]
    print("+", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, cwd=cwd, env=env, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None,
                            stderr=subprocess.STDOUT if capture else None)
    return result.stdout or "" if capture else ""


def ensure_empty(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.parent.mkdir(parents=True, exist_ok=True)


def clone_repo(url: str, destination: Path, *, branch: str | None = None,
               commit: str | None = None) -> None:
    ensure_empty(destination)
    if branch:
        run("git", "clone", "--depth", "1", "--branch", branch, url, destination)
    else:
        run("git", "clone", "--filter=blob:none", url, destination)
    if commit:
        run("git", "fetch", "--depth", "1", "origin", commit, cwd=destination)
        run("git", "checkout", "--detach", "FETCH_HEAD", cwd=destination)


def fetch_sources() -> tuple[Path, Path, Path]:
    upstream = ROOT / "upstream"
    sa = upstream / "sa_modern"
    sdl = upstream / "SDL2"
    openal = upstream / "openal-soft"
    clone_repo("https://github.com/Almamu/sa_modern.git", sa, commit="c529eb8dd5359a9b8cc37e512fc392ffc7ebf9f2")
    clone_repo("https://github.com/libsdl-org/SDL.git", sdl, branch="SDL2")
    clone_repo("https://github.com/kcat/openal-soft.git", openal, branch="1.24.3")
    return sa, sdl, openal


def apply_patch_stack(sa: Path) -> list[str]:
    """Apply only the four Android-port patches; Rainbomizer is a source overlay."""
    patch_dir = ROOT / "patches/sa_modern"
    patches = sorted(patch_dir.glob("[0-9][0-9][0-9][0-9]-*.patch"))
    required = [f"{i:04d}" for i in range(1, 5)]
    found = [p.name[:4] for p in patches]
    missing = [n for n in required if n not in found]
    if missing:
        raise RuntimeError("Android patch stack incomplete; missing: " + ", ".join(missing))
    if len(patches) != 4:
        raise RuntimeError(f"Expected exactly four Android-port patches, found {len(patches)}")
    applied: list[str] = []
    for patch in patches:
        run("git", "apply", "--check", str(patch), cwd=sa)
        run("git", "apply", str(patch), cwd=sa)
        applied.append(patch.name)
    return applied


def apply_rainbomizer_overlay(sa: Path) -> list[str]:
    """Install complete maintained source files without unified-diff patching."""
    installer = ROOT / "scripts/install_rainbomizer_overlay.py"
    run(sys.executable, installer, sa)
    overlay = ROOT / "overlays/sa_modern"
    return sorted(p.relative_to(overlay).as_posix() for p in overlay.rglob("*") if p.is_file())


def prepare_vendored_ogg_vorbis(sa: Path) -> Path:
    """Expose sa_modern's vendored Ogg/Vorbis sources in the layout native/sa expects."""
    cache = ROOT / ".build/conan-compat"
    ogg_src = sa / "thirdparty/libogg-1.3.6"
    vorbis_src = sa / "thirdparty/libvorbis-1.3.7"
    if not (ogg_src / "src/bitwise.c").is_file():
        raise FileNotFoundError(f"Missing vendored libogg source: {ogg_src}")
    if not (vorbis_src / "lib/vorbisfile.c").is_file():
        raise FileNotFoundError(f"Missing vendored libvorbis source: {vorbis_src}")
    ogg_package = cache / "ogg-rainbomizer"
    vorbis_package = cache / "vorbis-rainbomizer"
    ensure_empty(ogg_package)
    ensure_empty(vorbis_package)
    (ogg_package / "s/src").mkdir(parents=True)
    (ogg_package / "b/ogg-rainbomizer/p/include").mkdir(parents=True)
    (vorbis_package / "s/src").mkdir(parents=True)
    shutil.copytree(ogg_src, ogg_package / "s/src", dirs_exist_ok=True)
    shutil.copytree(ogg_src / "include", ogg_package / "b/ogg-rainbomizer/p/include", dirs_exist_ok=True)
    # libogg normally generates this platform header during its own build.
    # The Android wrapper compiles the vendored C sources directly.
    generated_ogg_header = ogg_package / "b/ogg-rainbomizer/p/include/ogg/config_types.h"
    generated_ogg_header.write_text(
        "#pragma once\n#include <stdint.h>\n"
        "typedef int16_t ogg_int16_t;\n"
        "typedef uint16_t ogg_uint16_t;\n"
        "typedef int32_t ogg_int32_t;\n"
        "typedef uint32_t ogg_uint32_t;\n"
        "typedef int64_t ogg_int64_t;\n"
        "typedef uint64_t ogg_uint64_t;\n",
        encoding="ascii")
    shutil.copytree(vorbis_src, vorbis_package / "s/src", dirs_exist_ok=True)
    return cache


def configure_and_build(sa: Path, sdl: Path, openal: Path, conan_compat: Path) -> Path:
    if not SDK.is_dir():
        raise RuntimeError("ANDROID_HOME / ANDROID_SDK_ROOT does not point to the Android SDK")
    ndk = SDK / "ndk" / NDK_VERSION
    toolchain = ndk / "build/cmake/android.toolchain.cmake"
    if not toolchain.is_file():
        raise FileNotFoundError(f"Android NDK toolchain not found: {toolchain}")
    build = ROOT / ".build/sa-android"
    build.mkdir(parents=True, exist_ok=True)
    cmake = shutil.which("cmake")
    ninja = shutil.which("ninja")
    if not cmake or not ninja:
        raise RuntimeError("cmake and ninja must be installed on the runner")
    configure = [
        cmake, "-S", ROOT / "native/sa", "-B", build, "-G", "Ninja",
        f"-DCMAKE_MAKE_PROGRAM={ninja}", f"-DCMAKE_TOOLCHAIN_FILE={toolchain}",
        f"-DANDROID_ABI={ABI}", f"-DANDROID_PLATFORM=android-{MIN_API}",
        "-DANDROID_STL=c++_shared", "-DCMAKE_BUILD_TYPE=RelWithDebInfo",
        f"-DSA_MODERN={sa}", f"-DSDL2_SRC={sdl}", f"-DOPENAL_SRC={openal}",
        f"-DRESA_CONAN={conan_compat}",
        "-DCMAKE_C_COMPILER_LAUNCHER=ccache",
        "-DCMAKE_CXX_COMPILER_LAUNCHER=ccache",
        "-DCMAKE_POSITION_INDEPENDENT_CODE=ON",
        "-DCMAKE_SHARED_LINKER_FLAGS=-Wl,-z,max-page-size=16384",
        "-DCMAKE_EXE_LINKER_FLAGS=-Wl,-z,max-page-size=16384",
    ]
    run(*configure)
    log = build / "ninja.log.txt"
    cmd = [ninja, "-C", str(build), "-k", "0", "-j2", "resa_sa"]
    print("+", " ".join(cmd), flush=True)
    with log.open("w", encoding="utf-8", errors="replace") as f:
        proc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, text=True)
    if proc.returncode:
        tail = log.read_text(encoding="utf-8", errors="replace")[-16000:]
        (build / "fallos.json").write_text(json.dumps({"exit_code": proc.returncode, "log_tail": tail},
                                                        ensure_ascii=False, indent=2), encoding="utf-8")
        raise subprocess.CalledProcessError(proc.returncode, cmd)
    if shutil.which("ccache"):
        run("ccache", "-s")
    return build


def locate_tools() -> dict[str, Path]:
    bt = SDK / "build-tools" / BUILD_TOOLS_VERSION
    ndk = SDK / "ndk" / NDK_VERSION / "toolchains/llvm/prebuilt/linux-x86_64"
    jdk = Path(os.environ.get("JAVA_HOME", ""))
    if not jdk.is_dir():
        raise RuntimeError("JAVA_HOME is not set by setup-java")
    tools = {
        "aapt2": bt / "aapt2", "zipalign": bt / "zipalign",
        "apksigner": bt / "lib/apksigner.jar", "d8": bt / "lib/d8.jar",
        "javac": jdk / "bin/javac", "java": jdk / "bin/java", "keytool": jdk / "bin/keytool",
        "strip": ndk / "bin/llvm-strip", "readelf": ndk / "bin/llvm-readelf",
        "android_jar": SDK / "platforms" / f"android-{TARGET_API}" / "android.jar",
        "libcxx": ndk / "sysroot/usr/lib/aarch64-linux-android/libc++_shared.so",
    }
    for name, path in tools.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing Android build tool {name}: {path}")
    return tools


def find_library(build: Path, name: str) -> Path:
    matches = sorted(build.rglob(name), key=lambda p: p.stat().st_mtime, reverse=True)
    if not matches:
        raise FileNotFoundError(f"Build did not produce {name} under {build}")
    return matches[0]


def check_elf_alignment(readelf: Path, library: Path) -> list[int]:
    header = run(readelf, "-h", library, capture=True)
    if "AArch64" not in header:
        raise ValueError(f"{library.name} is not AArch64")
    program_headers = run(readelf, "-Wl", library, capture=True)
    alignments = []
    for line in program_headers.splitlines():
        parts = line.split()
        if parts and parts[0] == "LOAD":
            alignments.append(int(parts[-1], 16))
    if not alignments or min(alignments) < 16384:
        raise ValueError(f"{library.name} is not 16 KiB page aligned: {alignments}")
    return alignments


def append_zip(z: zipfile.ZipFile, name: str, data: bytes, compression: int) -> None:
    info = zipfile.ZipInfo(name)
    info.compress_type = compression
    z.writestr(info, data)


def package_apk(build: Path, patch_names: list[str]) -> Path:
    tools = locate_tools()
    java_root = ROOT / "android_sa"
    sdl_java = ROOT / "upstream/SDL2/android-project/app/src/main/java"
    work = ROOT / ".build/android-sa-ci"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    classes = work / "classes"
    classes.mkdir()
    dex = work / "dex"
    dex.mkdir()
    sources = sorted((java_root / "src").rglob("*.java")) + sorted(sdl_java.rglob("*.java"))
    if not sources:
        raise FileNotFoundError("No Java sources found in android_sa or SDL2 Android project")
    run(tools["javac"], "--release", "8", "-Xlint:-options", "-nowarn", "-encoding", "UTF-8",
        "-classpath", tools["android_jar"], "-d", classes, *sources)
    classes_jar = work / "classes.jar"
    with zipfile.ZipFile(classes_jar, "w") as z:
        for file in sorted(classes.rglob("*.class")):
            append_zip(z, file.relative_to(classes).as_posix(), file.read_bytes(), zipfile.ZIP_DEFLATED)
    run(tools["java"], "-cp", tools["d8"], "com.android.tools.r8.D8", "--min-api", MIN_API,
        "--lib", tools["android_jar"], "--output", dex, classes_jar)
    dex_files = sorted(dex.glob("classes*.dex"))
    if not dex_files:
        raise RuntimeError("D8 did not produce classes.dex")

    main_so = find_library(build, "libmain.so")
    sdl_so = find_library(build, "libSDL2.so")
    libraries = [("libmain.so", main_so), ("libSDL2.so", sdl_so), ("libc++_shared.so", tools["libcxx"])]
    elf_report = {}
    stripped = []
    for name, source in libraries:
        if name != "libc++_shared.so":
            elf_report[name] = check_elf_alignment(tools["readelf"], source)
        target = work / name
        run(tools["strip"], "--strip-debug", "-o", target, source)
        stripped.append((f"lib/{ABI}/{name}", target))

    raw, aligned = work / "raw.apk", work / "aligned.apk"
    resources_zip = work / "resources.zip"
    res_dir = java_root / "res"
    run(tools["aapt2"], "compile", "--dir", res_dir, "-o", resources_zip)
    run(tools["aapt2"], "link", "-I", tools["android_jar"], "--manifest", java_root / "AndroidManifest.xml",
        "--debug-mode", "--min-sdk-version", MIN_API, "--target-sdk-version", TARGET_API,
        "-o", raw, resources_zip)
    with zipfile.ZipFile(raw, "a") as z:
        for file in dex_files:
            append_zip(z, file.name, file.read_bytes(), zipfile.ZIP_DEFLATED)
        for name, file in stripped:
            append_zip(z, name, file.read_bytes(), zipfile.ZIP_STORED)
        controls = ROOT / "assets/controls"
        runtime_files = [controls / "controls_manifest.json", *sorted((controls / "layouts").glob("*.json")),
                         *sorted((controls / "themes").glob("*.json")), *sorted((controls / "png/256").glob("*.png"))]
        for file in runtime_files:
            if file.is_file():
                suffix = zipfile.ZIP_STORED if file.suffix.lower() == ".png" else zipfile.ZIP_DEFLATED
                append_zip(z, "assets/controls/" + file.relative_to(controls).as_posix(), file.read_bytes(), suffix)

    run(tools["zipalign"], "-f", "-P", "16", "4", raw, aligned)
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    keystore = work / "debug.keystore"
    run(tools["keytool"], "-genkeypair", "-storetype", "PKCS12", "-keystore", keystore,
        "-storepass", "android", "-keypass", "android", "-alias", "androiddebugkey",
        "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
        "-dname", "CN=Android Debug,O=Android,C=US")
    apk = dist / "reSA-sa-arm64-debug.apk"
    run(tools["java"], "-jar", tools["apksigner"], "sign", "--ks", keystore, "--ks-pass", "pass:android",
        "--v4-signing-enabled", "false", "--out", apk, aligned)
    run(tools["java"], "-jar", tools["apksigner"], "verify", "--verbose", apk)
    run(tools["zipalign"], "-c", "-P", "16", "4", apk)

    report = {
        "application": "reSA Android Evolved + Rainbomizer patches",
        "abi": ABI, "min_api": MIN_API, "target_api": TARGET_API,
        "ndk": NDK_VERSION, "build_tools": BUILD_TOOLS_VERSION,
        "patches": patch_names,
        "apk": apk.name, "size_bytes": apk.stat().st_size,
        "sha256": hashlib.sha256(apk.read_bytes()).hexdigest(),
        "elf_load_alignments": elf_report,
        "contains_game_data": False,
        "note": "Debug-signed build. User must import legally owned GTA San Andreas game data separately.",
    }
    (dist / "build-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (dist / "SHA256SUMS.txt").write_text(f"{report['sha256']}  {apk.name}\n", encoding="ascii")
    return apk


def main() -> int:
    if not SDK.is_dir():
        raise RuntimeError("ANDROID_HOME or ANDROID_SDK_ROOT is not set")
    sa, sdl, openal = fetch_sources()
    patch_names = apply_patch_stack(sa)
    overlay_names = apply_rainbomizer_overlay(sa)
    patch_names += [f"overlay:{name}" for name in overlay_names]
    conan_compat = prepare_vendored_ogg_vorbis(sa)
    build = configure_and_build(sa, sdl, openal, conan_compat)
    apk = package_apk(build, patch_names)
    print(f"\nAPK created: {apk} ({apk.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        raise
