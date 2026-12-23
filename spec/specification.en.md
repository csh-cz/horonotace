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
| **B — linear notation** | a short string for text/citation, e.g. `96/12-96/12-90/12-Ew30-An` | writing by hand, into an article | draft ([vrstva-b.md](vrstva-b.md), Czech) |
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
  vocabulary, §8.6) and, depending on the type, further fields (a wheel has `teeth`, a
  drum has `diameter` and `turns`).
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
  escapement), with the **anchor** above it, and a label *escapement: <type>* to the right. An anchor
  recorded on its own arbor stands beside the escape wheel, joined to it by a dotted line.
- **striking control** (levers) is drawn **right by its wheel** ("in-situ" layout); a
  **dashed edge with an arrowhead** = release (the arrow points at what is released), a
  **dotted one with a lock symbol** = locking.
- **hammer and bell**: the bell stands right at the hammer head; the release runs from the
  pin to the hammer pivot and from the hammer head to the bell.
- the **plates** of the movement (without a frame) are two horizontal lines labelled
  *deska* (*plate* in English).
- **winding** on the winding arbor: **winding square + winding crank + ratchet wheel with
  pawl**; drawn only when the model lists the winding.
- below hangs the **weight** on a cable from the **drum**; the **pendulum** is indicated
  below the escapement.

**Example — a typical tower movement** (going + striking, flatbed frame):

![Elevation of a tower movement](../render/vezni-jici-bici-en.svg)


On the left the red **going train** (great wheel 96 → center wheel 96 → third wheel 90 →
escape wheel 30, seconds pendulum, anchor escapement); on the right the green **striking
train** (96 → 84 → pin wheel 48 → fly, count wheel). The striking-control levers sit by
their wheels; at the top, on the great-wheel arbor of the going train, crank winding
(the model lists none for the striking train). The tooth counts
here are **illustrative** for a common 19th-century movement, but the going-train ratio
yields a real seconds pendulum.

## 7. Dial view (layer D)

The elevation shows the *mechanics*, not **how the indication looks from the front**.
Layer D draws a schematic front view. It has three templates: **concentric scales**
(rings of hours, minutes, calendar), a **stereographic astrolabe** (astronomical
clocks) and, since version 0.2 (draft), **rings from the model** — a dial described by
the `rings` field is drawn to scale from the rim to the centre. The dial's `template`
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
- **faithful (depthing plan)** — when each toothed arbor has a `position: [x, y]` field
  (mm), it is drawn according to the actual measured positions and diameters
  (`pitch_diameter`, `outer_diameter`; where missing, from the module of the movement).
  The levels of the movement (between the plates × under the dial) get panels of their
  own at the same scale; an arbor parallel to the plates is drawn edge-on, and ratchets,
  pins and star wheels unlike meshing wheels. The renderer reports the largest deviation
  of touching circles from the centre distance.

**Release of the striking.** The hammer is turned by the `trigger` links: its head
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

Use either English or Czech spelling throughout a file. For example,
`{id: a, type: wheel, teeth: 96}` and `{id: a, typ: kolo, zuby: 96}` denote
the same element. Identifiers, paths and free text are literal. A change of
language leaves the links between parts intact. Earlier files still work.

**Custom names.** When a custom type would become a keyword in the target
language, prefix it with `x-`. For example, Czech `typ: worm` with three teeth
becomes English `type: x-worm` or `<x-worm>3` in layer B. English `type: worm`
and `Wo3` denote a worm with three starts. The reverse conversion removes one
prefix, so Czech `x-worm` becomes English `x-x-worm`. This rule works in both
directions for extensible vocabularies, including roles and kinds. Other custom
names stay unchanged.

**Counts and validation.** Tooth counts and worm starts must be positive
integers. Omit an unknown count, for example `Wo` instead of `Wo0`. The marker
`{0}` still describes a stationary arbor. The YAML keys determine which schema
applies. Use `teeth` on an English element and `zuby` on a Czech one. You
cannot use the other spelling as an extension, even through a YAML merge.
If you used `teeth` for custom data on a Czech element, rename it to a key
such as `x-teeth`. Data inside custom fields stays unchanged.

