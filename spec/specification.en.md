# Horonotace — a notation for describing clock movements

*[Čeština](specifikace.md) · English*

### Specification v0.1 · working draft for review

| | |
|---|---|
| **Status** | Draft — for expert review |
| **Date** | 22 June 2026 |
| **Author** | David Knespl (Czech Horological Society) |
| **Intended for** | conservators, museum curators, clockmakers and researchers, for comment |
| **Contact for comments** | see §13 |

---

## 0. Overview

**Horonotace** is a proposed way to **record an entire clock movement in a uniform,
machine-readable form** — drive, gear train, escapement, oscillator, striking work,
indication elements — so that from the same record one can:

1. **draw a schematic diagram** of the movement (a kinematic diagram) as well as a front
   view of the dial,
2. **compute** the gear ratio, the beat count, and where applicable the error of an
   astronomical indication,
3. **cite** it in scholarly text and store it in a collections database.

The goal is something like "musical notation" or a "chemical formula" for clock
movements: an unambiguous, economical and shareable description that today is **missing**
(§3).

**What we need from you:** please review in particular the **terminology** (§9), the
**faithfulness of the construction description** (§5–6) and the **scope** (§2), and tell
us what is missing, what is named incorrectly, and whether you would use such a record in
your own practice. Specific questions are in §12. The complete notation (vocabulary,
model, example) is in §8.

---

## 1. Motivation

Today we describe clock movements either in **free text** (inconsistent, not convertible
to computation), or with a **technical drawing** (precise, but laborious and not
machine-readable), or with a **photograph** (which shows the state, not the function).
For collection records, conservation documentation and comparative study, a **middle
layer** is missing: a concise formal description of the *function and topology* of the
movement — what drives what, how many teeth each has, how it strikes, what it indicates.

Established notations from other fields serve as inspiration: **SMILES** in chemistry (a
linear encoding of a molecule), **PGN** in chess, **MEI/ABC** in music. All of them
separate *substance* from *rendering* and are readable by both human and machine
(references §14).

## 2. Scope — what the notation describes and what it does not

**Covered** (by intent): **tower clocks** (both birdcage/posted and flatbed frames);
**table, wall and case** interior movements (plated); **astronomical clocks and
astronomical dials** (astrolabe, calendarium, planetary indication).

**Not yet covered** (out of scope for v0.1): pocket and wristwatches, purely
electric/quartz movements, manufacturing/workshop drawings (tolerances, materials,
ironwork).

**Two levels of detail** — the description need not be complete: a **block level** (only
the functional trains and the flow between them, when the details of the wheels are
unknown) and a **wheel level** (individual wheels and pinions with tooth counts). Only
what is documented can be described; the undocumented is not invented.

## 3. State of the art — why we are doing this

A review showed that a **formal, machine-readable notation for a *whole* clock movement
does not exist**. There are only partial means:

- **mechanical kinematic diagrams** — the international standard **ISO 3952** defines
  graphical symbols for kinematic diagrams of mechanisms; in Czech engineering practice
  "kinematic diagrams" (Reuleaux, Artobolevsky — references §14). These address
  mechanisms in general, not the clock's train as a whole (escapement, striking,
  astronomical indication).
- **horological literature** describes *individual* aspects (formulae for the beat count,
  catalogues of escapements) in text and drawing, not in a uniform format.
- **Ludwig Oechslin** uses in his books (notably *Priestermechaniker*, 1996) his own
  **graphical discipline** — the "elevation between the plates": horizontal lines =
  plates, verticals = arbors, a bracket with a number = a wheel with its teeth, a
  horizontal = mesh, named outputs = indications. It is not a formalism, more a
  consistent draughting convention.

Horonotace fills this gap: it joins the **mechanical kinematic diagram** (ISO 3952) with
**horological glyphs** and Oechslin's elevation into a single, computable format.
Details: [docs/oechslin-roegel.md](../docs/oechslin-roegel.md),
[docs/reserse-prior-art.md](../docs/reserse-prior-art.md).

## 4. How the notation is organized — five layers

We deliberately separate **substance** from **rendering**. Everything else is generated
from a single source description.

| Layer | What it is | For what | Status |
|---|---|---|---|
| **A — model** | a structured record of the movement (a text file) | source of truth; computed from | done in v0.1 |
| **B — linear notation** | a short string for text/citation, e.g. `96/12-96/12-90/12-Kk30-Ko` | writing by hand, into an article | draft ([vrstva-b.md](vrstva-b.md), Czech) |
| **C — gear elevation** | a schematic **side** view of the movement | "how the movement is assembled" (axially) | prototype |
| **D — dial view** | a schematic **front** view of the dial | "what is indicated and how" | prototype |
| **E — front view of the gear train** | wheels as **pitch circles** | planar arrangement of the arbors (depthing) | prototype |

Layers C and E are **two orthographic projections of the same movement** (from the side
and from the front).

Layer A is a **graph** (a network), not a tree — the gear train and the coupling of the
going and striking trains form loops. Neither the conservator nor the curator has to
write layer A by hand; the goal is a convenient form/tool. This specification describes
it so that it is clear *everything* the record captures.

## 5. What the description is made of

A movement is made up of five kinds of data:

