# Implementation Plan: Polski język interfejsu

**Branch**: `001-polish-localization` | **Date**: 2026-12-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-polish-localization/spec.md`

**Implementation baseline**: `feat/core-localization` at `2ad5ce7` (Monoleaf 1.9.1), as directed by `TLUMACZENIA.md`. The planning workspace is on `main`; implementation must use the user-selected firmware branch and must not switch branches automatically.

## Summary

Add English and Polish interface selection under **Settings → System → Languages**, persist the normalized `en-US` or `pl-PL` code in the existing `ui/language` NVS setting, and apply a static sparse Polish catalog over a complete English base. Rebuild affected LVGL screens on the UI thread so a selection takes effect without restart and stale screens cannot restore the previous language. Move visible hardcoded interface text into translation keys, preserve dynamic values and printf argument order, and handle Polish book-count plurals with a bounded helper. Reuse the existing UI font format, adding explicit Polish coverage validation and real-device readability checks.

## Technical Context

**Language/Version**: C++17 firmware; Python 3 host regression tests and asset tooling

**Primary Dependencies**: ESP-IDF 6.1, LVGL, existing `Settings` NVS wrapper and `TaskExecutor`; existing Python `fontTools`/FreeType font-build toolchain in CI

**Storage**: NVS namespace `ui`, key `language`; static compiled translation tables in firmware flash

**Testing**: Existing Python host tests led by `tools/test_core_153.py`, settings/layout regression tests, full CI `preflight`, ESP-IDF `470-global` build, and manual Metalio hardware qualification

**Target Platform**: Metalio E-Ink 4 Plus international `470-global`, ESP32-S31, 684 × 1216 E-Ink; upstream Cloud Zao `72f5531fdd5e9a30fecb3559c438a1bcbcf5b03d` (v2.0.93)

**Project Type**: Firmware overlay on a pinned upstream C/C++ ESP-IDF project

**Performance Goals**: No translation lookup or language-generation work in the page-turn path; bounded static tables and one active-screen reconstruction per actual language change; preserve baseline reader navigation and resume behavior

**Constraints**: Offline operation; English fallback for every missing/empty translation; exactly two selectable languages; no new runtime dependency; no font/resource, partition, OTA, waveform, or upstream-pin changes; LVGL objects touched only from the UI thread; NVS writes remain asynchronous and bounded

**Scale/Scope**: All user-visible firmware strings in navigation, Home, Library/Import, Settings, reader sheets/dialogs, standby, and status/error messages; two language codes; 18 Polish diacritic characters; book-count forms for singular, paucal, and plural

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Reading First and Stability — PASS.** The design isolates selection-time work from pagination and page turns, preserves book content and reading state, and requires reader regression tests plus same-page hardware checks. Polish layout must remain legible on the supported panel.
- **II. Supported Hardware and Safe Updates — PASS.** The only target is `470-global`. No installer, image, partition, rollback, or update mechanism is changed. Hardware claims require evidence from the named device.
- **III. Evidence Before Release — PASS.** Catalog, fallback, plural, settings, and font-coverage checks join existing host preflight. CI must build the complete overlay, and `docs/STABILITY.md` hardware qualification remains required before stable promotion.
- **IV. User Control and Data Minimization — PASS.** One local language preference is stored in existing NVS. No network, account, analytics, book data, or identifier is introduced.
- **V. Simple, Traceable, and Open Maintenance — PASS.** The smallest design extends the current global string-slot mechanism with a sparse static catalog and existing persistence worker. No dependency, generated-format change, or licensing change is needed.

**Initial gate result:** PASS; no complexity exception is required.

## Project Structure

### Documentation (this feature)

```text
specs/001-polish-localization/
├── plan.md              # This file
├── research.md          # Phase 0 decisions
├── data-model.md        # Preference, catalog, and plural models
├── quickstart.md        # Host, build, and hardware validation guide
├── contracts/
│   └── localization.md  # UI, storage, catalog, formatting, and refresh contracts
└── tasks.md             # Later /skill:speckit-tasks output
```

### Source Code (implementation baseline)

```text
overlay/main/
├── assets/
│   ├── lang_home.cc                  # English base, active slots, normalization, persistence
│   ├── lang_plural.h                 # Pure book-count plural selection/formatting helper
│   └── locales/
│       └── pl-PL.inc                 # Sparse static Polish entries
├── ui/
│   ├── application_ui.cc             # UI-owned application/navigation integration
│   ├── home/                         # Home, navigation, Library, Import, dynamic summaries
│   ├── apps/settings/
│   │   ├── settings_screen.cc        # System category placement and active summary
│   │   └── settings_language_tab.cc  # Two choices, active marker, selection callback
│   ├── apps/book/                    # Reader controls, sheets, dialogs, resume integration
│   ├── apps/cloud/                   # Import and transfer interface
│   ├── apps/standby/                 # Localized standby interface
│   └── common/widgets/               # Shared dialogs, notices, and text widgets
└── sysmgmt/application.cc            # Existing LangInitFromNvs boot ordering