**Dial inscriptions.** Keys in `texts` may be zodiac signs or free names.
English `texts: {aries: A, beran: B}` becomes Czech
`texty: {beran: A, x-beran: B}`. The Aries sector shows A and the legend
lists both inscriptions. In the other direction, the Czech free key `aries`
becomes English `x-aries`. Repeated prefixes follow the same rule as for
custom types.

The same train reads `G: 96/12-90/12-Ew30` in English and
`J: 96/12-90/12-Kk30` in Czech. The slash denotes a mesh and the hyphen
joins parts on one arbor. The last wheel is the escape wheel. Use
`python3 tools/terse.py --lang=en --parse "G: 96/12-90/12-Ew30"` for
English YAML. The editor displays the linear form in the interface language.
See §8.6 for the symbols.

### 8.1 File structure

```yaml
horonotace: "0.1"
header:  { … }     # metadata, citation (§8.2)
movement:
  construction: { … }  # frame or plate construction
  assemblies: [ … ]     # level 1: assemblies
  elements:   [ … ]     # level 2: wheels, pinions, escapement, pendulum, bells, hands…
  arbors: [ … ]     # shared axes (coaxial elements)
  links:   [ … ]     # edges: mesh, flow, release, locking, power source, drive
```

### 8.2 Header (`header`, citation)

```yaml
header:
  name: "Tower clock, church of St …"
  author: "Jan Prokeš ze Sobotky"   # maker / firm
  place: "Sobotka"
  date: "1868"                    # year or range “1860–1870”
  type: tower                        # tower|table|wall|longcase|astronomical|astronomical-clock|other
  inventory: "H-1234"                     # inventory number
  collection: "Hodinárium ČSH"
  wikidata: Q729370                 # optional (CIDOC CRM also planned)
  note: "…"
```

### 8.3 Element (`elements[]`)

Everything physical is a typed element. The common fields are `id`, `type`; further fields
depend on the type (the model is extensible).

```yaml
- id: stredni-kolo
  type: wheel
  role: center       # functional role (optional)
  assembly: jdouci      # membership of a level 1 assembly
  teeth: 96             # for wheels and pinions
  note: "carries the minute hand"
```

### 8.4 Arbor (`arbors[]`) — a shared axis

```yaml
- id: h-stredni
  carries: [p-stredni, stredni-kolo]  # wheels and pinions on this arbor
  period: "1 h"                   # time for one turn (optional)
- id: h-slunce
  axis: os-astrolab                 # concentric tubes (Stützrohr) on a common axis →
  carries: [kolo-slunce, rucka-slunce] #   layer C stacks these in a single column
  position: [0, 0]                   # optional: actual position in the plate [x, y] in mm →
                                   #   used in the front view (layer E) for accurate depthing
```

### 8.5 Links (`links[]`) — edges

```yaml
- { type: mesh, from: stredni-kolo, to: p-treti }   # ratio = teeth(from)/teeth(to)
```

| `type` | Meaning | `from` → `to` |
|---|---|---|
| `drive` | the drive spins the first wheel | drive → wheel |
| `mesh` | gear mesh | driving → driven (wheel or pinion) |
| `flow` | flow of force/motion between trains (level 1) | train → train |
| `trigger` | the going train releases the striking; a lever frees a lever (let-off / actuation) | element/train → element/train |
| `blocks` | a member locks/blocks another (the striking-work lock, a pawl) | lever/wheel → train/element |
| `drives` | the train drives an indication element | element → hand/indication |
| `coupling` **[0.2]** | a coupling without meshing (`kind`: `ratchet`, `friction`, `rigid`) | element → element |

### 8.5a Additions in 0.2 (draft)

