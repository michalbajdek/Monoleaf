# Quickstart Validation: Polski język interfejsu

Use this guide after implementing the plan on the intended firmware branch. The interfaces and expected values are defined in [contracts/localization.md](contracts/localization.md); state and plural rules are in [data-model.md](data-model.md).

## Prerequisites

1. Select the firmware branch explicitly; do not implement on the installer-oriented `main` overlay:

   ```bash
   git switch feat/core-localization
   ```

2. Confirm the expected baseline before applying the implementation:

   ```bash
   git rev-parse --short HEAD
   git status --short
   ```

   The planning baseline is `2ad5ce7`; if it has advanced, review the localization hooks and tests on the new revision.
3. Use Python 3 for host tests. Use the repository's existing CI environment for the complete font/firmware build: ESP-IDF 6.1, Cloud Zao v2.0.93 at `72f5531fdd5e9a30fecb3559c438a1bcbcf5b03d`, and profile `470-global`.
4. For device qualification, use a Metalio E-Ink 4 Plus international `470-global` with a charged battery, test books, and a known recoverable installation. Record firmware commit, device revision, SD card, font, settings, and test conditions as required by `docs/STABILITY.md`.

## 1. Focused host validation

Run:

```bash
python3 tools/test_core_153.py
python3 tools/test_settings_layout.py
python3 tools/test_minimal_layout.py
```

Expected outcomes:

- Existing unrelated regression assertions still pass.
- Exactly `en-US` and `pl-PL` normalize successfully; null, empty, malformed, and unsupported codes select English.
- Every Polish ID is known and unique; missing/empty entries fall back individually to English; switching away and back does not retain stale text.
- Dynamic format signatures match English, and executable plural cases produce `1 książka`, `2 książki`, `5 książek`, including teen and compound-number boundaries.
- Language selection is wired to persistence and UI-thread refresh; reader/page-turn paths do not acquire translation or NVS work.
- Settings structure checks accept Languages in System and reject duplicate placement in Preferences.

## 2. Full automated validation

Run every command in the `preflight` job of `.github/workflows/build.yml`, then run the existing build job for `feat/core-localization` (or trigger that branch's GitHub Actions workflow after the user publishes it).

Expected outcomes:

- All host and artifact tests pass.
- The font build explicitly confirms all 18 Polish diacritic characters and stays within the existing font partition budget.
- The complete `470-global` firmware builds with ESP-IDF 6.1 and produces the usual artifacts without changes to partition or resource formats.
- No stable-release claim is made from host tests or a successful build alone.

## 3. Device: selection and persistence

Starting with English and no saved valid selection:

1. Open **Settings → System → Languages**. Confirm exactly English and Polski, with English selected.
2. Select Polski. Confirm Polski is selected immediately and visible labels use Polish; open Home, Library, Import, Settings, reader controls, dialogs, and status/error screens.
3. Return to English, then repeat the cycle until English → Polski → English has passed 10 times. Check for stale labels each time.
4. For each language, select it and perform 10 ordinary restarts and 10 sleep/wake cycles. The selected row and interface must retain that language each time.
5. Validate absent, empty, unsupported, and corrupt stored values with the host fixtures. On device, confirm that the English-default startup path still permits both choices.

Expected result: all selection and persistence scenarios meet SC-001, SC-003, and SC-005 without reboot-required application.

## 4. Device: Polish text, dynamic values, and layout

1. With Polski active, inspect every in-scope area from FR-006 and the longest labels in menus, buttons, sheets, and dialogs.
2. Display the sample `ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ` in navigation/settings, a button, a dialog, and continuous text. Confirm every glyph is recognizable.
3. Exercise book-count outputs for 1, 2, and 5 on an applicable screen; use host tests for the complete boundary matrix. Confirm all other dynamic messages retain their numbers, names, versions, paths, and meanings.
4. Temporarily exercise a missing Polish entry through a test fixture/build, then confirm only that entry is English. Restore the complete catalog afterward.
5. Check portrait E-Ink rendering at the supported native size for overlap, uncontrolled truncation, and covered controls.

Expected result: SC-002 and SC-004 pass, with every intentional fallback recorded and no unreadable layout.

## 5. Device: reading regression

1. Open an EPUB, note the book and page, and change several typography options before returning to the book.
2. Open Settings, switch language, and return to the book. Confirm the same page, typography, metadata, and progress.
3. Turn pages forward and backward, leave and reopen the book, and repeat in the other language. Complete 10 language-change/return cycles.
4. Run the applicable reading, sleep/wake, RAM, and display checks from `docs/STABILITY.md`; investigate any reset with serial logs.

Expected result: SC-006 passes; opening books, page turns, progress restoration, typography, sleep, and wake show no localization regression.

## Completion evidence

Record host commands and results, CI build URL/results, firmware commit, device details, 10-cycle counts, inspected screens, fallback fixture result, reading-position result, and photographs where useful. Keep hardware qualification explicitly pending until those results exist.
