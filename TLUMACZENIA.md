# Tłumaczenia interfejsu Monoleaf

## Od czego zacząć

Gałąź `feat/core-localization` jest przygotowana od `upstream/feat/atelier-1.0`, na commicie `2ad5ce7` (Monoleaf 1.9.1). W tym klonie `origin` wskazuje na fork `michalbajdek/Monoleaf`, a `upstream` na repozytorium autora. Żeby otworzyć kod firmware do pracy, przełącz się z `main` na przygotowaną gałąź.

```sh
git switch feat/core-localization
```

## Jak dodać polski

1. **Dodaj katalog języka do firmware.** Główna tabela tekstów jest w [lang_home.cc](overlay/main/assets/lang_home.cc). Proponowana ścieżka dla tłumaczenia to `overlay/main/assets/locales/pl-PL.inc`. Plik UTF-8 może zawierać pary istniejących identyfikatorów i tekstów, np. `SETTINGS_LANG_TITLE` → `Język systemu`. Włącz go z `lang_home.cc` jako statyczną tabelę kompilowaną razem z firmware. Build kopiuje `overlay/` na przypiętą wersję kodu Cloud Zao, więc plik może zostać w drzewie Monoleaf.
2. **Podepnij język do istniejącego mechanizmu.** `LangNormalizeCode()` obecnie wymusza `en-US`, a `LangSetLanguage()` zawsze stosuje angielską tabelę. Rozpoznaj też `pl-PL`. Przy każdej zmianie ustaw bazę angielską i zastosuj wpisy wybranego języka. Dzięki temu brakujące tłumaczenie wróci do angielskiego także po przełączeniu z innego języka. Użyj obecnego zapisu wyboru w `ui/language` i dopilnuj, żeby `LangInitFromNvs()` odczytywało poprawne zapisane kody podczas startu.
3. **Dodaj opcję w ustawieniach.** [settings_language_tab.cc](overlay/main/ui/apps/settings/settings_language_tab.cc) pokazuje dziś tylko zaznaczoną opcję English. Dodaj Polski, zaznaczaj aktywną pozycję według `LangCurrent()` i podłącz wybór do `LangSetLanguage(..., true)`. Po zmianie odśwież ekrany interfejsu, które już utworzyły etykiety, albo zastosuj język po ponownym uruchomieniu i pokaż to w ustawieniach.
4. **Przenieś widoczne teksty zapisane w kodzie pod klucze tłumaczeń.** Przykładem są `Home`, `Library`, `Import` i `Settings` w [monoleaf_ui.cc](overlay/main/ui/home/monoleaf_ui.cc). Zacznij od nawigacji, ustawień i biblioteki, a potem przejrzyj czytnik, okna dialogowe oraz komunikaty. Przy tekstach z `%s`, `%d` i podobnymi znacznikami zachowaj typy i kolejność argumentów. Dla liczników użyj sformułowania działającego dla każdej liczby lub osobnych form, np. `1 książka`, `2 książki` i `5 książek`.

## Jak dodawać kolejne języki

Dodaj plik z kolejnym kodem, np. `de-DE.inc`, zarejestruj go w mechanizmie wyboru i dodaj nazwę języka w jego własnej pisowni. Wspólny zestaw identyfikatorów pozwala uzupełniać przekład stopniowo. Przy zmianach w katalogach sprawdzaj, czy klucze istnieją, czy się nie powtarzają i czy argumenty formatowania zgadzają się z angielską wersją. Przy językach z innym alfabetem sprawdź też pokrycie znaków w foncie UI. Dla języków pisanych od prawej do lewej dochodzi obsługa kierunku i układu interfejsu.

## Testy i pull request

- [test_core_153.py](tools/test_core_153.py) obecnie wymaga interfejsu wyłącznie po angielsku. Zastąp te asercje sprawdzeniem wyboru języka, powrotu do angielskiego przy nieznanym kodzie lub brakującym wpisie oraz zachowania zapisanego wyboru. Pozostałe asercje tego testu obejmują inne funkcje firmware.
- Uruchom `python3 tools/test_core_153.py`, a potem polecenia z etapu `preflight` w [build.yml](.github/workflows/build.yml). Na tym Macu z ARM oryginalny `test_reader_regressions.py` zatrzymał się na błędzie zawężenia `long` do `int` w Apple Clang. To wynik sprzed zmian w tłumaczeniach. Pełny build profilu `470-global` można sprawdzić w CI z ESP-IDF 6.1.
- Na czytniku sprawdź przełączanie English → Polski → English, zapamiętanie wyboru po restarcie i wyświetlanie `ąćęłńóśźż` oraz wielkich liter. Zobacz, czy dłuższe etykiety mieszczą się w menu i przyciskach.
- Po zakończeniu opublikuj gałąź `feat/core-localization` na swoim forku. Jeśli włączysz w nim Actions, jej nazwa pasuje do filtra buildu `feat/core-*`. Przy otwieraniu PR-a ustaw repo docelowe na `dochoithuvi/Monoleaf`, gałąź bazową na `feat/atelier-1.0` i opisz zweryfikowany zakres tłumaczenia oraz wyniki testów.