Version **0.2 (draft)** only adds; every file valid for 0.1 stays valid and no existing
field changes its meaning. A file that uses the new means states `horonotace: "0.2"`.
The trigger was the table clock by Jakub Čech (1525,
[examples/cech-1525.yaml](../examples/en/cech-1525.yaml)), which 0.1 could not describe
without improvisation. For the vocabulary values see [slovnik-typu.md](slovnik-typu.md)
(items marked **[0.2]**).

| Where | Field / value | Meaning |
|---|---|---|
| `header` | `functions: [slug, …]` | functions of the clock (e.g. `astronomical`, `hour-signal`) |
| `construction` | `view: front \| back` | the side the `position` plan is seen from (x right, y up, origin at the centre of the plates, mm) |
| `assemblies` | `drive: independent \| derived` | a train without its own power (e.g. a signal driven by the going train) |
| element | `teeth_uncertainty` | ± on a tooth count |
| element | `toothing: spur \| transverse \| crown \| ratchet \| pins \| star` | kind of toothing; `ratchet` = saw teeth that do not mesh |
| element | `mounting: fixed \| friction \| loose` | how a wheel sits on its arbor (fixed, friction, loose) |
| element | `pitch_diameter`, `outer_diameter`, `length`, `coils` (numbers, mm) | dimensions for faithful drawing |
| element | `material`, `position: [x, y]` | material; position of an element off any arbor (hammer, bell) |
| element | new types `fusee-line`, `stopwork`, `pins`, `star`; roles `transverse`, `idler` | fusee gut line, fusee stop, pins, star wheel, contrate and intermediate wheel |
| indication | `reads: {scale, pointer}`, `setting: manual \| driven`, `target` | what an indication reads (scale on one carrier, pointer on another), how it is set, target period |
| indication | `kind: aspects` | aspect figure (trine, square, sextile, opposition) |
| dial | `template: rings \| astrolabe \| concentric \| calendar` | the model, not a guess from names, chooses the layer-D template |
| dial | `rings: [{kind, outer, inner, motion, …}]` | rings from the rim to the centre: hours, degrees, zodiac, inscriptions, lunation, aspects, disc, pointer, hand |
| ring | `eccentricity`, `eccentricity_angle`, `apsides: true`; for `inscription` also `boundaries: [degrees, …]` | **[0.3]** centre of the ring off the axis of rotation (mm and direction), the direction is the apogee of the Sun; boundaries of fields of unequal width |
| degree ring (`degrees`) | `sunset_scale: true` | on the degree ring touching the outer edge of the zodiac, two rows of Latin sign initials for setting Italian hours replace the divisions over Gemini and Cancer |
| arbor | `direction: perpendicular \| parallel`, `azimuth`, `height` | an arbor parallel to the plates (e.g. of a crown wheel): direction in degrees from +x, height above the dial-side plate |
| link | `type: coupling` + `kind: ratchet \| friction \| rigid` | a coupling of two elements without meshing (ratchet and click, friction, fixed) |
| link | `mesh` + `kind: stepping` | stepped transmission (a pin advances a star wheel by one ray) |
| link | `angle`, `via` | angle between the axes of a mesh (contrate wheel 90°); the flexible member the drive runs over (gut line, chain) |

