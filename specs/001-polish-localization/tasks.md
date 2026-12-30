---

description: "Tasks for implementing the Polish interface language"
---

# Tasks: Polski język interfejsu

**Input**: Design documents from `/specs/001-polish-localization/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/localization.md`, and `quickstart.md`

**Tests**: Included because `plan.md`, `research.md`, and `quickstart.md` explicitly require host regression, build, and hardware validation. Write each story's tests before its implementation and confirm the new assertions fail against the unmodified behavior.

**Organization**: Tasks are grouped by user story. US1 supplies the runtime and selection UI used by US2 and US3; shared English keys and host-test helpers are established first.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel with other marked tasks in the same execution group because files and prerequisites do not conflict.
- **[Story]**: US1, US2, or US3, matching `spec.md`.
- All file paths are relative to the repository root.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish the intended firmware baseline and validation commands without changing branches, upstream pins, release configuration, or hardware state.

- [X] T001 Confirm the user-selected branch, HEAD, clean implementation scope, and pinned target against `specs/001-polish-localization/plan.md`, `specs/001-polish-localization/research.md`, and `TLUMACZENIA.md`; stop for user action if the branch or baseline requires a switch.
- [X] T002 [P] Extract the existing host, font-build, firmware-build, and hardware-qualification commands from `.github/workflows/build.yml`, `docs/STABILITY.md`, and `specs/001-polish-localization/quickstart.md` for use as the implementation validation checklist.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Create shared test utilities and a complete, behavior-preserving English key base before adding language behavior.

**Critical**: Do not begin story implementation until these tasks are complete.

- [X] T003 [P] Add reusable host-test helpers for parsing `LANG_STRING_LIST` and sparse locale entries, extracting ordered printf conversion signatures, and compiling pure C++ helpers in `tools/test_core_153.py`, while retaining every unrelated regression assertion.
- [X] T004 [P] Inventory visible literals in the UI areas listed in `specs/001-polish-localization/plan.md` and add their stable IDs and unchanged English values to `LANG_STRING_LIST` in `overlay/main/assets/lang_home.cc`, satisfying `data-model.md` `TranslationEntry.id` and `TranslationEntry.english`; exclude book titles, authors, metadata, and book content.

**Checkpoint**: The English interface behaves as before, test helpers are available, and every in-scope visible literal has a stable translation ID.

---

## Phase 3: User Story 1 - Wybór polskiego interfejsu (Priority: P1, MVP)

**Goal**: Provide exactly English and Polski under Settings → System → Languages and apply either selection immediately without a restart or stale labels.

**Independent Test**: Starting in English, select Polski and verify the active marker, visible Settings UI, navigation, Home, and Library; then select English and repeat. Newly opened and reconstructed screens use the selected language without restarting.

### Tests for User Story 1

- [X] T005 [P] [US1] Add failing host checks in `tools/test_core_153.py` for exact `en-US`/`pl-PL` normalization, active-language change results, English-base reapplication, nonempty Polish overrides, and repeated English → Polski → English switching without stale slots.
- [X] T006 [P] [US1] Add failing settings checks in `tools/test_settings_layout.py` for Languages only in System, exactly two ordered autonym rows, active-row selection from `LangCurrent()`, and the System summary showing the selected autonym.
- [X] T007 [US1] Add failing refresh-wiring checks in `tools/test_core_153.py` for synchronous UI-thread catalog application, immediate Languages-screen reconstruction, revision-gated cached-screen reconstruction, and persistence that never calls LVGL.

### Implementation for User Story 1