tools/
├── test_core_153.py                  # Localization, fallback, placeholders, plural host checks
└── build_atelier_fonts.py            # Explicit Polish source-font coverage assertion

README.md                              # Supported interface-language statement
docs/releases/                        # User-visible release note when a release is prepared
```

**Structure Decision**: Extend the existing firmware overlay and host-test suite on `feat/core-localization`. Keep catalog data under `assets/locales/`, UI behavior in the owning screens, and pure plural logic in a small header that host tests can compile without ESP-IDF. Do not create a separate application or localization framework.

## Implementation Design

1. **Language core and fallback**
   - Normalize only exact supported codes `en-US` and `pl-PL`; null, empty, malformed, and unsupported input resolves to `en-US`.
   - Apply the full English table first on every initialization/change, then overwrite only nonempty Polish entries. Route direct English-table accessors through active slots where they represent visible UI text.
   - Restore NVS with `persist=false`; only deliberate user selection schedules the existing storage worker. Keep the latest-request-wins behavior and do not access LVGL from that worker.

2. **Selection and immediate refresh**
   - Put Languages in the Atelier System category and the legacy System group, with exactly `English` and `Polski`; derive the checkmark and Settings summary from `LangCurrent()`.
   - Apply the catalog synchronously on the UI thread, persist asynchronously, and rebuild the visible Settings → System → Languages screen while preserving its selection.
   - Track a language revision and reconstruct a stale screen at the existing navigation/activation boundary before it is shown again. Reuse existing screen factories and reader session/navigation state; do not reset typography, book content, current page, or saved progress.

3. **Translation coverage and dynamic text**
   - Inventory visible literals in the specified UI areas, assign stable keys, and translate contextually rather than by runtime text matching. Book titles, authors, metadata, and book content remain untouched.
   - Keep conversion types and argument order identical between English and Polish format strings. If Polish needs another order, use a dedicated formatting helper instead of non-portable positional printf syntax.
   - Use Polish plural rules for book counts: singular only for 1; paucal for values ending in 2–4 except endings 12–14; plural otherwise. English retains `book`/`books`.

4. **Fonts and layout**
   - Keep the existing EFNT generation and Latin ranges, which already include the required Polish code points. Assert all 18 characters against the source font cmap during the existing font build so missing glyphs cannot be silently skipped.
   - Use existing wrapping/fitting behavior, adjusting only layouts demonstrated to overlap or clip. Exercise the longest labels and all diacritics on the physical panel.

5. **Verification and documentation**
   - Replace the English-only assertions in `tools/test_core_153.py` with executable checks of both languages, fallback, invalid preferences, duplicate keys, placeholder compatibility, plural boundaries, and refresh wiring. Retain that file's unrelated regression coverage.
   - Run relevant host tests and the complete CI preflight/build, then record device revision, firmware commit, settings, and results for the hardware scenarios in `quickstart.md` and `docs/STABILITY.md`.
   - Update the supported-language statement and release notes for the release containing the feature; documentation and installer text themselves remain English.

## Constitution Check After Design

- **Reading First and Stability — PASS.** Language revision handling is limited to navigation/activation, and same-page reader restoration is an explicit acceptance gate.
- **Supported Hardware and Safe Updates — PASS.** The design retains the pinned upstream, target profile, assets format, and update paths.
- **Evidence Before Release — PASS.** Automated checks cover failure cases; visual quality, persistence, sleep/wake, and reading behavior require recorded hardware evidence.
- **User Control and Data Minimization — PASS.** The feature remains local and limited to one preference.
- **Simple, Traceable, and Open Maintenance — PASS.** Static sparse entries, a pure plural helper, and existing screen factories avoid a general translation runtime or per-label observer registry.

**Post-design gate result:** PASS; no unresolved clarification or justified violation remains.

## Complexity Tracking

No constitution violations or complexity exceptions.
