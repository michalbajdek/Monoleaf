# Feature Specification: Polski język interfejsu

**Feature Branch**: `001-polish-localization`

**Created**: 2026-12-30

**Status**: Draft

**Input**: User description: "przejrzyj @TLUMACZENIA.md i chcialbym zaimplementowac jezyk polski. Niech Pod Settings -> System -> Wyswietli sie Languages i bedzie angielski i polski i bedziesz pracowal nad spolszczeniem"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Wybór polskiego interfejsu (Priority: P1)

Użytkownik otwiera **Settings → System → Languages**, wybiera **Polski** i od razu korzysta z interfejsu w języku polskim. W każdej chwili może wrócić do języka angielskiego.

**Why this priority**: Możliwość wyboru i zmiany języka jest podstawową wartością funkcji oraz warunkiem korzystania z polskiego interfejsu.

**Independent Test**: Z poziomu urządzenia z aktywnym językiem angielskim wybrać Polski, sprawdzić nawigację, bibliotekę i ustawienia, a następnie ponownie wybrać English. Oba kierunki zmiany działają bez ponownego uruchamiania urządzenia.

**Acceptance Scenarios**:

1. **Given** aktywny język angielski i otwarty ekran System, **When** użytkownik otwiera Languages, **Then** widzi opcje English i Polski, a English jest oznaczony jako aktywny.
2. **Given** otwartą listę Languages, **When** użytkownik wybiera Polski, **Then** Polski zostaje oznaczony jako aktywny, a widoczny interfejs oraz nowo otwierane ekrany są prezentowane po polsku bez restartu.
3. **Given** aktywny język polski, **When** użytkownik wybiera English, **Then** interfejs wraca do języka angielskiego, a English jest oznaczony jako aktywny.

---

### User Story 2 - Zapamiętanie wyboru i bezpieczny fallback (Priority: P2)

Urządzenie zachowuje wybrany język po restarcie oraz uśpieniu i wybudzeniu. Jeśli polski tekst jest niedostępny albo zapisany wybór jest nieprawidłowy, użytkownik nadal otrzymuje czytelny interfejs angielski.

**Why this priority**: Użytkownik nie powinien powtarzać konfiguracji ani utracić możliwości obsługi urządzenia z powodu niekompletnego tłumaczenia lub błędnego ustawienia.

**Independent Test**: Dla każdego dostępnego języka sprawdzić restart oraz uśpienie i wybudzenie, a następnie osobno sprawdzić brak pojedynczego tłumaczenia i nieprawidłowy zapisany wybór.

**Acceptance Scenarios**:

1. **Given** wybrany język polski, **When** urządzenie zostanie ponownie uruchomione, **Then** interfejs pozostaje po polsku, a Polski jest oznaczony jako aktywny.
2. **Given** wybrany język polski i brak polskiego odpowiednika pojedynczego tekstu, **When** ten tekst ma zostać pokazany, **Then** wyświetla się jego angielska wersja, a pozostałe dostępne teksty pozostają polskie.
3. **Given** nieprawidłowy lub nieobsługiwany zapisany wybór języka, **When** urządzenie uruchamia interfejs, **Then** używany jest język angielski, a użytkownik może normalnie wybrać English lub Polski.
4. **Given** wybrany dowolny obsługiwany język, **When** urządzenie przechodzi w uśpienie i zostaje wybudzone, **Then** wybrany język pozostaje aktywny.

---

### User Story 3 - Poprawny i czytelny polski interfejs (Priority: P3)

Użytkownik widzi polskie teksty w nawigacji, ustawieniach, bibliotece, czytniku, oknach dialogowych i komunikatach. Polskie znaki, liczebniki oraz dłuższe etykiety są poprawnie prezentowane na ekranie urządzenia.

**Why this priority**: Pełne spolszczenie musi być zrozumiałe i czytelne, także w komunikatach dynamicznych i na ekranach z ograniczoną ilością miejsca.

**Independent Test**: Przejść przez wszystkie wymienione obszary z aktywnym językiem polskim, sprawdzając małe i wielkie polskie znaki, komunikaty z wartościami dynamicznymi oraz najdłuższe etykiety.

**Acceptance Scenarios**:

1. **Given** aktywny język polski, **When** wyświetlane są teksty zawierające `ąćęłńóśźż` oraz `ĄĆĘŁŃÓŚŹŻ`, **Then** wszystkie znaki są czytelne i zgodne z przekładem.
2. **Given** komunikaty liczbowe dla wartości 1, 2 i 5, **When** są wyświetlane po polsku, **Then** używają poprawnych form, odpowiednio „1 książka”, „2 książki” i „5 książek”.
3. **Given** komunikat zawierający wartości dynamiczne, **When** jest wyświetlany po polsku, **Then** wszystkie wartości występują we właściwym znaczeniu i kolejności wymaganej przez polskie zdanie.
4. **Given** najdłuższe polskie etykiety w menu, przyciskach i dialogach, **When** ekran jest wyświetlany na wspieranym urządzeniu, **Then** teksty pozostają czytelne, nie nakładają się i nie zasłaniają elementów sterowania.

---

### Edge Cases