- [X] T008 [US1] Implement `LangCurrent()` and `LangSetLanguage(code, persist)` in `overlay/main/assets/lang_home.cc` with exact supported-code normalization, changed-result reporting, and actual-change-only revision increments, following `data-model.md` `LanguagePreference.activeCode`, `LanguagePreference.persistRequested`, and `LanguagePreference.revision`.
- [X] T009 [US1] Create the sparse static UTF-8 catalog in `overlay/main/assets/locales/pl-PL.inc` and apply the complete English base before nonempty Polish overrides in `overlay/main/assets/lang_home.cc`, following `data-model.md` `TranslationEntry.id`, `TranslationEntry.english`, and `TranslationEntry.polish`; keep all literals static and allocation-free.
- [X] T010 [P] [US1] Build the two-row language selector and selection callback in `overlay/main/ui/apps/settings/settings_language_tab.cc`, passing `en-US` or `pl-PL` to `LangSetLanguage(code, true)` and deriving each checkmark from `LangCurrent()` per `data-model.md` `LanguageChoiceRow.code`, `LanguageChoiceRow.displayName`, and `LanguageChoiceRow.selected`.
- [X] T011 [P] [US1] Move Languages from Preferences into both Atelier and legacy System groups and derive its summary from the active autonym in `overlay/main/ui/apps/settings/settings_screen.cc`.
- [X] T012 [US1] Implement immediate visible Languages-screen reconstruction and revision-gated reconstruction of cached screens at existing navigation/activation boundaries in `overlay/main/ui/apps/settings/settings_screen.cc` and `overlay/main/ui/application_ui.cc`, preserving the active row and following `data-model.md` `ScreenState.screenRevision` and `ScreenState.screenFactory`.
- [X] T013 [P] [US1] Route visible direct English-table accessors and core navigation, Home, Library, and Settings labels through active slots in `overlay/main/assets/lang_home.cc`, `overlay/main/ui/application_ui.cc`, `overlay/main/ui/home/home_screen.cc`, `overlay/main/ui/home/home_minimal.cc`, and `overlay/main/ui/home/monoleaf_library.cc`.
- [X] T014 [US1] Integrate language-aware reader reconstruction with existing factories and session/navigation ownership in `overlay/main/ui/apps/book/book_screen.cc` and `overlay/main/ui/apps/book/book_nav.cc`, reusing `data-model.md` `ScreenState.readerState` without changing book bytes, metadata, current page, progress, or typography.
- [X] T015 [US1] Run `python3 tools/test_core_153.py`, `python3 tools/test_settings_layout.py`, and `python3 tools/test_minimal_layout.py` from `specs/001-polish-localization/quickstart.md` and resolve US1 failures while preserving unrelated checks.

**Checkpoint**: US1 passes focused host checks and is ready for the device selection cycle in the final qualification phase.

---

## Phase 4: User Story 2 - Zapamiętanie wyboru i bezpieczny fallback (Priority: P2)

**Goal**: Retain a deliberate selection across restart and sleep/wake, normalize invalid stored values to English without rewriting them, and fall back to English per missing translation.

**Independent Test**: Exercise absent, empty, malformed, unsupported, and valid stored values; verify boot persistence and latest-request-wins writes; temporarily omit one Polish entry and confirm only that entry becomes English. On device, restart and sleep/wake in both languages.

### Tests for User Story 2

- [X] T016 [P] [US2] Add failing host checks in `tools/test_core_153.py` for absent, empty, malformed, unsupported, and valid stored codes; boot restoration with `persist=false`; no normalization rewrite; bounded latest-request-wins persistence; and absent, null, or empty per-key Polish fallback.
- [X] T017 [P] [US2] Add failing checks in `tools/test_settings_layout.py` proving invalid stored input leaves English active and both language rows usable, and that the selected summary remains correct after restoration.
- [X] T018 [US2] Correct `LangInitFromNvs()` in `overlay/main/assets/lang_home.cc` to read `ui/language`, normalize through `LangSetLanguage(..., false)`, and avoid boot-time rewrites for every state of `data-model.md` `LanguagePreference.storedCode`.
- [X] T019 [US2] Complete deliberate-selection-only, bounded asynchronous latest-request-wins persistence in `overlay/main/assets/lang_home.cc`, preserving `data-model.md` `LanguagePreference.persistRequested` and keeping all LVGL work outside the storage worker.
- [X] T020 [US2] Preserve the active code and revision across sleep/wake and keep boot restoration ahead of UI construction in `overlay/main/sysmgmt/application.cc` and `overlay/main/ui/application_ui.cc`, without adding preference writes to power transitions.
- [X] T021 [US2] Run the US2 fixtures and focused commands in `specs/001-polish-localization/quickstart.md`, including a temporary missing-entry fixture in `overlay/main/assets/locales/pl-PL.inc`, then restore the complete catalog and rerun `python3 tools/test_core_153.py`.

