![demo dec2cyrs](img/demo.jpg)

# dec2cyrs: Cyrillic numerals converter

Convert decimal numbers to Cyrillic (Church Slavonic) numerals and back. The
project has two parts that follow the same rules:

| Part | File | What it is |
| --- | --- | --- |
| Website | `index.html` | A single static page (no build step, no server) with a letter keyboard, history, themes, 12 interface languages and a numeral seal. Ready for GitHub Pages. |
| Command-line script | `dec2cyrs.py` | A dependency-free Python 3.8+ script and importable module. Tests are in `test_dec2cyrs.py`. |

Supported range: **1 to 9 999 999 999**.

## How the numerals are written

- Units `авгдєѕзиѳ` (1-9), tens `іклмнѯѻпч` (10-90), hundreds `рстуфхѱѡц` (100-900).
- 11-19 put the units letter first: `аі` = 11, `єі` = 15.
- Thousands use the thousands sign `҂` before every letter: `҂л҂в` = 32 000, `҂вкѕ` = 2026.
- From 10^6 a letter is followed by a combining sign (U+0489, U+A670, U+A671, U+A672 for 10^6 to 10^9).
- The titlo (U+0483) goes over a single-sign numeral, otherwise before the last sign: `є҃і`.
- Output always uses the **small-count** notation described above.

### Small count and great count

Historically the same signs have different values in the small and the great
count. The circled letter (тьма, U+20DD) is 10 000 in the small count and
1 000 000 in the great count. Because a numeral does not say which count it
uses, both tools handle it explicitly:

- Numerals without the circled letter are read by the small count. The other
  large-number signs would exceed the supported range in the great count.
- A numeral with the circled letter is shown with **both** readings.
  The website prints two results; the script prints both lines or lets you pick
  one with `--count small|great`.
- Numerals from 10^6 carry a note that they use small-count signs.

### Byzantine years

When a number looks like a year AD (1000-2100) or a Byzantine year (5510-7600),
a note shows the corresponding years with the Cyrillic numeral in parentheses.
The Byzantine year starts on 1 September, so one year AD overlaps two Byzantine
years (AD + 5508 from January to August, AD + 5509 from September to December).
For example, 2026 is 7534 (`҂зфлд`) or 7535 (`҂зфлє`).

## Website

### Features

- Automatic direction: type a number or a Cyrillic numeral, the result updates live.
- Numbers above 9 999 999 999 cannot be typed or pasted; invalid input turns the
  field red, shakes it and shows the reason under the field.
- Letter keyboard for characters that are hard to type (`ѳ`, `ѯ`, `҂`, marks).
  Sign keys are enabled only where a sign is valid.
- Per-sign breakdown of every result and a titlo switch.
- History of the last 12 entries (tap to reuse), can be hidden; clearing it in
  the settings asks for confirmation. The last number is also kept in a cookie.
- Numeral seal: one ring per decimal place of the number, the letters used by
  the number are highlighted in red; defaults to the current year; saved as SVG.
- Interface in English, Ukrainian, Belarusian, Russian, Bulgarian, Macedonian,
  Serbian, Montenegrin, Rusyn, Croatian, Czech and Slovak. The language is taken
  from the browser, can be changed in the settings, or forced with `?lang=xx`.
- Light and dark themes; "Auto" follows the system setting.
- Keyboard: `Up`/`Down` change the number, `Enter` copies the result, `Esc` clears the field.

### Deploying on GitHub Pages

1. Put `index.html` in the repository root (or in `/docs`).
2. Replace `YOUR-USERNAME` (and the repository name, if it is not `dec2cyrs`) in
   the canonical link, the `hreflang` links, `og:url` and the JSON-LD block.
3. Enable Pages in the repository settings (Settings > Pages).
4. Add the site to Google Search Console and request indexing.

Search metadata is in the page head: title, description, canonical URL,
Open Graph, a `WebApplication` JSON-LD block and `hreflang` alternates for the
languages that have a two-letter code. The static description is in English;
other languages are applied by the page script.

### Data and privacy

Everything runs in the browser. There is no analytics and no server. Stored locally:

| Where | Key | Content |
| --- | --- | --- |
| Cookie (1 year, `SameSite=Lax`) | `cyrLast` | Last entered value |
| `localStorage` | `cyr-hist` | History |
| `localStorage` | `cyr-lang`, `cyr-theme`, `cyr-prefs` | Language, theme, small preferences |

The only external requests are the fonts: Noto Sans and Ponomar from Google Fonts.

### Seal files

The saved SVG is standalone. It references Ponomar through a Google Fonts
`@import`, so it renders correctly when opened in a browser; editors and
`<img>` embedding may fall back to another font. The CLI option
`--no-font-import` produces an SVG without external references.

## Command-line script

Requires Python 3.8 or newer and nothing else.

```text
python dec2cyrs.py [options] [VALUE ...]
```

The direction is detected automatically: a decimal number is encoded, anything
else is decoded as a Cyrillic numeral. Separators in numbers are ignored
(`9 999`, `9,999`, `9_999`).

| Option | Description |
| --- | --- |
| `-t`, `--titlo` | Add a titlo to Cyrillic output |
| `-c`, `--count {auto,small,great}` | How to read the circled letter when decoding (default `auto`: print both readings) |
| `-b`, `--breakdown` | Also print every sign with its value |
| `-q`, `--quiet` | Do not print notes |
| `-s`, `--seal FILE` | Write a numeral seal as SVG (`-` for stdout); takes at most one value, defaults to the current year |
| `--caption TEXT` | Caption under the seal (default `Generated by dec2cyrs`) |
| `--no-font-import` | No Google Fonts reference in the SVG |
| `-V`, `--version` | Show the version |

Pass `-` as the only value to read one value per line from standard input.

```console
$ python dec2cyrs.py 2026
҂вкѕ
$ python dec2cyrs.py -t 15
є҃і
$ python dec2cyrs.py ҂вкѕ
2026
$ echo 2026 | python dec2cyrs.py -q -
҂вкѕ
$ python dec2cyrs.py --seal seal.svg 1340
```

Results go to **stdout**; notes (Byzantine years, count warnings, spelling
hints) go to **stderr**, so the output is safe to pipe. Exit codes: `0` success,
`1` at least one value was invalid (the others are still processed), `2` usage
error or no arguments.

### Use as a module

```python
from dec2cyrs import dec2cyrs, cyrs2dec, read_numeral, seal_svg

dec2cyrs(2026)                    # '҂вкѕ'
dec2cyrs(15, use_titlo=True)      # 'є҃і'
cyrs2dec("҂вкѕ")                   # 2026
cyrs2dec("а\u20dd", "great")      # 1000000
open("seal.svg", "w", encoding="utf-8").write(seal_svg(2026))
```

### Tests

```console
python -m unittest -v
python -m doctest dec2cyrs.py
```

## Known limitations

- The great count is supported only for the circled letter; other large-number
  signs have great-count values far beyond the supported range.
- Some marks (U+0488, U+0489, U+A670-U+A672, U+20DD) depend on font support;
  Ponomar covers them.
- Interface strings for Rusyn and Montenegrin have not been reviewed by native speakers.