- Nieobsługiwany, pusty lub uszkodzony zapisany wybór języka powoduje użycie angielskiego bez blokady ustawień.
- Brak pojedynczego polskiego tłumaczenia powoduje fallback wyłącznie dla tego tekstu; kolejne polskie teksty nadal działają.
- Wielokrotne przełączanie English → Polski → English nie pozostawia tekstów z poprzedniego języka.
- Zmiana języka podczas otwartej książki nie zmienia jej treści, bieżącej strony ani zapisanego postępu czytania.
- Dłuższe polskie etykiety oraz polskie znaki diakrytyczne pozostają czytelne na wszystkich ekranach objętych zakresem.
- Komunikaty z liczbami i innymi wartościami dynamicznymi zachowują poprawny sens oraz właściwe formy gramatyczne.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST udostępniać pozycję **Languages** w ścieżce **Settings → System**; po wybraniu polskiego nazwa ta jest prezentowana jako **Języki**.
- **FR-002**: Ekran wyboru MUST zawierać dokładnie opcje **English** i **Polski** oraz wyraźnie oznaczać aktualnie aktywny język.
- **FR-003**: System MUST używać angielskiego jako języka domyślnego, jeśli użytkownik nie ma zapisanego prawidłowego wyboru.
- **FR-004**: Wybór języka MUST zostać zastosowany do widocznego interfejsu i nowo otwieranych ekranów bez wymagania ponownego uruchomienia urządzenia.
- **FR-005**: System MUST zachowywać wybrany język po restarcie oraz po uśpieniu i wybudzeniu urządzenia.
- **FR-006**: System MUST udostępniać polskie odpowiedniki tekstów interfejsu w nawigacji, ustawieniach, bibliotece, czytniku, oknach dialogowych oraz komunikatach stanu i błędów.
- **FR-007**: Przy aktywnym języku polskim każdy brakujący przekład MUST być zastępowany odpowiadającym mu tekstem angielskim, bez wpływu na pozostałe przekłady.
- **FR-008**: Nieprawidłowy lub nieobsługiwany zapisany wybór MUST powodować użycie angielskiego i pozostawiać działający ekran wyboru języka.
- **FR-009**: Polskie komunikaty dynamiczne MUST zachowywać wszystkie wartości z wersji angielskiej, ich znaczenie oraz poprawne formy gramatyczne, w tym formy liczby dla polskich rzeczowników.
- **FR-010**: Interfejs MUST poprawnie wyświetlać małe i wielkie polskie znaki `ąćęłńóśźż` oraz `ĄĆĘŁŃÓŚŹŻ`.
- **FR-011**: Polskie teksty MUST pozostawać czytelne na wspieranym ekranie, bez nakładania się, niekontrolowanego obcinania lub zasłaniania działań użytkownika.
- **FR-012**: Zmiana języka MUST NOT zmieniać treści ani metadanych książek, postępu czytania, ustawień typografii oraz działania otwierania książki i zmiany stron.
- **FR-013**: Każda zmiana języka MUST dawać spójny interfejs w nowo wybranym języku, z fallbackiem opisanym w FR-007, bez pozostałości po wcześniejszym wyborze.

### Key Entities *(include if feature involves data)*

- **Preferencja języka**: Wybrany przez użytkownika język interfejsu, jego stan aktywny oraz trwałość między uruchomieniami urządzenia.
- **Przekład interfejsu**: Odpowiednik widocznego tekstu w danym języku, powiązany z tekstem angielskim i uwzględniający kontekst oraz wartości dynamiczne.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Użytkownik wykonuje pełną sekwencję English → Polski → English bez restartu w 10 z 10 prób, za każdym razem uzyskując wybrany język i prawidłowe oznaczenie aktywnej opcji.
- **SC-002**: Po wyboru Polski 100% ekranów z listy kontrolnej obejmującej nawigację, bibliotekę, ustawienia, czytnik, dialogi i komunikaty prezentuje przewidziane polskie teksty; wyjątek stanowią wyłącznie uzasadnione przypadki fallbacku oraz nazwy własne.
- **SC-003**: Wybrany język pozostaje prawidłowy po 10 z 10 restartów oraz 10 z 10 cykli uśpienia i wybudzenia dla każdego z dwóch języków.
- **SC-004**: Wszystkie 18 małych i wielkich polskich znaków diakrytycznych z FR-010 są poprawnie rozpoznawalne w 100% miejsc próbki obejmującej menu, przyciski, dialogi i tekst ciągły.
- **SC-005**: W 100% testów brakującego przekładu i nieprawidłowego zapisanego wyboru interfejs pozostaje używalny, a wymagany tekst lub cały interfejs jest dostępny po angielsku.
- **SC-006**: W 10 z 10 prób zmiany języka podczas czytania użytkownik wraca do tej samej strony, a otwieranie książki i zmiana stron działają bez zaobserwowanej regresji.

## Assumptions

- Funkcja dotyczy interfejsu firmware na wspieranym urządzeniu; dokumentacja, instalator, strony internetowe oraz treść i metadane książek nie są objęte zakresem.
- Angielski pozostaje językiem domyślnym i bazą fallbacku; w tym zakresie nie są dodawane kolejne języki.
- Nazwy języków są pokazywane w ich własnej pisowni: **English** i **Polski**.
- Wybór języka działa lokalnie, bez konta użytkownika i bez połączenia z internetem.
- Tłumaczenia mogą być rozbudowywane stopniowo, pod warunkiem zachowania angielskiego fallbacku dla każdego brakującego tekstu.
- Weryfikacja czytelności i zachowania podstawowych funkcji czytania wymaga sprawdzenia na wspieranym urządzeniu przed uznaniem zmiany za stabilną.