The renderers use the new data as follows: **C** draws a crown wheel as the escape wheel
of a verge escapement with the verge and foliot, the motion work under the dial beyond the
frame (the same arbor joined by a dashed line), a ring for a wheel held by friction and a
dashed stepped transmission; **D** draws the `rings` template from the list of rings,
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
| arbor | `carrier: <arbor id>` | the arbor is carried by the arm that turns with the named arbor (planetary train); `period`, `sense` and `motion` are then **relative to the arm** |
| arbor | `motion`: `rotating` · `fixed` · `oscillating` | turns (default), stands still (fixed wheel), only rocks (lever, sector) |
| arbor | `sense`: `clockwise` · `counterclockwise` | sense of rotation (clockwise, counter-clockwise) seen according to `construction.view` |
| element | `type: worm` + `starts` | worm; ratio = number of starts : teeth of the worm wheel |
| element | `toothing`: `worm` · `bevel` · `internal` | worm wheel, bevel wheel, internal gearing (the mesh keeps the sense of rotation) |
| element | `type: arm`, `sector`, `cam`, `lever`, `pulley`, `rope`, `music-cylinder` | arm of a planetary train, toothed sector, cam, lever, pulley, pulling member (rope, cord, wire), pin barrel |
| sector | `teeth`, `sector_teeth` | `teeth` = number for the full circle (so that the ratio holds), `sector_teeth` = how many the sector has |
| element | `type: input` + `from`, `type: output` + `to` | motion from another movement and to another movement; the link is `{ file, element }` with a path relative to the file |
| assembly | `file`, `description`, `position: [column, row]` | link to the detailed record, a short note and the place in the overview of assemblies |
| element, arbor, link, assembly | `certainty`: `documented` · `inferred` · `assumed` · `missing`, `evidence` | how certain the datum is (documented, derived, assumed, missing in the source) and what documents it (free text) |
| dial | ring `kind: minutes`, `count`, `numbering` | minute divisions; a number every `numbering` divisions (default 5, 0 = no numbers) |

**Planetary trains.** The arm and the wheels that travel with it are described by the
arbors, not by a special kind of mesh:

```yaml
arbors:
  - { id: h-rameno, carries: [vstup, rameno], period: "1 d", sense: clockwise }
  - { id: h-pevna,  carries: [pevne], motion: fixed }                  # stands still, the wheels roll on it
  - { id: h-rocni,  carrier: h-rameno, carries: [rocni], period: "365 d", sense: clockwise }
```