- **elements** — everything physical: wheels, pinions, escape wheel, anchor, pendulum,
  drums, weights, hammers, bells, hands, levers… Each has a **type** (from a controlled
  vocabulary, §8.6) and, depending on the type, further fields (a wheel has `zuby`, a
  drum has `prumer` and `otacky`).
- **arbors** — *axes*. Coaxial elements (a wheel + pinion on the same axis) share an
  arbor; a mesh arises between elements on **different** arbors. This also includes
  **concentric tubes** (Sun / Moon / zodiac hands stacked above one another).
- **links** — *edges* between elements: gear mesh, drive, motion flow, striking release,
  locking, indicator drive.
- **trains** — functional blocks (drive, going train, escapement, oscillator, striking
  train, motion work/indication, complication).
- **construction** — the type of supporting structure: **plates**, **birdcage/posted
  frame**, **flatbed frame**.

> **An important distinction:** the abstract network (elements–arbors–links) is
> *independent* of the frame type. The construction type affects **only the spatial
> rendering**, not the computation of the gear ratios.
> **Tower clocks have a frame** (birdcage/posted or flatbed); the wheels are mounted in
> the frame's uprights and cross-bars — **not between plates** as in interior movements.
> Complications (moon phase, calendarium) are usually **on the dial side, outside the
> frame** — the notation can tell this apart.

## 6. How to read the movement diagram (layer C)

Layer C draws the movement **from the side** as a kinematic diagram in the spirit of
Oechslin's elevation:

- **a vertical line = an arbor (axis);** colour distinguishes the individual paths /
  trains.
- **a horizontal segment = a wheel or pinion;** length **proportional to the tooth
  count**, the number by the segment = the tooth count.
- **two segments one above the other on adjacent arbors that touch = a mesh.**
- **a black square** on an arbor = a fixed connection of the wheel to the axis.
- the **frame** is a rectangle around the gear train; a **dashed dividing line** separates
  off the *dial side* (complications outside the frame).
- the **escape wheel** = a segment with **saw-tooth ends** (or **dots** for a pin-wheel
  escapement), with the **anchor** above it, and a label *krok: <type>* to the right.
- **striking control** (levers) is drawn **right by its wheel** ("in-situ" layout); a
  **dashed edge with an arrowhead** = release (the arrow points at what is released), a
  **dotted one with a lock symbol** = locking.
- **hammer and bell**: the bell stands right at the hammer head; the release runs from the
  pin to the hammer pivot and from the hammer head to the bell.
- the **plates** of the movement (without a frame) are two horizontal lines labelled
  *deska* (*plate* in English).
- **winding** on the winding arbor: **winding square + winding crank + ratchet wheel with
  pawl**.
- below hangs the **weight** on a cable from the **drum**; the **pendulum** is indicated
  below the escapement.

**Example — a typical tower movement** (going + striking, flatbed frame):

![Elevation of a tower movement](../render/vezni-jici-bici-en.svg)


On the left the red **going train** (great wheel 96 → center wheel 96 → third wheel 90 →
escape wheel 30, seconds pendulum, anchor escapement); on the right the green **striking
train** (96 → 84 → pin wheel 48 → fly, count wheel). The striking-control levers sit by
their wheels; at the top, on both great-wheel arbors, crank winding. The tooth counts
here are **illustrative** for a common 19th-century movement, but the going-train ratio
yields a real seconds pendulum.

## 7. Dial view (layer D)

The elevation shows the *mechanics*, not **how the indication looks from the front**.
Layer D draws a schematic front view. It has three templates: **concentric scales**
(rings of hours, minutes, calendar), a **stereographic astrolabe** (astronomical
clocks) and, since version 0.2 (draft), **rings from the model** — a dial described by
the `prstence` field is drawn to scale from the rim to the centre. The dial's `sablona`
field chooses the template; without it the template is guessed from the indication
names. In the ring template the labels have a halo in the colour of their ring, so
dividing lines stop at the letters; ring outlines, marks and hands stay above them.

**Example — an imaginary Italian tower movement, concentric dial:**

![Concentric Italian dial](../render/italske-vezni-cifernik-en.svg)

Concentric scales: the outer 24 **Italian hours** (I…XXIV from sunset), the middle 12
**French hours**, the inner minute scale; a long Italian hand + a minute hand.

**Astrolabe (astronomical clock).** For astronomical clocks, layer D constructs the
astrolabe geometrically correctly as a **stereographic projection**. Note the
convention: the Prague astronomical dial is projected **from the north pole** (unlike the
common European astrolabe, from the south pole) — the radius of the declination circle is
`r(δ) = r_E·tan(45°+δ/2)`, so the **Tropic of Cancer is the outer (largest) one, the
Tropic of Capricorn the inner one**; the ecliptic is an eccentric circle tangent to both
tropics, and both the horizon and twilight (−18°) are eccentric circles for the given
geographic latitude. (A specific existing movement — e.g. an astronomical dial — is
deliberately not given here as a model dial; the template is generic.)

## 7b. Front view of the gear train (layer E)

