# Localization Contract

This contract defines the firmware-internal interfaces exposed by the Polish localization feature. It does not add a network API or user-accessible file format.

## 1. Language preference and runtime API

### Stored setting

| Property | Contract |
|---|---|
| Namespace | `ui` |
| Key | `language` |
| Supported values | `en-US`, `pl-PL` |
| Default/fallback | `en-US` |
| Write trigger | Deliberate language-row selection only |
| Write execution | Existing bounded asynchronous storage worker |

`LangCurrent()` returns the normalized active code. `LangSetLanguage(code, persist)` normalizes input, applies the effective catalog, reports whether the normalized active language changed, and schedules persistence only when `persist` is true. Boot restoration must pass `false`.

Selecting a supported language does not require network access and does not alter book content, metadata, reading position, typography, or unrelated settings.

## 2. Settings UI

Path: **Settings → System → Languages**; in Polish, the visible labels are **Ustawienia → System → Języki**.

The language page contains exactly:

| Order | Display name | Value |
|---|---|---|
| 1 | `English` | `en-US` |
| 2 | `Polski` | `pl-PL` |

The active row is visibly marked from `LangCurrent()`, and the System summary shows the active autonym. Selection applies to the visible interface and subsequently displayed screens without reboot. Repeated English → Polski → English changes leave no labels in the previous language except intentional per-key English fallback and proper names.

## 3. Sparse Polish catalog

File: `overlay/main/assets/locales/pl-PL.inc`, included after `LangStringId` and the active-target table are defined.

Entry shape:

```cpp
{LangStringId::SETTINGS_TAB_LANGUAGE, "Języki"},
{LangStringId::HOME_APP_SETTINGS, "Ustawienia"},
```

Rules:

1. Every ID exists in `LANG_STRING_LIST` and occurs at most once in `pl-PL.inc`.
2. English remains complete in `LANG_STRING_LIST`; Polish entries are optional overrides.
3. Absent, null, or empty Polish text resolves to the English value for that ID only.
4. Each language application resets all active slots to English before applying Polish entries.
5. Strings are static UTF-8 literals with static lifetime; no runtime catalog allocation or SD access is permitted.
6. Language names are autonyms and are not translated.
7. Book titles, authors, other metadata, and book content are data and must not become translation keys.

## 4. Dynamic format strings

For a translation containing printf conversions, the Polish conversion sequence must equal the English sequence in type and order.

Example:

```text
English: New version available: %s
Polski:  Dostępna nowa wersja: %s
```

Every dynamic value in the English message must appear with the same meaning in Polish. Do not use positional printf syntax unless target support is separately established; use a typed formatting helper when Polish requires different composition. Buffer writes remain bounded with the existing `snprintf` style.

Host validation rejects duplicate IDs, unknown IDs, incompatible conversion signatures, and accidental loss of required dynamic values.

## 5. Book-count formatting

Internal helper contract:

```cpp
void LangFormatBookCount(uint32_t count, char* out, size_t size);
```

The helper reads the active normalized language and writes a bounded count plus noun:

| Language | Condition | Form |
|---|---|---|
| English | `count == 1` | `1 book` |
| English | otherwise | `N books` |
| Polish | `count == 1` | `1 książka` |
| Polish | last digit 2–4 and last two digits not 12–14 | `N książki` |
| Polish | otherwise | `N książek` |

At minimum, tests cover 0, 1, 2, 4, 5, 11–14, 21–25, 111–114, and 122–124, both languages, and output-buffer safety.

## 6. Screen refresh contract

Language slots are applied synchronously on the UI thread. NVS persistence never calls LVGL.

Each reconstructible screen captures the active language revision. Before a cached screen is displayed, its revision is checked; a stale screen is recreated through its existing factory. The current Languages screen refreshes immediately and keeps the active row visible.

Reader reconstruction reuses existing book/session/navigation state. Returning to a book after a language change shows the same page with unchanged typography and saved progress. Page-turn and pagination paths perform no catalog overlay or NVS work.

## 7. Font and layout contract

The existing UI font pipeline must contain glyphs for `ąćęłńóśźżĄĆĘŁŃÓŚŹŻ` at every UI size/weight used by translated text. The font build fails if any source glyph is absent. No EFNT/resource format change is part of this contract.

Translated labels must wrap or fit using existing UI behavior without overlap, uncontrolled clipping, or hidden controls on the 684 × 1216 panel. Physical-device inspection is required for menus, buttons, dialogs, and continuous text.