A mesh is judged in the frame of the arm (Willis' rule), and *absolute speed = speed
relative to the arm + speed of the arm*. The annual wheel of the example turns once in
365 days relative to the arm and once in 365/366 of a day relative to the frame. This is
computed in exact fractions by `tools/periody.py`, which also reports a contradiction
between the tooth counts and a stated period, and a link that leads nowhere.

**Limits.** The sense of rotation behind a bevel or worm mesh does not follow from the
tooth counts, so it is written down (`sense`); without it the absolute period has two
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

The `type`/`role`/`kind` values are **anchored to the horological glossary** (sources
§14). Use the ASCII slug in the first column. The other columns give glossary terms.

**Drive and winding**

| `type` | cs | en | de |
|---|---|---|---|
| `weight` | závaží | weight | Gewicht |
| `drum` | lanový buben (`diameter`,`turns`,`rope`) | drum | Trommel |
| `mainspring` | péro tažné | mainspring | Zugfeder |
| `barrel` | perovník | mainspring barrel | Federhaus |
| `fusee` / `worm-thread` | závitek / šnek | fusee | Schnecke |
| `fusee-chain` | řetízek šnekový | fusee chain | Schneckenkette |
| `ratchet` | rohatka | ratchet wheel | Sperrad |
| `click` | západka | pawl / click | Sperrklinke |
| `crank` | natahovací klika | winding crank | Aufzugskurbel |
| `winding-square` | natahovací čtyřhran | winding square | Aufzugsvierkant |
| `key` | natahovací klíček | winding key | Aufzugschlüssel |

**Gear train** — `wheel` (+ `role`), `pinion`, `lantern-pinion`

| `role` (of `wheel`) | cs | en | de |
|---|---|---|---|
| `great` | hlavní / hnací kolo | great wheel | Grundrad |
| `barrel` | kolo spodní / hřídelové | barrel wheel | Federhausrad |
| `center` | kolo minutové | center wheel | Minutenrad |
| `third` | kolo mezilehlé | third wheel | Zwischenrad |
| `fourth` | kolo sekundové | fourth wheel | Sekundenrad |
| `pin` | kolíčkové kolo | pin wheel | Hebnägelrad |
| `minute` | kolo střídné | minute wheel | Wechselrad |
| `hour` | kolo hodinové | hour wheel | Stundenrad |

| `type` | cs | en | de |
|---|---|---|---|
| `pinion` | pastorek (`teeth` = počet zubů pastorku) | pinion | Trieb |
| `lantern-pinion` | cévkový pastorek | lantern pinion | Laternengetriebe |

**Escapement** — `escapement` with a `kind` field (the escapement type, table below). The
escapement is composed of **component symbols** — escape-wheel types and anchor/pallet
types (for the mapping kind → components see [docs/kroky.md](../docs/kroky.md)):

- escape wheel: `escape-wheel` (saw-tooth), `crown-wheel` (crown — verge escapement),
  `pin-wheel` (pin-wheel — Amant), `cylinder-wheel`;
- anchor / member: `anchor` (recoil), `deadbeat-anchor` (deadbeat), `verge`,
  `lever-anchor` (lever), `pin-pallet`, `cylinder`, `detent`, `pallet`.

| `kind` | cs | en | de |
|---|---|---|---|
| `verge` | vřetenový krok | verge | Spindelhemmung |
| `recoil-anchor` | kotvový (vratný) krok | recoil anchor | Hakengang |
| `deadbeat` | Grahamův krok | deadbeat | ruhende Hemmung |
| `amant` | Amantův krok | pin-pallet (Amant) | Stiftenhemmung |
| `robert` | Robertův krok | Robert | älterer Stiftengang |
| `brocot` | Brocotův krok | Brocot | Brocot-Hemmung |
| `cylinder` | válečkový / cylindrový | cylinder | Zylinderhemmung |
| `detent` | chronometrový krok | chronometer / detent | Chronometerhemmung |
| `lever` | volný kotvový (pákový) krok | lever | freie Ankerhemmung |
| `hipp` | Hippův přerušovač | Hipp toggle | Hipp-Hemmung |

**Oscillator**

| `type` | cs | en | de |
|---|---|---|---|
| `pendulum` | kyvadlo (`period`, `compensation`: `gridiron`/`mercury`/`invar`) | pendulum | Pendel |
| `balance-bar` / `foliot` | lihýř / foliot | foliot | Waag |
| `balance` | setrvačka | balance | Unruhe |
| `hairspring` | vlásek | hairspring | Spirale |

**Striking train and control** — two systems: count-wheel (locking-plate) and
rack-and-snail. Documentation [docs/bici-regulace.md](../docs/bici-regulace.md).

| `type` | cs | en | de |
|---|---|---|---|
| `locking-plate` | závěrkové kolo | locking plate | Schloßscheibe |
| `count-wheel` | počitadlo | count wheel | Schloßscheibe |
| `rack` | početník | rack | Rechen |
| `snail` | stupnice | snail | Staffel |
| `hoop-wheel` | srdcovka | hoop wheel | Herzrad |
| `gathering-pallet` | posůvka | gathering pallet | Schöpfer |
| `let-off-wheel` | vypouštěcí kolo | let-off wheel | Auslösescheibe |
| `lifting-piece` | vypouštěcí páka | lifting piece | Auslösehebel |
| `locking-lever` | závěrná páka | locking-plate detent | Einfallhebel |
| `rack-hook` | západka početníku | rack hook | Sperrklinke |
| `gathering-pin` | sběrací palec (= posůvka) | gathering pallet | Schöpfer |
| `fly` | větrník | fly | Windfang |
| `hammer` | kladivo | hammer | Hammer |
| `chime-bell` / `bell` | cimbál / zvon (`count`) | bell | Glocke |

**Motion work and indication**

| `type` | cs | en | de |
|---|---|---|---|
| `dial` | ciferník | dial | Zifferblatt |
| `hand` | ručka (`shows`: `hours`/`minutes`/`seconds`/`date`/`moon`/…) | hand | Zeiger |
| `motion-work` | kvadratura (převod ručiček) | motion work | Wechselgetriebe |
| `indication` | indikace (`kind`: `calendar`/`lunation`/`moon-phase`/`equation`/`astrolabe`/`tellurium`/`planetarium`) | indication | Anzeige |

An astronomical display uses `header.type: astronomical-clock` (Czech `orloj`).
For the lunar nodes and eclipses in Cremona use `kind: draconic-month`,
`kind: draconic-year` and `kind: eclipses`. The duration of darkness on the Clusone
dial uses `kind: night-length`. Keep the same IDs in both language versions.

**Construction** (`movement.construction.type`)

| `type` | cs | en | de |
|---|---|---|---|
| `plates` | plotny / desky | plates | Platinen |
| `birdcage` | klecový rám | birdcage / posted frame | Vogelkäfig-Gestell |
| `flatbed` | flatbed rám | flatbed frame | Flachbett-Gestell |

**Linear notation (B) and YAML types (A)**

Going, striking and chiming trains use `G:`, `S:`, `C:` in English and
`J:`, `B:`, `Z:` in Czech. For example, `&G.drive` refers to the same assembly
as `&J.pohon`. Keep operators, numbers, references and periods unchanged.
Write a role after a dot, a kind after a colon and literal text after an equals
sign, as in `96.center(>Ha=minutes)/12-Ew30`. A type without a symbol goes
in angle brackets, for example `<lever>` or `<paka>`.

| YAML (CS) | B (CS) | YAML (EN) | B (EN) |
|---|---|---|---|
| `kolo` | `K` | `wheel` | `W` |
| `pastorek` | `P` | `pinion` | `P` |
| `zavazi` | `Zv` | `weight` | `Wt` |
| `buben` | `Bu` | `drum` | `Dr` |
| `pero` | `Pe` | `mainspring` | `Ms` |
| `perovnik` | `Pv` | `barrel` | `Ba` |
| `snek` | `Sn` | `fusee` | `Fu` |
| `retizek-snekovy` | `Rs` | `fusee-chain` | `Fc` |
| `rohatka` | `Ro` | `ratchet` | `Rt` |
| `zapadka` | `Zp` | `click` | `Ck` |
| `klika` | `Kl` | `crank` | `Cr` |
| `natahovaci-ctyrhran` | `Ct` | `winding-square` | `Ws` |
| `klicek` | `Kc` | `key` | `Ke` |
| `cevkovy-pastorek` | `Cp` | `lantern-pinion` | `Lp` |
| `krok` | `Kr` | `escapement` | `Es` |
| `krokove-kolo` | `Kk` | `escape-wheel` | `Ew` |
| `korunove-kolo` | `Kn` | `crown-wheel` | `Cw` |
| `kolickove-kolo` | `Ki` | `pin-wheel` | `Pw` |
| `cylindrove-kolo` | `Cy` | `cylinder-wheel` | `Yw` |
| `kotva` | `Ko` | `anchor` | `An` |
| `kotva-grahamova` | `Kg` | `deadbeat-anchor` | `Da` |
| `kotva-pakova` | `Kp` | `lever-anchor` | `La` |
| `vreteno` | `Vr` | `verge` | `Vg` |
| `paleta-kolikova` | `Pk` | `pin-pallet` | `Pp` |
| `cylindr` | `Cl` | `cylinder` | `Yl` |
| `detent` | `De` | `detent` | `De` |
| `paleta` | `Pa` | `pallet` | `Pa` |
| `kyvadlo` | `Ky` | `pendulum` | `Pd` |
| `lihyr` | `Li` | `balance-bar` | `Bb` |
| `foliot` | `Fo` | `foliot` | `Fo` |
| `setrvacka` | `Se` | `balance` | `Bl` |
| `vlasek` | `Vl` | `hairspring` | `Hs` |
| `zaverka` | `Za` | `locking-plate` | `Lk` |
| `pocitadlo` | `Po` | `count-wheel` | `Co` |
| `pocetnik` | `Pc` | `rack` | `Rk` |
| `stupnice` | `St` | `snail` | `Sl` |
| `srdcovka` | `Sd` | `hoop-wheel` | `Hw` |
| `posuvka` | `Ps` | `gathering-pallet` | `Gp` |
| `vypousteci-kolo` | `Vk` | `let-off-wheel` | `Lw` |
| `vypousteci-paka` | `Vp` | `lifting-piece` | `Lt` |
| `zaverna-paka` | `Zr` | `locking-lever` | `Ll` |
| `zapadka-pocetniku` | `Zc` | `rack-hook` | `Rh` |
| `sberaci-palec` | `Sb` | `gathering-pin` | `Gi` |
| `vetrnik` | `Ve` | `fly` | `Fl` |
| `kladivko` | `Kd` | `hammer` | `Hm` |
| `cimbal` | `Ci` | `chime-bell` | `Cb` |
| `zvon` | `Zn` | `bell` | `Be` |
| `cifernik` | `Cf` | `dial` | `Di` |
| `rucka` | `Ru` | `hand` | `Ha` |
| `soukoli-rucek` | `Sr` | `motion-work` | `Mw` |
| `indikace` | `In` | `indication` | `In` |
| `sroub-bez-konce` | `Sk` | `worm` | `Wo` |
| `vstup` | `Vs` | `input` | `Ip` |
| `vystup` | `Vy` | `output` | `Op` |
| `rameno` | `Ra` | `arm` | `Ar` |
| `segment` | `Sg` | `sector` | `Sc` |
| `vacka` | `Va` | `cam` | `Ca` |

### 8.7 A complete example — a simple weight-driven movement with an escapement

A minimal but complete record: weight drive with a drum, a going train, an
anchor escapement, a seconds pendulum, and a minute and hour hand.

```yaml
horonotace: "0.1"
header:
  name: "Example going movement"
  type: wall
  date: "illustrative"
movement:
  construction: { type: plates, material: "brass" }
  assemblies:
    - { id: pohon,     type: drive,         name: "Weight drive" }
    - { id: jdouci,    type: going-train, name: "Going train" }
    - { id: krok,      type: escapement,          name: "Escapement" }
    - { id: oscilator, type: oscillator,     name: "Pendulum" }
    - { id: ukazovaci, type: indication,     name: "Hands" }
  elements:
    - { id: zavazi, type: weight, assembly: pohon }
    - { id: buben,  type: drum,  assembly: pohon, diameter: "40 mm", turns: 6, rope: "line" }
    - { id: hlavni-kolo, type: wheel, role: great,   assembly: jdouci, teeth: 96 }
    - { id: p-stredni,   type: pinion,             assembly: jdouci, teeth: 12 }
    - { id: stredni-kolo, type: wheel, role: center, assembly: jdouci, teeth: 90 }
    - { id: p-treti,     type: pinion,             assembly: jdouci, teeth: 12 }
    - { id: treti-kolo,  type: wheel, role: third, assembly: jdouci, teeth: 80 }
    - { id: p-krokove,   type: pinion,             assembly: jdouci, teeth: 10 }
    - { id: krokove-kolo, type: escape-wheel, assembly: krok, teeth: 30 }
    - { id: kotva,    type: anchor,  assembly: krok }
    - { id: krok-typ, type: escapement,   kind: recoil-anchor, assembly: krok }
    - { id: kyvadlo,  type: pendulum, assembly: oscilator, period: "2 s" }
    - { id: rucka-m,  type: hand, shows: minutes,  assembly: ukazovaci }
    - { id: rucka-h,  type: hand, shows: hours,  assembly: ukazovaci }
    - { id: kvadratura, type: motion-work, assembly: ukazovaci }
  arbors:
    - { id: h-barrel,  carries: [buben, hlavni-kolo], period: "8 h" }
    - { id: h-stredni, carries: [p-stredni, stredni-kolo], period: "1 h" }
    - { id: h-treti,   carries: [p-treti, treti-kolo] }
    - { id: h-krokove, carries: [p-krokove, krokove-kolo], period: "1 min" }
    - { id: h-kotva,   carries: [kotva] }
  links:
    - { type: drive, from: zavazi, to: buben }
    - { type: mesh, from: hlavni-kolo, to: p-stredni }   # 96/12 = 8
    - { type: mesh, from: stredni-kolo, to: p-treti }    # 90/12 = 7.5
    - { type: mesh, from: treti-kolo, to: p-krokove }    # 80/10 = 8; 7.5 × 8 = 60 turns/h
    - { type: flow,    from: jdouci, to: krok }
    - { type: flow,    from: krok,   to: oscilator }
    - { type: drives, from: stredni-kolo, to: rucka-m }
    - { type: drives, from: kvadratura,   to: rucka-h }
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
but from component symbols — **escape-wheel types** (saw-tooth `escape-wheel`, crown
`crown-wheel` for the verge escapement with a foliot, pin `pin-wheel` for the
Amant escapement, cylinder) and **anchor/pallet types** (recoil, deadbeat Graham, verge,
lever, pin pallet, cylinder, detent). For the mapping `kind` → components see
[docs/kroky.md](../docs/kroky.md).

Documentation: [docs/symboly.md](../docs/symboly.md), [docs/kroky.md](../docs/kroky.md),
[docs/bici-regulace.md](../docs/bici-regulace.md).

## 10. A detailed example — the gear train of the Prague Old Town astronomical dial

The [YAML record](../examples/en/praga-orloj.yaml) and [3D model](../gallery.html?example=praga-orloj&layer=3D&lang=en)
show the main movement after the 1866 repair. Seen from the square, the three
116 cm wheels line up on a single axis. Each has its own 24-tooth pinion and turns at a different speed.

- The **zodiac** wheel on the solid arbor has 365 teeth and the **Sun** wheel
  on the middle tube has 366. Both pinions are fixed to the weight arbor,
  which makes 15.25 turns a day.
- The **Moon** wheel on the outer tube has 379 teeth. A 157-tooth wheel drives
  two pinions fixed together on the lower pivot. The first has 26 teeth and
  the second has 28. The latter drives a 169-tooth wheel on a free sleeve
  carrying the Moon pinion. The ratio (157 × 28) / (26 × 169) increases the
  pinion speed by just under 0.046%. The hand completes a turn in 24 h 50 min 28 s
  relative to the dial and in 27.321685 days relative to the zodiac.
- The half-silvered globe shows the **Moon phase**. A weight holds a two-start
  worm upright. The 57-tooth ring advances two teeth relative to the hand on
  each turn of the hand. The cycle lasts 29.498868 days.
- The **going train** drives the fly through 112 → 7, 72 → 12 and 60 → 61.
  Božek’s chronometer releases it once a minute. The final driving wheel has
  60 teeth in [Erben’s equation](https://orloj.eu/download/rkp.3412_Erben.pdf#page=30)
  although his prose gives 72.

![Elevation of the Prague astronomical dial](../render/praga-orloj-en.svg)

The [front view](../render/praga-orloj-front-en.svg) separates the two stages
of the [lunar correction](https://orloj.eu/download/rkp.3412_Erben.pdf#page=32).
Arbor spacing and pitch diameters are illustrative. The [dial view](../render/praga-orloj-cifernik-en.svg)
also shows the calendar with its 365-tooth wheel beside the astrolabe.

A historical variant (the 16th-century state, four "sides" after Táborský's *Report on the
Astronomical Dial* of 1570 and the burgomaster's Letter of 1410) is captured by
[examples/praga-orloj-taborsky.yaml](../examples/en/praga-orloj-taborsky.yaml) — an example
of how the notation can also carry a record based on an archival source, where the author
mostly does not give the tooth counts.

## 11. What is computed from the model

- the **overall gear ratio** of the train = the product of the tooth-count ratios along
  the path of meshes (`i = (Z₁/from₁)(Z₂/from₂)…`),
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