The elevation (C) shows the *axial* stacking, the dial (D) the *front indication*. A
third projection — the **front view of the gear train** — draws the wheels as **pitch
circles** and shows the *planar* arrangement of the arbors: where they sit, how the
wheels overlap. It is the counterpart of the conservator's **depthing plan**. It is read
as follows:

- **a circle = a wheel** (radius ∝ tooth count); **coaxial wheels share a center**
  (arbor/axis) — for astronomical clocks the astrolabe thus naturally appears as
  concentric rings,
- **the touching of two circles = a mesh** (a dashed connector = the mesh axis, a small
  ring = the point of mesh),
- the **escape wheel** has a saw-tooth rim; a **pinion** is a small solid ring; **• = an
  arbor**.

Two modes:

- **schematic** (without new data) — the arbor positions are computed from the tooth
  counts (constant module; separate movements, e.g. going and striking, are drawn one
  below the other),
- **faithful (depthing plan)** — when each toothed arbor has a `poloha: [x, y]` field
  (mm), it is drawn according to the actual measured positions and diameters
  (`roztecny_prumer`, `vnejsi_prumer`; where missing, from the module of the movement).
  The levels of the movement (between the plates × under the dial) get panels of their
  own at the same scale; an arbor parallel to the plates is drawn edge-on, and ratchets,
  pins and star wheels unlike meshing wheels. The renderer reports the largest deviation
  of touching circles from the centre distance.

**Release of the striking.** The hammer is turned by the `spousteni` links: its head
points at the bell, its tail reaches the pin that lifts it, and its label reads *hammer
(lifted by the pin)*. A single pin sits on the rim of its wheel on the hammer's side.
Where the parts do not touch, a dashed release arrow runs between them.

**Labels** go to a free place clear of other labels and of the foliot arm, the hammer
arms and the release arrows; a paper-coloured halo (about half an em) breaks the wheel
outlines and connectors that run through a label.

**Example — a tower movement (going train above, striking train below):**

![Front view of the gear train of a tower movement](../render/vezni-jici-bici-front-en.svg)

Prototype: `tools/render_front.py`.

### 7c. Render styles