**Checkpoint**: US2 passes host failure-case checks and is ready for restart and sleep/wake qualification on the target device.

---

## Phase 5: User Story 3 - Poprawny i czytelny polski interfejs (Priority: P3)

**Goal**: Complete the Polish interface, preserve dynamic values and grammar, support all Polish diacritics, and keep every translated screen readable on the target panel.

**Independent Test**: Traverse all in-scope areas in Polish; verify all 18 diacritics, book counts 1/2/5 plus the full host boundary matrix, dynamic values, intentional fallback, and the longest labels in menus, buttons, dialogs, and continuous text.

### Tests for User Story 3

- [X] T022 [P] [US3] Add failing host checks in `tools/test_core_153.py` for unknown or duplicate Polish IDs, complete English fallback signatures, dynamic-value retention, and exact ordered printf compatibility required by `data-model.md` `TranslationEntry.formatSignature`.
- [X] T023 [US3] Add failing executable C++ tests in `tools/test_core_153.py` for English and Polish book counts at 0, 1, 2, 4, 5, 11–14, 21–25, 111–114, and 122–124, including exact `1 książka`, `2 książki`, and `5 książek` outputs and small-buffer safety.
- [X] T024 [P] [US3] Add failing long-label and Polish-diacritic layout fixtures to `tools/test_minimal_layout.py` and `tools/test_settings_layout.py`, covering navigation, Settings, buttons, and dialogs without changing existing layout expectations unrelated to localization.

### Implementation for User Story 3

- [X] T025 [P] [US3] Implement pure bounded `LangFormatBookCount(uint32_t count, char* out, size_t size)` in `overlay/main/assets/lang_plural.h`, retaining the full number, selecting forms from the active normalized code, using `snprintf`, and allocating no memory per `data-model.md` `PluralMessage.count`, `PluralMessage.language`, `PluralMessage.form`, and `PluralMessage.output`.
- [X] T026 [US3] Replace book-count composition with `LangFormatBookCount` in `overlay/main/ui/home/home_screen.cc`, `overlay/main/ui/home/home_minimal.cc`, and `overlay/main/ui/home/monoleaf_library.cc`, leaving pagination and page-turn paths free of catalog or NVS work.
- [X] T027 [P] [US3] Add contextual Polish overrides for navigation, Home, Library, Import, and Settings IDs in `overlay/main/assets/locales/pl-PL.inc`, including **Języki** and preserving autonyms and proper names.
- [X] T028 [US3] Complete Polish overrides for reader controls, sheets, dialogs, standby, shared notices, and status/error IDs in `overlay/main/assets/locales/pl-PL.inc`, preserving each English value's meaning and dynamic fields.
- [X] T029 [P] [US3] Replace remaining visible hardcoded navigation, Home, Library, and Settings literals with stable slots in `overlay/main/ui/application_ui.cc`, `overlay/main/ui/home/home_screen.cc`, `overlay/main/ui/home/home_minimal.cc`, `overlay/main/ui/home/monoleaf_library.cc`, and `overlay/main/ui/apps/settings/settings_screen.cc`.
- [X] T030 [P] [US3] Replace visible reader and reading-settings literals with stable slots in `overlay/main/ui/apps/book/book_screen.cc`, `overlay/main/ui/apps/book/reader/book_reader_overlay.cc`, `overlay/main/ui/apps/book/reader/book_toc_footer.cc`, and `overlay/main/ui/apps/book/settings/book_settings_sheet.cc`, keeping book content and metadata untouched.
- [X] T031 [P] [US3] Replace visible shared dialog, notice, and storage/status error literals with stable slots in `overlay/main/ui/common/widgets/screen_text.h`, `overlay/main/ui/common/widgets/storage_error_text.cc`, and `overlay/main/ui/apps/cloud/cloud_screen.cc`.
- [X] T032 [P] [US3] Replace visible standby literals with stable slots in `overlay/main/ui/apps/standby/standby_classic.cc` and `overlay/main/ui/apps/standby/standby_wallpaper.cc` without changing power-state behavior.
- [X] T033 [US3] Align every translated dynamic message and bounded call site in `overlay/main/assets/lang_home.cc`, `overlay/main/ui/home/monoleaf_library.cc`, `overlay/main/ui/apps/cloud/cloud_screen.cc`, and `overlay/main/ui/apps/book/settings/book_settings_sheet.cc` with `data-model.md` `TranslationEntry.formatSignature`; use a typed local formatting helper where Polish composition requires a different order instead of positional printf syntax.
- [X] T034 [P] [US3] Assert the cmap coverage of all 18 Polish diacritics for every source face used at translated UI sizes and weights in `tools/build_atelier_fonts.py`, retaining the existing LATIN ranges, EFNT/resource formats, licenses, and partition-budget checks.
- [X] T035 [US3] Correct only overlap, uncontrolled clipping, or covered controls demonstrated by the new fixtures in `overlay/main/ui/apps/settings/settings_screen.cc`, `overlay/main/ui/apps/book/settings/book_settings_sheet.cc`, and `overlay/main/ui/common/widgets/screen_text.h`, using existing wrapping and fitting behavior.
- [X] T036 [US3] Run all focused host commands and the existing font-build command identified from `specs/001-polish-localization/quickstart.md` and `.github/workflows/build.yml`; verify plural boundaries, placeholder compatibility, all 18 source glyphs, and unchanged artifact budgets.

