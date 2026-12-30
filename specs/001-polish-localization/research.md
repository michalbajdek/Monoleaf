# Research: Polski język interfejsu

## Baseline and repository layout

- **Decision:** Plan implementation against `feat/core-localization` at `2ad5ce7` (Monoleaf 1.9.1), using upstream Cloud Zao `72f5531fdd5e9a30fecb3559c438a1bcbcf5b03d` and ESP-IDF 6.1.
- **Rationale:** `TLUMACZENIA.md` explicitly identifies that branch and commit. It contains `lang_home.cc`, `settings_language_tab.cc`, the current Atelier settings categories, the host preflight suite, and the current font builder. The checked-out `main` branch has a different, older overlay.
- **Alternatives considered:** Planning against `main` was rejected because the named localization hooks and current tests are absent there. Switching branches during planning was rejected by repository guidance; branch selection remains a user action.

## Translation catalog and lookup

- **Decision:** Retain `LANG_STRING_LIST`, `LangStringId`, `kLangEn`, and the global `LangString_*` slots. Add a static array of `{LangStringId, const char*}` entries in `overlay/main/assets/locales/pl-PL.inc`. On every language application, load all English pointers first and then apply each nonempty Polish entry.
- **Rationale:** This gives O(1) access at screen construction, per-key English fallback, bounded flash storage, no runtime file parsing, and no allocation in the reader path. Reapplying English first also prevents text from a previous selection leaking into the next one.
- **Alternatives considered:** A complete Polish array parallel to English was rejected because every future key would require a Polish placeholder and missing translations would be harder to detect. Runtime locale files were rejected because they add SD failure states, parsing, memory ownership, and attack surface. Looking up English display text at runtime was rejected because duplicate English labels need different contextual translations.

## Supported codes and persistence

- **Decision:** Accept exactly `en-US` and `pl-PL`; normalize null, empty, malformed, and unsupported values to `en-US`. Continue using NVS namespace `ui`, key `language`, and the existing latest-request-wins asynchronous writer. Boot restoration calls `LangSetLanguage(..., false)` and never rewrites the stored value merely to normalize it.
- **Rationale:** Exact codes make the two-option contract deterministic. English remains usable after corrupt input. Avoiding boot-time correction writes reduces NVS wear and preserves a single writer path for deliberate user changes.
- **Alternatives considered:** Adding aliases or automatic locale detection was rejected because the specification defines exactly two choices and English as the default. Synchronous writes on the UI thread were rejected because the existing storage worker already avoids blocking interaction.

## Settings placement and active choice

- **Decision:** Add Languages to the Atelier System category and the legacy System group, remove it from Preferences, and present exactly two autonym rows: `English` and `Polski`. Use `LangCurrent()` for the active marker and the System row summary. Selecting a row invokes `LangSetLanguage(code, true)`.
- **Rationale:** This matches **Settings → System → Languages** and keeps current language state in one authority. Autonyms remain recognizable in either interface language.
- **Alternatives considered:** Keeping the existing single static English row cannot satisfy selection. A language-code dropdown was rejected because it exposes storage details and is unnecessary for two options.

## Immediate propagation and reader safety

- **Decision:** Apply global slots synchronously on the LVGL/UI thread, persist separately, immediately reconstruct the visible Languages screen, and maintain a monotonically increasing language revision. At existing navigation/activation boundaries, reconstruct any screen whose captured revision is stale before displaying it. Reuse screen factories and existing reader session/navigation state.
- **Rationale:** LVGL labels copy their text, so changing global pointers alone cannot update existing screens. Revision-based reconstruction covers current and cached screens without restarting, while keeping all LVGL ownership on the UI thread. Reader restoration must retain the same book page, typography, and progress.
- **Alternatives considered:** Restart-required localization was rejected by FR-004. A per-label observer registry was rejected because it adds object-lifetime hooks, dynamic registration, memory overhead, and broad widget changes. Blindly resetting navigation to Home was rejected because it discards useful navigation context and makes reader-return behavior harder to guarantee.

## Hardcoded and dynamic strings

- **Decision:** Inventory and replace visible literals with stable keys in navigation, Home, Library/Import, Settings, reader sheets/dialogs, standby, and shared status/error widgets. Preserve printf conversion types and order. Use dedicated helpers where grammar requires different composition; do not rely on positional printf support.
- **Rationale:** Key-based translation supports context and compile-time integration. Matching conversion signatures prevents undefined behavior and dropped dynamic values. Explicit helpers keep argument typing visible to C++ and host tests.
- **Alternatives considered:** Translating only existing catalog entries was rejected because the base contains visible hardcoded English strings, including Import and startup/status text. Positional format strings were rejected because their target-libc behavior is not established by the repository.

## Polish plurals

- **Decision:** Add a pure, bounded book-count formatting helper using active language and `snprintf`. Polish selects `książka` only for 1, `książki` when `n % 10` is 2–4 and `n % 100` is not 12–14, and `książek` otherwise. English selects `book` only for 1 and `books` otherwise.
- **Rationale:** These rules cover 0, 1, 2–4, 5–21, 22–24, 25, 111–114, and 122–124 without a general plural framework. A pure helper can be compiled and exercised by host tests.
- **Alternatives considered:** A count-independent phrase was rejected because the acceptance scenarios explicitly require the three Polish forms. A general ICU-style dependency was rejected as unnecessary for the current catalog and incompatible with the no-new-dependency design.

## Font and resource format

- **Decision:** Keep the existing EFNT/fontpack and resource formats. The existing `LATIN` range `U+00A0–U+017F` contains all 18 required Polish letters. Extend `tools/build_atelier_fonts.py` with an explicit source-font cmap assertion for those letters, and verify rendered glyphs on hardware.
- **Rationale:** The builder already renders this range at existing UI sizes and weights, but its generic renderer can skip a missing source glyph. An explicit assertion turns absence into a build failure without changing assets or their compatibility contract.
- **Alternatives considered:** Adding another font or changing the font pack was rejected because the current pipeline already covers the required code points and the constitution requires focused review for resource-format changes. Source-font inspection during planning was not run because local `fontTools` is unavailable; the existing CI toolchain is the designated executable check.

## Validation strategy

- **Decision:** Replace the English-only localization assertions in `tools/test_core_153.py` with catalog, normalization, fallback, placeholder, plural, and refresh-wiring tests while preserving unrelated assertions. Run the focused settings/layout tests, the full preflight from `.github/workflows/build.yml`, the `470-global` CI build, and manual hardware scenarios.
- **Rationale:** This uses existing test entry points without changing CI configuration. Static source guards alone cannot prove runtime selection or E-Ink readability, so plural logic must execute on the host and language switching, persistence, reading state, glyphs, and layout must be exercised end to end.
- **Alternatives considered:** Build-only verification was rejected by the constitution and cannot validate fallback or readability. Adding a separate CI workflow was rejected as unnecessary because `test_core_153.py` already runs in preflight.

## Resolved technical context

All technical-context decisions are resolved. The plan has concrete choices for baseline, dependencies, storage, test entry points, target hardware, propagation, plural handling, font validation, and bounded performance behavior. Physical rendering and device persistence remain validation activities, not unresolved design choices.
