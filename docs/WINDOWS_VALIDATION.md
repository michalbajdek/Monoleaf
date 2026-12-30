# Windows validation checklist — Polish localization

Use this checklist on a Windows machine with the `feat/core-localization` checkout. Record the exact source revision with the test results.

## Current verified state

- macOS host preflight: all commands pass.
- Font build in `espressif/idf:v6.1`: passes; all 18 Polish letters are present in the checked source faces.
- ESP-IDF 6.1 `470-global` firmware build: passes.
- Application size: 4,798,608 bytes; smallest-slot headroom: 444,272 bytes.
- Release-image validation and SHA-256 verification: pass.
- Hardware selection, persistence, visual and reading qualification: pending.

The two former macOS host blockers are fixed in the working tree:

- `page_text_raster.cc` explicitly converts the bounded line coordinate to the destination `int`.
- `test_ui_speed.py` probes `-Wno-class-memaccess` before using it, preserving the flag on GCC and omitting it on Apple Clang.

## 1. Get the localization branch

Clone or check out `feat/core-localization`. The branch contains the localization sources, fonts and local build script.

Check that these files exist on Windows:

```text
overlay/main/assets/lang_config.h
overlay/main/assets/lang_plural.h
overlay/main/assets/locales/pl-PL.inc
overlay/main/business/reader/page_text_raster.cc
tools/test_ui_speed.py
specs/001-polish-localization/tasks.md
```

Do not switch branches during validation.

## 2. Required host tools

Install Python 3, Git for Windows with Git Bash, and MinGW-w64 providing `g++` for the host tests. The firmware build uses the compiler installed with ESP-IDF.

In Git Bash, verify:

```bash
python --version
g++ --version
sh --version
```

If `python` is unavailable but `py` works in PowerShell, use `py -3` for the Python commands below. The test scripts themselves invoke `g++`, so MinGW-w64 must be on `PATH` in the same shell.

## 3. Focused checks

Run from the repository root:

```bash
python tools/test_reader_regressions.py
python tools/test_core_153.py
python tools/test_settings_layout.py
python tools/test_minimal_layout.py
python tools/test_ui_speed.py
```

Expected result with a sanitizer-capable toolchain: every command exits with status 0. If MinGW reports missing `-lasan` or `-lubsan`, record that the affected test could not finish and run it in the Linux CI environment. In particular:

- `test_reader_regressions.py` gets past `page_text_raster.cc` and finishes all its scenarios.
- `test_ui_speed.py` compiles without an unknown `-Wno-class-memaccess` error.
- The localization test reports catalog/fallback, plural, refresh-wiring and Unicode bitmap checks as `PASS`.
- The settings test confirms Languages only in System and exactly English/Polski.
- The layout test completes the One book and Polish fixtures.

If `no FreeType headers here` appears, record it: that optional host-only real-font section did not run. It does not replace the successful Docker font build.

## 4. Complete host preflight

Run every command below. The loop continues after a failure and returns a failing final status if any command fails.

```bash
status=0
for test in \
  tools/test_library_groups.py \
  tools/test_reader_regressions.py \
  tools/test_external_move_and_shutdown.py \
  tools/test_atelier_binding.py \
  tools/test_compact_font_refresh.py \
  tools/test_display_quality.py \
  tools/test_quick_controls.py \
  tools/test_hyphenation.py \
  tools/test_minimal_layout.py \
  tools/test_reader_shortcuts.py \
  tools/test_opds_wiring.py \
  tools/test_audiobook_wiring.py \
  tools/test_font_fallback.py \
  tools/test_core_153.py \
  tools/test_kosync_reconnect.py \
  tools/test_image_resample.py \
  tools/test_image_dither.py \
  tools/test_gray8_white_push.py \
  tools/test_keyboard_text_entry.py \
  tools/test_home_cover_boot.py \
  tools/test_power_log_wifi.py \
  tools/test_trace_diagnostics.py \
  tools/test_wifi_scan_drop.py \
  tools/test_phase_overlap.py \
  tools/test_cover_boot_diag.py \
  tools/test_crisp_text.py \
  tools/test_sd_retry.py
do
  echo "=== $test ==="
  python "$test" || status=1
done
sh tools/run_opds_tests.sh || status=1
python -m unittest discover -s tools -p 'test_validate_release.py' -v || status=1
exit "$status"
```

Save the complete output. A failure message without its command and exit status is not sufficient evidence.

## 5. Local firmware build

The local build uses the same upstream revision and `470-global` profile as [the CI workflow](../.github/workflows/build.yml). Activate the ESP-IDF **6.1.0** environment for ESP32-S31 and make sure Git is available. In that environment, run from the repository root:

```powershell
python -m pip install freetype-py fonttools qoi-conv pillow numpy
python tools/build_local_firmware.py
```

The first build fetches the pinned Cloud Zao source and ESP-IDF components. The script generates the font pack, checks firmware include boundaries, builds and validates the merged image. On native Windows it puts long Ninja compiler commands into response files and runs LTO in one job. This avoids Windows command-length and shell path issues without modifying firmware sources or partition settings.

The result is `build/local-470-global/out/monoleaf-full-<commit>.bin`. The script prints its SHA-256. Use `--work-dir` to select a different dedicated build directory, for example when switching to a branch that removes overlay files. Keep the image and checksum together when sharing a test build.

For release qualification, run the CI preflight and its EPD phase simulation in the `espressif/idf:v6.1` container. Some native Windows GCC distributions lack ASan/UBSan, and the phase simulator requires POSIX support.

## 6. Hardware checks still required

Use a Metalio E-Ink 4 Plus international `470-global`, with a recoverable installation and a backed-up SD card. Record device revision, exact image SHA-256, SD card, test books, font/AA, refresh profile, brightness and Wi-Fi state.

Follow `specs/001-polish-localization/quickstart.md` and `docs/STABILITY.md`:

- 10 English → Polski → English cycles without restart; inspect active markers and stale labels each time.
- For each language, 10 restarts and 10 sleep/wake cycles.
- Inspect Home, Library, Import, Settings, reader controls, dialogs, standby and status/error messages.
- Check `ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ` in menus, buttons, dialogs and continuous text.
- Check book counts 1/2/5 on device and the complete boundary matrix on the host.
- Exercise one intentionally missing Polish entry and confirm that only it becomes English.
- Complete 10 language-change/reading-return cycles; verify page, typography, metadata and progress.
- Record forward/backward page turns, opening, RAM and display results required by `docs/STABILITY.md`.

For USB installation, BOOT is the physical **AI** button (GPIO61), not POWER. Enter download mode by pressing **POWER and AI together**, then connect the USB data cable. Use only a validated image and keep a known-good recovery image available.

## 7. Result template

```text
Windows version / CPU:
Python version:
g++ version:
Source revision and working-tree state:
Focused commands and exit statuses:
Full preflight result:
Optional build result and artifact hashes:
FreeType host section run or skipped:
Device revision and image SHA-256:
SD card / book / font / settings / Wi-Fi:
Language cycles passed / failed:
Restarts and sleep/wake passed per language:
Physical screens and diacritics inspected:
Reading-return cycles and page-turn results:
Defects, skipped checks and unresolved gaps:
```

Keep hardware qualification pending until all required results are recorded.