**Checkpoint**: US3 passes focused host and font checks and is ready for physical text, layout, and reading qualification.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Finish documentation and validate the complete feature through the repository's standard automated and physical-device gates.

- [X] T037 [P] Update the supported interface-language statement and English/Polish selection instructions in `README.md` while leaving documentation and installer text in English.
- [X] T038 [P] Document the user-visible Polish interface, fallback behavior, and qualification status for the containing release in `docs/releases/1.9.2.md` without changing `VERSION` or release automation.
- [X] T039 Run every command in the existing `preflight` job in `.github/workflows/build.yml` and resolve localization regressions without deleting unrelated assertions or changing the workflow.
- [X] T040 Run the existing ESP-IDF 6.1 `470-global` build defined in `.github/workflows/build.yml`, confirming upstream `72f5531fdd5e9a30fecb3559c438a1bcbcf5b03d`, Polish font coverage, normal artifacts, and unchanged partition/resource compatibility.
- [ ] T041 Execute the device selection and persistence matrix in `specs/001-polish-localization/quickstart.md` on Metalio E-Ink 4 Plus `470-global`: 10 English → Polski → English cycles, plus 10 restarts and 10 sleep/wake cycles per language, recording stale-label or selection failures.
- [ ] T042 Execute the device Polish-text, dynamic-value, fallback, diacritic, and longest-label matrix in `specs/001-polish-localization/quickstart.md`, inspecting all FR-006 areas at 684 × 1216 and recording every intentional fallback or layout defect.
- [ ] T043 Execute the 10-cycle language-change/reading-return scenario in `specs/001-polish-localization/quickstart.md` and applicable reading, sleep/wake, RAM, and display checks in `docs/STABILITY.md`, recording page, typography, progress, opening, and forward/backward page-turn results.
- [X] T044 Record exact host commands, CI build result, firmware commit, device revision, settings, cycle counts, inspected screens, and unresolved gaps in `docs/releases/1.9.2.md` and `docs/STABILITY.md`; keep hardware qualification pending until T041–T043 evidence exists.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Starts immediately; T001 and T002 are read-only.
- **Foundational (Phase 2)**: Depends on Phase 1 and blocks all story implementation.
- **US1 (Phase 3)**: Depends on Phase 2; its tests precede implementation.
- **US2 (Phase 4)**: Uses the US1 runtime and selector, especially T008–T012; its own tests can be prepared once shared helpers exist.
- **US3 (Phase 5)**: Uses US1 runtime/refresh and US2 fallback behavior; plural helper, font assertion, and independent test preparation can start after Phase 2.
- **Polish (Phase 6)**: Depends on all stories selected for the increment; hardware qualification requires a built candidate and explicit device access.

