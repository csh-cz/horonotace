# Horonotace

*[Čeština](README.md) · English*

🔭 **Live gallery:** <https://csh-cz.github.io/horonotace/> · **live editor** (YAML → SVG in the browser): <https://csh-cz.github.io/horonotace/editor.html>

A notation for the schematic description of complete mechanical clock movements — drive,
gear trains, escapement, oscillator, striking work, and indication (display) elements.
The goal is a description that is at once **machine-readable** (suitable for AI work and
databases), **web-renderable** (SVG schematics), and **citable in scholarly text**.

The project is developed in the context of the Czech Horological Society (Český spolek
horologický, ČSH).

## Status

Version **0.1** — draft. The core is a structured data model (layer A, YAML + JSON
Schema). The **0.2** and **0.3** extensions (drafts) only add; older files stay valid.
The rendering layers exist as **prototypes**: **C** gear elevation, **D** dial
face, **E** gear front view (wheels as circles). A linear "terse" notation (layer **B**,
e.g. `96/12-96/12-90/12-Kk30-Ko`) is a **draft** with a reference canonicaliser — see
[spec/vrstva-b.md](spec/vrstva-b.md) (Czech only for now). Overview of the layers: [spec/horonotace-0.1.md](spec/horonotace-0.1.md); the
reviewer-facing specification (Czech): [spec/specifikace.md](spec/specifikace.md), English:
[spec/specification.en.md](spec/specification.en.md).

## Why it exists

A thorough survey ([docs/reserse-prior-art.md](docs/reserse-prior-art.md), in Czech)
showed that **no formal, machine-readable notation for describing complete mechanical
clocks exists**. There are only partial, unconnected conventions: train-count arithmetic,
block "group" schematics (Martínek & Řehoř 1964), German Schlagwerk taxonomy, the ISO
2203/3952 drawing standards, terminological standards (ISO 6426, Getty AAT), and caliber
databases without an open schema. None of them describes a whole movement as a
validatable, renderable, computable graph. Horonotace fills that gap.

## Repository structure

| Path | Contents |
|---|---|
| [spec/specifikace.md](spec/specifikace.md) / [spec/specification.en.md](spec/specification.en.md) | Reviewer-facing specification v0.1 + `spec/specifikace.docx` |
| [spec/horonotace-0.1.md](spec/horonotace-0.1.md) | Technical model — layers, data model, computations |
| [spec/slovnik-typu.md](spec/slovnik-typu.md) | Controlled vocabulary `typ`/`role`/`druh` (cs/en/de) |
| [schema/horonotace.schema.json](schema/horonotace.schema.json) | JSON Schema (draft 2020-12) for validation |
| [examples/](examples/) | Working examples (tower clock, Italian clock, Prague Orloj, Táborský 1570, the Jakub Čech clock of 1525, invented examples of a planetary train and a take-off) |
| [tools/](tools/) | Renderers: `render_svg.py` (C), `render_dial.py` (D), `render_front.py` (E), `render_prehled.py` (overview of assemblies), `symboly.py` (symbol sheet); `periody.py` (arbor periods as exact fractions and a check of links between files); `terse.py` — layer B canonicaliser and parser; `styly.py` (render styles web / print / colour print / slides); `check.py` (example validation and render regression against `render/` and the style samples), `overlaps.py` (overlapping labels in SVG), `spec_docx.py` (Word copies of the specification via pandoc) |
| [render/](render/) | Generated SVG schematics and the symbol sheet; [render/styly/](render/styly/) samples of the print, colour print and slides styles |
| [docs/](docs/) | Symbols, escapements, striking regulation, Oechslin/Roegel, prior-art survey |

## Render styles

The renderers of layers C, D, E and the symbol sheet take their appearance from the shared
module [tools/styly.py](tools/styly.py). The style is chosen with `--styl=`:

| Style | For | Look |
|---|---|---|
| `web` (default) | web, gallery | serif type on cream paper, muted colour palette |
| `tisk` (print) | printed publication | technical style: thin sans-serif type (weight 300), thinner lines, hairline auxiliary lines, grey tones only for black-and-white print; in layer E the trains differ by line type (solid, dashed, dotted …) as well as by tone |
| `tisk-barva` (colour print) | colour printing | the same technical style as `tisk` (type, lines, white paper), but the colours of the trains, tubes and dial stay as in `web`; the trains differ by colour, so they need no line types |
| `clanek` (article) | a small figure in an article | black and white like `tisk`, but with labels and symbols large enough to read when the figure is reduced to a text column (smallest label around 7 pt at 16 cm width); no title or legend, going and striking trains side by side in layer E |
| `prezentace` (slides) | PowerPoint, projector | larger type and symbols, heavy lines, high contrast on white; on a slide 1920 px wide the smallest label is at least 20 px and the thinnest line at least 2.5 px |

```
python3 tools/render_svg.py examples/cech-1525.yaml out.svg --styl=tisk
python3 tools/render_dial.py examples/cech-1525.yaml out.svg --styl=tisk-barva
python3 tools/render_front.py examples/cech-1525.yaml out.svg --lang=en --styl=prezentace
python3 tools/symboly.py --styl=prezentace --sheet out.svg
```

For legibility the `prezentace` style leaves out secondary labels: the legend of symbols (C, E),
the stamp (all layers), the explanatory subtitle (D, E, symbol sheet), the note on the plate
outline (E), the small degree numerals on the zodiac ring and the "ore francesi" ring caption
(D) and the "no tooth counts" note (C). Layer E keeps the colour key of the trains. Without the
switch the `web` style is drawn. Style samples are in
[render/styly/](render/styly/) (Jakub Čech 1525, the simple weight-driven movement, the symbol
sheet); the live editor draws the other examples (style picker next to the language).

In every style a label has a halo about half an em wide in the colour of the ground under
it: the paper in layers C and E, the ring in layer D. Lines and outlines running through a
label therefore stop at its letters. Ring outlines, marks and hands stay above the halo. In
layer E labels are, in addition, kept off the foliot arm, the hammer arms and the trigger
arrows.

## Scope (v1)

Covers **tower**, **table/wall/longcase** interior movements, and **astronomical clocks /
astronomical dials (orloj)**. Deliberately does not (yet) address pocket/wristwatch
movements or caliber databases.

## Licence

- **Code and schema** (`tools/`, `schema/`): [EUPL-1.2](LICENSES/EUPL-1.2.txt)
- **Documentation, examples, generated schematics** (`docs/`, `spec/`, `examples/`, `render/`, `README.md`): [CC-BY-4.0](LICENSES/CC-BY-4.0.txt)

© David Knespl / Czech Horological Society. The repository is
[REUSE](https://reuse.software/)-compliant (see `REUSE.toml`); see also [LICENSE.md](LICENSE.md).
