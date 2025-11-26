# Rich Orbital Docking System

Symulator dokowania w stylu hard sci-fi oparty na grafice ASCII, działający bezpośrednio w terminalu. Napisany w języku Python z wykorzystaniem biblioteki `rich` oraz wielowątkowości (`threading`) dla zapewnienia fizyki czasu rzeczywistego.

## Główne Cechy

* **Fizyka czasu rzeczywistego:** Model poruszania oparty na bezwładności (mechanika newtonowska) - statek nie zatrzymuje się sam.
* **Adaptacyjny HUD:** Automatyczne skalowanie poziomu szczegółów (LOD) obiektów w zależności od dystansu.
* **Wspomaganie wizualne:** Pełnoekranowe celowniki, efekt paralaksy 3D oraz wizualizacja dystansu.
* **Wielowątkowe sterowanie:** Obsługa klawiatury w tle, zapewniająca płynne animacje (30 FPS) niezależnie od działań użytkownika.

## Wymagania

* Python 3.7+
* Terminal z obsługą **TrueColor** (np. Windows Terminal, VS Code Terminal, iTerm2, Alacritty).
* Zalecane wymiary okna: minimum 100x40 znaków.

## Instalacja

1.  Pobierz plik `rich_docking.py`.
2.  Zainstaluj wymagane biblioteki:

```bash
pip install rich readchar