### User Story Completion Order

1. Complete US1 and validate immediate two-way selection.
2. Complete US2 and validate restoration, invalid-input handling, persistence, and per-key fallback.
3. Complete US3 and validate full translation coverage, dynamic formatting, glyphs, and layout.
4. Run the complete automated and hardware qualification matrix before any stable-release claim.

### Within Each User Story

- Write the listed tests first and observe the new assertions fail on the pre-feature behavior.
- Implement runtime/catalog behavior before UI integration that consumes it.
- Keep all LVGL object access on the UI thread and all NVS persistence on the existing storage worker.
- Run the story's focused checks before proceeding to its checkpoint.
- Preserve unrelated regression tests and all reading state throughout.

### Parallel Opportunities

- T001 and T002 can run together; T003 and T004 can run together after setup.
- US1 tests T005 and T006 can run together; after T009, T010, T011, and T013 can run together.
- US2 tests T016 and T017 can run together.
- US3 tests T022 and T024 can run together; after test setup, T025, T027, T029–T032, and T034 touch separate files and can run in coordinated parallel groups.
- Final documentation tasks T037 and T038 can run together while automated validation is underway.

---

## Parallel Example: User Story 1

```text
Task: "T005 Add runtime/catalog regression checks in tools/test_core_153.py"
Task: "T006 Add language selector and placement checks in tools/test_settings_layout.py"

After T009:
Task: "T010 Build the selector in settings_language_tab.cc"
Task: "T011 Move Languages into System in settings_screen.cc"
Task: "T013 Route core navigation/Home/Library labels through active slots"
```

## Parallel Example: User Story 2

```text
Task: "T016 Add stored-value, persistence, and fallback checks in tools/test_core_153.py"
Task: "T017 Add restored-selection and invalid-default UI checks in tools/test_settings_layout.py"
```

## Parallel Example: User Story 3

```text
Task: "T022 Add catalog and format-signature checks in tools/test_core_153.py"
Task: "T024 Add Polish layout fixtures in tools/test_minimal_layout.py and tools/test_settings_layout.py"

After the story tests are ready:
Task: "T025 Implement the pure plural helper in overlay/main/assets/lang_plural.h"
Task: "T029 Replace core UI literals with translation slots"
Task: "T034 Add Polish source-font cmap assertions in tools/build_atelier_fonts.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Setup and Foundational phases.
2. Complete US1 tests and implementation.
3. Run focused host validation and the device two-way selection scenario.
4. Stop at the US1 checkpoint for review before persistence hardening and full translation coverage.

### Incremental Delivery

1. Deliver US1 as the minimal selectable Polish interface with immediate refresh.
2. Add US2 persistence, invalid-value recovery, and per-key fallback as a separately validated increment.
3. Add US3 complete translations, dynamic formatting, plurals, font checks, and layout validation.
4. Complete full preflight, target build, hardware qualification, and evidence recording before release promotion.

### Scope and Safety

- Work only on the user-selected firmware branch; never switch branches automatically.
- Keep the overlay and upstream pin unchanged and add no runtime dependency.
- Do not change font/resource formats, partitions, OTA behavior, waveforms, refresh quality, or release automation.
- Treat host tests and successful builds as automated evidence only; physical readability, persistence, sleep/wake, and reading behavior remain pending until device results are recorded.

## Notes

- `[P]` tasks require the listed prerequisites to be complete and must not edit the same file concurrently.
- Story labels map directly to the three priorities in `spec.md`.
- `data-model.md` is canonical for constrained fields; task-specific wording narrows implementation behavior without replacing those definitions.
- Do not commit, push, publish, flash, reset, or connect to hardware without the user's explicit approval.