Layers C, D, E and the symbol sheet are drawn in four styles by purpose: `web` (gallery,
cream paper), `tisk` (black-and-white print: thin sans-serif type, grey tones, the trains
in layer E told apart by line type as well), `tisk-barva` (colour print: the technical
style with the train colours) and `prezentace` (projector: larger type and symbols, heavy
lines, high contrast, no secondary labels). Neither the notation nor the model changes
with the style; only the look does. An overview and the commands are in the
[README](../README.en.md#render-styles), samples in [render/styly/](../render/styly/).

---

## 8. The complete notation

This chapter contains the **complete notation record**: the file structure, the
vocabulary and a full example. The format is textual (YAML), validated against a JSON
Schema ([schema/](../schema/)).

### 8.1 File structure

```yaml
horonotace: "0.1"
hlavicka:  { … }     # metadata, citation (§8.2)
stroj:
  konstrukce: { … }  # frame or plate construction
  ustroji: [ … ]     # level 1: assemblies
  prvky:   [ … ]     # level 2: wheels, pinions, escapement, pendulum, bells, hands…
  hridele: [ … ]     # shared axes (coaxial elements)
  vazby:   [ … ]     # edges: mesh, flow, release, locking, power source, drive
```

### 8.2 Header (`hlavicka`, citation)

```yaml
hlavicka:
  nazev: "Tower clock, church of St …"
  autor: "Jan Prokeš ze Sobotky"   # maker / firm
  misto: "Sobotka"
  datace: "1868"                    # year or range “1860–1870”
  typ: vezni                        # vezni|stolni|nastenne|skrinove|astronomicke|orloj|jine
  inv: "H-1234"                     # inventory number
  sbirka: "Hodinárium ČSH"
  wikidata: Q729370                 # optional (CIDOC CRM also planned)
  pozn: "…"
```

### 8.3 Element (`prvky[]`)

Everything physical is a typed element. The common fields are `id`, `typ`; further fields
depend on the type (the model is extensible).

```yaml
- id: stredni-kolo
  typ: kolo
  role: minutove       # functional role (optional)
  ustroji: jdouci      # membership of a level 1 assembly
  zuby: 96             # for wheels and pinions
  pozn: "carries the minute hand"
```

### 8.4 Arbor (`hridele[]`) — a shared axis

```yaml
- id: h-stredni
  nese: [p-stredni, stredni-kolo]  # wheels and pinions on this arbor
  perioda: "1 h"                   # time for one turn (optional)
- id: h-slunce
  osa: os-astrolab                 # concentric tubes (Stützrohr) on a common axis →
  nese: [kolo-slunce, rucka-slunce] #   layer C stacks these in a single column
  poloha: [0, 0]                   # optional: actual position in the plate [x, y] in mm →
                                   #   used in the front view (layer E) for accurate depthing
```

### 8.5 Links (`vazby[]`) — edges

```yaml
- { typ: zaber, z: stredni-kolo, do: p-treti }   # ratio = zuby(z)/zuby(do)
```

| `typ` | Meaning | `z` → `do` |
|---|---|---|
| `pohon` | the drive spins the first wheel | drive → wheel |
| `zaber` | gear mesh | driving → driven (wheel or pinion) |
| `tok` | flow of force/motion between trains (level 1) | train → train |
| `spousteni` | the going train releases the striking; a lever frees a lever (let-off / actuation) | element/train → element/train |
| `blokuje` | a member locks/blocks another (the striking-work lock, a pawl) | lever/wheel → train/element |
| `pohani` | the train drives an indication element | element → hand/indication |
| `spojka` **[0.2]** | a coupling without meshing (`druh`: `rohatka`, `treci`, `pevna`) | element → element |

### 8.5a Additions in 0.2 (draft)

Version **0.2 (draft)** only adds; every file valid for 0.1 stays valid and no existing
field changes its meaning. A file that uses the new means states `horonotace: "0.2"`.
The trigger was the table clock by Jakub Čech (1525,
[examples/cech-1525.yaml](../examples/en/cech-1525.yaml)), which 0.1 could not describe
without improvisation. For the vocabulary values see [slovnik-typu.md](slovnik-typu.md)
(items marked **[0.2]**).

| Where | Field / value | Meaning |
|---|---|---|
| `hlavicka` | `funkce: [slug, …]` | functions of the clock (e.g. `astronomicke`, `hodinovy-signal`) |
| `konstrukce` | `pohled: zepredu \| zezadu` | the side the `poloha` plan is seen from (x right, y up, origin at the centre of the plates, mm) |
| `ustroji` | `pohon: vlastni \| odvozeny` | a train without its own power (e.g. a signal driven by the going train) |
| element | `zuby_nejistota` | ± on a tooth count |
| element | `ozubeni: celni \| pricne \| korunove \| rohatkove \| koliky \| hvezdice` | kind of toothing; `rohatkove` = saw teeth that do not mesh |
| element | `ulozeni: pevne \| treci \| volne` | how a wheel sits on its arbor (fixed, friction, loose) |
| element | `roztecny_prumer`, `vnejsi_prumer`, `delka`, `zavity` (numbers, mm) | dimensions for faithful drawing |
| element | `material`, `poloha: [x, y]` | material; position of an element off any arbor (hammer, bell) |
| element | new types `struna-snekova`, `zarazka-natahu`, `koliky`, `hvezdice`; roles `pricne`, `vlozene` | fusee gut line, fusee stop, pins, star wheel, contrate and intermediate wheel |
| indication | `cte: {stupnice, ukazatel}`, `nastaveni: rucni \| strojem`, `cil` | what an indication reads (scale on one carrier, pointer on another), how it is set, target period |
| indication | `druh: aspekty` | aspect figure (trine, square, sextile, opposition) |
| dial | `sablona: prstence \| astrolab \| koncentricky \| kalendar` | the model, not a guess from names, chooses the layer-D template |
| dial | `prstence: [{druh, vnejsi, vnitrni, pohyb, …}]` | rings from the rim to the centre: hours, degrees, zodiac, inscriptions, lunation, aspects, disc, pointer, hand |
| degree ring (`stupne`) | `stupnice_zapadu: true` | on the degree ring touching the outer edge of the zodiac, two rows of Latin sign initials for setting Italian hours replace the divisions over Gemini and Cancer |
| arbor | `smer: kolma \| rovnobezna`, `azimut`, `vyska` | an arbor parallel to the plates (e.g. of a crown wheel): direction in degrees from +x, height above the dial-side plate |
| link | `typ: spojka` + `druh: rohatka \| treci \| pevna` | a coupling of two elements without meshing (ratchet and click, friction, fixed) |
| link | `zaber` + `druh: krokovy` | stepped transmission (a pin advances a star wheel by one ray) |
| link | `uhel`, `pres` | angle between the axes of a mesh (contrate wheel 90°); the flexible member the drive runs over (gut line, chain) |

The renderers use the new data as follows: **C** draws a crown wheel as the escape wheel
of a verge escapement with the verge and foliot, the motion work under the dial beyond the
frame (the same arbor joined by a dashed line), a ring for a wheel held by friction and a
dashed stepped transmission; **D** draws the `prstence` template from the list of rings,
to scale, with a legend from the rim to the centre; **E** draws a faithful plan from the
true diameters, the levels (between the plates × under the dial) in separate panels, an
arbor parallel to the plates edge-on, and ratchets, pins and the star wheel unlike
meshing wheels.

### 8.5b Additions in 0.3 (draft)

Version **0.3 (draft)** again only adds: 0.1 and 0.2 files stay valid and no field changes
its meaning. A file that uses the new means states `horonotace: "0.3"`. New are planetary
trains, the worm, bevel wheels and internal gearing, members that do not turn full circle
(lever, sector, cam), links between files and the certainty of a datum. For the vocabulary
values see [slovnik-typu.md](slovnik-typu.md) (items marked **[0.3]**).

| Where | Field / value | Meaning |
|---|---|---|
| arbor | `unasec: <arbor id>` | the arbor is carried by the arm that turns with the named arbor (planetary train); `perioda`, `smysl` and `pohyb` are then **relative to the arm** |
| arbor | `pohyb`: `otacivy` · `pevny` · `kyvavy` | turns (default), stands still (fixed wheel), only rocks (lever, sector) |
| arbor | `smysl`: `po-smeru` · `proti-smeru` | sense of rotation (clockwise, counter-clockwise) seen according to `konstrukce.pohled` |
| element | `typ: sroub-bez-konce` + `chody` | worm; ratio = number of starts : teeth of the worm wheel |
| element | `ozubeni`: `snekove` · `kuzelove` · `vnitrni` | worm wheel, bevel wheel, internal gearing (the mesh keeps the sense of rotation) |
| element | `typ: rameno`, `segment`, `vacka`, `paka`, `kladka`, `lano`, `hraci-valec` | arm of a planetary train, toothed sector, cam, lever, pulley, pulling member (rope, cord, wire), pin barrel |
| sector | `zuby`, `zuby_segmentu` | `zuby` = number for the full circle (so that the ratio holds), `zuby_segmentu` = how many the sector has |
| element | `typ: vstup` + `odkud`, `typ: vystup` + `kam` | motion from another movement and to another movement; the link is `{ soubor, prvek }` with a path relative to the file |
| assembly | `soubor`, `popis`, `misto: [column, row]` | link to the detailed record, a short note and the place in the overview of assemblies |
| element, arbor, link, assembly | `jistota`: `dolozeno` · `odvozeno` · `predpoklad` · `chybi`, `doklad` | how certain the datum is (documented, derived, assumed, missing in the source) and what documents it (free text) |
| dial | ring `druh: minuty`, `pocet`, `cislovani` | minute divisions; a number every `cislovani` divisions (default 5, 0 = no numbers) |

**Planetary trains.** The arm and the wheels that travel with it are described by the
arbors, not by a special kind of mesh:

```yaml
hridele:
  - { id: h-rameno, nese: [vstup, rameno], perioda: "1 d", smysl: po-smeru }
  - { id: h-pevna,  nese: [pevne], pohyb: pevny }                  # stands still, the wheels roll on it
  - { id: h-rocni,  unasec: h-rameno, nese: [rocni], perioda: "365 d", smysl: po-smeru }
```

A mesh is judged in the frame of the arm (Willis' rule), and *absolute speed = speed
relative to the arm + speed of the arm*. The annual wheel of the example turns once in
365 days relative to the arm and once in 365/366 of a day relative to the frame. This is
computed in exact fractions by `tools/periody.py`, which also reports a contradiction
between the tooth counts and a stated period, and a link that leads nowhere.

**Limits.** The sense of rotation behind a bevel or worm mesh does not follow from the
tooth counts, so it is written down (`smysl`); without it the absolute period has two
possible values. The motion of rocking members (a lever on a cam, a sector) is not
computed. The notation does not describe the shape of a cam.

**Drawing.** **C** draws the arm as a frame inside the plates that carries its arbors,
a fixed wheel with hatching and the label "fixed", the worm, bevel wheels, internal
gearing, the sector, the lever, the cam, and an input or output as an arrow with a link to
the file; several trains of one movement stand side by side. **D** can draw a minute ring.
**E** draws the arm as a band and the sector as a wedge; it unfolds meshes at 90° into the
plane, so the position of the wheels behind them is schematic only. The **overview of
assemblies** (`tools/render_prehled.py`) is a new drawing of level 1: assemblies as boxes,
flow and let-off as arrows, certainty shown by the line type.

Examples with invented tooth counts:
[ukazka-rozvod.yaml](../examples/en/ukazka-rozvod.yaml),
[ukazka-planetova.yaml](../examples/en/ukazka-planetova.yaml) and
[ukazka-prehled.yaml](../examples/en/ukazka-prehled.yaml).

![Elevation of a planetary train](../render/ukazka-planetova-en.svg)

![Overview of assemblies](../render/ukazka-prehled-ustroji-en.svg)

### 8.6 The complete controlled vocabulary

The `typ`/`role`/`druh` values are **anchored to the horological glossary** (sources
§14). The slug is ASCII without diacritics; the Czech term is the preferred form from the
glossary.

**Drive and winding**

| `typ` | cs | en | de |
|---|---|---|---|
| `zavazi` | závaží | weight | Gewicht |
| `buben` | lanový buben (`prumer`,`otacky`,`lano`) | drum | Trommel |
| `pero` | péro tažné | mainspring | Zugfeder |
| `perovnik` | perovník | mainspring barrel | Federhaus |
| `snek` / `zavitek` | závitek / šnek | fusee | Schnecke |
| `retizek-snekovy` | řetízek šnekový | fusee chain | Schneckenkette |
| `rohatka` | rohatka | ratchet wheel | Sperrad |
| `zapadka` | západka | pawl / click | Sperrklinke |
| `klika` | natahovací klika | winding crank | Aufzugskurbel |
| `natahovaci-ctyrhran` | natahovací čtyřhran | winding square | Aufzugsvierkant |
| `klicek` | natahovací klíček | winding key | Aufzugschlüssel |

**Gear train** — `kolo` (+ `role`), `pastorek`, `cevkovy-pastorek`

| `role` (of `kolo`) | cs | en | de |
|---|---|---|---|
| `hlavni` | hlavní / hnací kolo | great wheel | Grundrad |
| `spodni` | kolo spodní / hřídelové | barrel wheel | Federhausrad |
| `minutove` | kolo minutové | center wheel | Minutenrad |
| `mezitimni` | kolo mezilehlé | third wheel | Zwischenrad |
| `sekundove` | kolo sekundové | fourth wheel | Sekundenrad |
| `kolickove` | kolíčkové kolo | pin wheel | Hebnägelrad |
| `stridne` | kolo střídné | minute wheel | Wechselrad |
| `hodinove` | kolo hodinové | hour wheel | Stundenrad |

| `typ` | cs | en | de |
|---|---|---|---|
| `pastorek` | pastorek (`zuby` = počet zubů pastorku) | pinion | Trieb |
| `cevkovy-pastorek` | cévkový pastorek | lantern pinion | Laternengetriebe |

**Escapement** — `krok` with a `druh` field (the escapement type, table below). The
escapement is composed of **component symbols** — escape-wheel types and anchor/pallet
types (for the mapping druh → components see [docs/kroky.md](../docs/kroky.md)):

- escape wheel: `krokove-kolo` (saw-tooth), `korunove-kolo` (crown — verge escapement),
  `kolickove-kolo` (pin-wheel — Amant), `cylindrove-kolo`;
- anchor / member: `kotva` (recoil), `kotva-grahamova` (deadbeat), `vreteno`,
  `kotva-pakova` (lever), `paleta-kolikova`, `cylindr`, `detent`, `paleta`.

| `druh` | cs | en | de |
|---|---|---|---|
| `vretenovy` | vřetenový krok | verge | Spindelhemmung |
| `kotvovy` | kotvový (vratný) krok | recoil anchor | Hakengang |
| `grahamuv` | Grahamův krok | deadbeat | ruhende Hemmung |
| `amantuv` | Amantův krok | pin-pallet (Amant) | Stiftenhemmung |
| `robertuv` | Robertův krok | Robert | älterer Stiftengang |
| `brocotuv` | Brocotův krok | Brocot | Brocot-Hemmung |
| `valeckovy` | válečkový / cylindrový | cylinder | Zylinderhemmung |
| `chronometrovy` | chronometrový krok | chronometer / detent | Chronometerhemmung |
| `volny-kotvovy` | volný kotvový (pákový) krok | lever | freie Ankerhemmung |
| `hippuv` | Hippův přerušovač | Hipp toggle | Hipp-Hemmung |

**Oscillator**

| `typ` | cs | en | de |
|---|---|---|---|
| `kyvadlo` | kyvadlo (`perioda`, `kompenzace`: `rostove`/`rtutove`/`invarove`) | pendulum | Pendel |
| `lihyr` / `foliot` | lihýř / foliot | foliot | Waag |
| `setrvacka` | setrvačka | balance | Unruhe |
| `vlasek` | vlásek | hairspring | Spirale |

**Striking train and control** — two systems: count-wheel (locking-plate) and
rack-and-snail. Documentation [docs/bici-regulace.md](../docs/bici-regulace.md).

| `typ` | cs | en | de |
|---|---|---|---|
| `zaverka` | závěrkové kolo | locking plate | Schloßscheibe |
| `pocitadlo` | počitadlo | count wheel | Schloßscheibe |
| `pocetnik` | početník | rack | Rechen |
| `stupnice` | stupnice | snail | Staffel |
| `srdcovka` | srdcovka | hoop wheel | Herzrad |
| `posuvka` | posůvka | gathering pallet | Schöpfer |
| `vypousteci-kolo` | vypouštěcí kolo | let-off wheel | Auslösescheibe |
| `vypousteci-paka` | vypouštěcí páka | lifting piece | Auslösehebel |
| `zaverna-paka` | závěrná páka | locking-plate detent | Einfallhebel |
| `zapadka-pocetniku` | západka početníku | rack hook | Sperrklinke |
| `sberaci-palec` | sběrací palec (= posůvka) | gathering pallet | Schöpfer |
| `vetrnik` | větrník | fly | Windfang |
| `kladivko` | kladivo | hammer | Hammer |
| `cimbal` / `zvon` | cimbál / zvon (`pocet`) | bell | Glocke |

**Motion work and indication**

| `typ` | cs | en | de |
|---|---|---|---|
| `cifernik` | ciferník | dial | Zifferblatt |
| `rucka` | ručka (`ukazuje`: `hodiny`/`minuty`/`vteriny`/`datum`/`mesic`/…) | hand | Zeiger |
| `soukoli-rucek` | kvadratura (převod ručiček) | motion work | Wechselgetriebe |
| `indikace` | indikace (`druh`: `kalendar`/`lunace`/`faze-mesice`/`equation`/`astrolab`/`tellurium`/`planetarium`) | indication | Anzeige |

**Construction** (`stroj.konstrukce.typ`)

| `typ` | cs | en | de |
|---|---|---|---|
| `desky` | plotny / desky | plates | Platinen |
| `klecovy-ram` | klecový rám | birdcage / posted frame | Vogelkäfig-Gestell |
| `flatbed-ram` | flatbed rám | flatbed frame | Flachbett-Gestell |

### 8.7 A complete example — a simple weight-driven movement with an escapement

A minimal but complete record: weight drive with a drum and winding, a going train, an
anchor escapement, a seconds pendulum, and a minute and hour hand.

```yaml
horonotace: "0.1"
hlavicka:
  nazev: "Example going movement"
  typ: nastenne
  datace: "illustrative"
stroj:
  konstrukce: { typ: desky, material: "brass" }
  ustroji:
    - { id: pohon,     typ: pohon,         nazev: "Weight drive" }
    - { id: jdouci,    typ: soukoli-jdouci, nazev: "Going train" }
    - { id: krok,      typ: krok,          nazev: "Escapement" }
    - { id: oscilator, typ: oscilator,     nazev: "Pendulum" }
    - { id: ukazovaci, typ: ukazovaci,     nazev: "Hands" }
  prvky:
    - { id: zavazi, typ: zavazi, ustroji: pohon }
    - { id: buben,  typ: buben,  ustroji: pohon, prumer: "40 mm", otacky: 6, lano: "line" }
    - { id: hlavni-kolo, typ: kolo, role: hlavni,   ustroji: jdouci, zuby: 96 }
    - { id: p-stredni,   typ: pastorek,             ustroji: jdouci, zuby: 12 }
    - { id: stredni-kolo, typ: kolo, role: minutove, ustroji: jdouci, zuby: 90 }
    - { id: p-krokove,   typ: pastorek,             ustroji: jdouci, zuby: 12 }
    - { id: krokove-kolo, typ: krokove-kolo, ustroji: krok, zuby: 30 }
    - { id: kotva,    typ: kotva,  ustroji: krok }
    - { id: krok-typ, typ: krok,   druh: kotvovy, ustroji: krok }
    - { id: kyvadlo,  typ: kyvadlo, ustroji: oscilator, perioda: "2 s" }
    - { id: rucka-m,  typ: rucka, ukazuje: minutes,  ustroji: ukazovaci }
    - { id: rucka-h,  typ: rucka, ukazuje: hours,  ustroji: ukazovaci }
    - { id: kvadratura, typ: soukoli-rucek, ustroji: ukazovaci }
  hridele:
    - { id: h-barrel,  nese: [buben, hlavni-kolo], perioda: "6 h" }
    - { id: h-stredni, nese: [p-stredni, stredni-kolo], perioda: "1 h" }
    - { id: h-krokove, nese: [p-krokove, krokove-kolo, kotva] }
  vazby:
    - { typ: pohon, z: zavazi, do: buben }
    - { typ: zaber, z: hlavni-kolo, do: p-stredni }
    - { typ: zaber, z: stredni-kolo, do: p-krokove }
    - { typ: tok,    z: jdouci, do: krok }
    - { typ: tok,    z: krok,   do: oscilator }
    - { typ: pohani, z: stredni-kolo, do: rucka-m }
    - { typ: pohani, z: kvadratura,   do: rucka-h }
```

From this record both the gear ratio and the beat count are computed (§11), and both the
elevation (layer C) and the hands (layer D) are drawn. Runnable form:
[examples/ukazka-jednoduchy.yaml](../examples/en/ukazka-jednoduchy.yaml)
→ [render/ukazka-jednoduchy.svg](../render/ukazka-jednoduchy-en.svg). For larger, documented
examples see §10 and [examples/](../examples/).

---

## 9. Component catalogue (symbols)

For each type there is a schematic **symbol**. The complete sheet (48 symbols):

![Sheet of symbols](../render/symboly-en.svg)


In the diagrams the escapement is **not assembled from separate pictures of each type**,
but from component symbols — **escape-wheel types** (saw-tooth `krokove-kolo`, crown
`korunove-kolo` for the verge escapement with a foliot, pin `kolickove-kolo` for the
Amant escapement, cylinder) and **anchor/pallet types** (recoil, deadbeat Graham, verge,
lever, pin pallet, cylinder, detent). For the mapping `druh` → components see
[docs/kroky.md](../docs/kroky.md).

Documentation: [docs/symboly.md](../docs/symboly.md), [docs/kroky.md](../docs/kroky.md),
[docs/bici-regulace.md](../docs/bici-regulace.md).

## 10. A detailed example — the gear train of the Prague Old Town astronomical dial

As a real example of a **gear train** (notably the concentric tubes of the astrolabe),
the Prague astronomical dial is recorded from documented sources (§14); its dial is not
given here as a model (see §7):

- **astrolabe** — a common pinion of 24 teeth drives the concentric rings **365 / 366 /
  379** (zodiac / Sun / Moon),
- **moon phase** — a ring of 57 teeth,
- **calendarium** — a wheel of 365 teeth,
- **wrought birdcage/posted frame**; the moon phase and calendarium are on the dial side,
  outside the frame.

Elevation (layer C):

![Elevation of the Prague astronomical dial](../render/praga-orloj-en.svg)

Record: [examples/praga-orloj.yaml](../examples/en/praga-orloj.yaml). The tooth counts of the
*going* train of the astronomical dial are not unambiguously documented in the public
sources — in the record they are marked as **undocumented**, and we do not invent them.

A historical variant (the 16th-century state, four "sides" after Táborský's *Report on the
Astronomical Dial* of 1570 and the burgomaster's Letter of 1410) is captured by
[examples/praga-orloj-taborsky.yaml](../examples/en/praga-orloj-taborsky.yaml) — an example
of how the notation can also carry a record based on an archival source, where the author
mostly does not give the tooth counts.

## 11. What is computed from the model

- the **overall gear ratio** of the train = the product of the tooth-count ratios along
  the path of meshes (`i = (Z₁/z₁)(Z₂/z₂)…`),
- the **beat count per hour** of the oscillator from the ratio between the center and
  escape wheels and the escape wheel's tooth count,
- the **running duration / time** from the drum diameter, the number of turns and the
  weight's travel,
- **astronomical ratios and error** — the periods are stored as **exact fractions** with
  a sense of rotation; for an indication, optionally the target astronomical period and
  the computed **drift** (after the model of Oechslin's documentation practice, §14),
- the **periods of all arbors**, planetary trains included, relative to the arm and to the
  frame (`tools/periody.py`, §8.5b); a contradiction with a period stated in the model is
  reported.

## 12. Questions for review

We ask in particular for your opinion on:

1. **Terminology** — are the Czech terms correct and in accordance with your practice?
   What is named wrongly? (notably §8.6: striking control, winding)
2. **Faithfulness of construction** — does the distinction *plates / birdcage-posted
   frame / flatbed frame* and *dial side outside the frame* capture the reality of both
   tower and interior movements?
3. **Scope** — is a whole group of components missing (repeater, musical work, automaton
   figures, equation of time, seconds-stop…)?
4. **Granularity** — is the twofold level (block / wheels) enough, or do you need a finer
   one (pivots, bearings, materials) for conservation documentation?
5. **Legibility of the diagram** (layer C) — is the elevation comprehensible? What would
   you draw differently?
6. **Use** — can you imagine deploying it for a collection record, a conservation report
   or a comparative study? What would have to be added?
7. **Movement identification** — which fields in the header (maker, dating, inv. no.,
   collection, location) are indispensable?

## 13. How to comment

Please make comments on the individual points with a reference to the chapter number,
ideally with an example from a specific movement (even a photo/sketch helps); terminology
comments with the source or regional usage given.

Channels for comments:

- **GitHub Issues**: <https://github.com/csh-cz/horonotace/issues> (preferred — with the
  chapter number for each comment),
- contact: David Knespl, Czech Horological Society.

Source repository (model, schema, examples, renderers):
<https://github.com/csh-cz/horonotace>.

## 14. References

### Inspiration — notations in other fields

- Weininger, D. (1988): *SMILES, a Chemical Language and Information System.* Journal of
  Chemical Information and Computer Sciences 28(1), 31–36.
- *Portable Game Notation (PGN)* — Edwards, S. J. (1994): standard specification for
  recording chess games.
- *Music Encoding Initiative (MEI)*, music-encoding.org; *ABC notation* (Chris Walshaw).

### Mechanical kinematic diagrams (classical)

- **ISO 3952-1 to -4**: *Kinematic diagrams — Graphical symbols* (1st ed. 1981). The
  international standard of graphical symbols for kinematic diagrams of mechanisms.
- Reuleaux, F. (1875): *Theoretische Kinematik. Grundzüge einer Theorie des
  Maschinenwesens.* Vieweg, Braunschweig.
- Artobolevsky, I. I. (1975–1980): *Mechanisms in Modern Engineering Design.* Mir, Moscow
  (a catalogue of kinematic diagrams of mechanisms).

### Graphical gear elevation — the main inspiration

- **Oechslin, L. (1996): *Astronomische Uhren und Welt-Modelle der Priestermechaniker im
  18. Jahrhundert.*** — the model for the "elevation between the plates" (verticals =
  arbors, a bracket = a wheel with its teeth, a horizontal = mesh, named outputs =
  indications). The main inspiration for layer C. Internal analysis:
  [docs/oechslin-roegel.md](../docs/oechslin-roegel.md).

### Horological terminology and construction (Czech and German)

- Špatný, F. (1882): *Německo-český slovník pro hodináře a pouzdráře hodinářské.* (digital
  copy at MZK)
- Sušický, V. R. (1900): *Hodinářství. Pro praktickou potřebu hodinářů a škol odborných.*
- Sladkovský, J. (1947): *Učebnice odborné nauky hodinářské.* (notably the striking train)
- Hajn, M. (1953): *Základy jemné mechaniky a hodinářství.*
- Martínek, Z. & Řehoř, J. (1964): *Základy hodinářství.* (the model for block
  granularity)
- Dietzschold, C. (1905): *Die Hemmungen der Uhren.* archive.org (escapements / Hemmungen)
- Further period sources in the glossary of the `horologicka-terminologie` skill: Saunier
  (1887), Gros (1913), Šumavský (1851).

### The Prague astronomical dial (example §10)

- Horský, Z. & Procházka, E. (1964): *Pražský orloj* (the astrolabe tooth counts).
- orloj.eu — description of the gear train and indications.

### Metadata standards (planned, v0.2)

- Getty AAT (Art & Architecture Thesaurus), Wikidata, CIDOC-CRM — mapping of the
  vocabulary and header for museum records.

---

*This document is a working draft of version 0.1 and will change according to comments.
Thank you for the time given to reviewing it.*
