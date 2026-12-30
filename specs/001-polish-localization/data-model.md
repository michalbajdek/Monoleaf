# Data Model: Polski język interfejsu

## LanguagePreference

Represents the user's local interface-language choice.

| Field | Type | Rules |
|---|---|---|
| `storedCode` | NVS string at `ui/language` | May be absent, empty, valid, or corrupt; read during `LangInitFromNvs()` |
| `activeCode` | Static string code | Always normalized to exactly `en-US` or `pl-PL` |
| `persistRequested` | Boolean argument to `LangSetLanguage` | `true` only for deliberate user selection; `false` during static/boot initialization |
| `revision` | Monotonically increasing integer | Advances for an actual active-language change; used to identify stale UI screens |

### Normalization

| Input | Active result |
|---|---|
| `en-US` | `en-US` |
| `pl-PL` | `pl-PL` |
| Missing, null, empty, malformed, or any other code | `en-US` |

The stored value is not rewritten during boot normalization. A user selection schedules the existing asynchronous NVS writer; rapid selections retain the latest requested code.

## TranslationEntry

One sparse Polish override associated with the complete English base.

| Field | Type | Rules |
|---|---|---|
| `id` | `LangStringId` | Must name an existing ID and occur at most once in the Polish catalog |
| `english` | Static UTF-8 string from `kLangEn[id]` | Always present; authoritative fallback and placeholder signature |
| `polish` | Static UTF-8 string or absent entry | Null, absent, or empty means use English for this ID only |
| `formatSignature` | Ordered printf conversions in both strings | Types and order must match exactly; no unverified positional syntax |

The effective value for an ID is `polish` when active code is `pl-PL` and the Polish value is nonempty; otherwise it is `english`. Switching language always reapplies every English value before applying Polish overrides.

### Ownership and lifetime

All English and Polish strings are static literals compiled into firmware. Active `LangString_*` pointers borrow those literals; they do not own or free them. LVGL labels own their copied display text and are refreshed through screen reconstruction.

## LanguageChoiceRow

The view model for one option under **Settings → System → Languages**.

| Field | Type | Rules |
|---|---|---|
| `code` | `en-US` or `pl-PL` | Stable callback value |
| `displayName` | Static autonym | Exactly `English` or `Polski` |
| `selected` | Boolean | `LangCurrent()` equals `code` |

The list contains exactly two rows in the order English, Polski. The Settings System summary uses the selected row's autonym.

## PluralMessage

A dynamically formatted book count.

| Field | Type | Rules |
|---|---|---|
| `count` | `uint32_t` | Complete numeric value is retained in output |
| `language` | Active normalized code | Selects English or Polish forms |
| `form` | Singular, paucal, or plural | Determined by the rules below |
| `output` | Caller-provided character buffer | Written with bounded `snprintf`; no dynamic allocation |

### English

- Singular: `count == 1` → `%u book`
- Plural: every other value → `%u books`

### Polish

- Singular: `count == 1` → `%u książka`
- Paucal: `count % 10` is 2, 3, or 4 and `count % 100` is not 12, 13, or 14 → `%u książki`
- Plural: every other value → `%u książek`

Required boundary examples: 0/5/11/21/111 → `książek`; 1 → `książka`; 2/4/22/24/122 → `książki`; 12/13/14/112/113/114 → `książek`.

## LanguageRevision and ScreenState

| Field | Type | Rules |
|---|---|---|
| `screenRevision` | Integer captured at construction | Compared with active language revision before a cached screen is shown |
| `screenFactory` | Existing screen factory | Recreates labels and dynamic summaries in the active language |
| `readerState` | Existing book/session/navigation state | Reused unchanged during reconstruction |

A screen with a stale revision must be reconstructed on the UI thread before display. Reconstruction changes interface text only; it must not mutate book bytes, metadata, current page, reading progress, typography, or other preferences.

## State Transitions

1. **First boot / missing preference:** normalize to English, apply English slots, and show English as selected.
2. **Valid saved preference:** restore that language without persistence or UI work on the storage thread.
3. **Invalid saved preference:** activate English without rewriting NVS; both selection rows remain available.
4. **User selects another language:** normalize and apply English base plus overrides, update active code and revision, schedule NVS persistence, reconstruct visible/stale UI on the UI thread.
5. **User selects the active language:** preserve the active code and revision; no unnecessary screen reconstruction or duplicate NVS request is required.
6. **Sleep/wake:** retain active code and revision; no preference change occurs.
7. **Restart:** restore the last successfully persisted valid selection; an invalid stored value follows transition 3.
8. **Missing Polish entry during rendering:** use English for that entry while all other effective Polish entries remain active.
