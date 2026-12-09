# Oak step stool

A two-step oak stool modelled in SolidCraft from reference photos, with a dimensioned
blueprint and a three.js viewer.

**Live viewer:** https://dimaswift.github.io/step-stool/

![Blueprint sheet](cad/blueprint.png)

## Dimensions (mm)

| | |
|---|---|
| Overall, across feet | 433 W × 398 D × 440 H |
| Seat | 360 × 260 × 30, handle slot 110 × 24 |
| Step | 330 × 110 × 26, top at 235 |
| Legs | round, tapered Ø30 → Ø27, Ø18 tenons through the seat |
| Leg splay / rake | 8.4° sideways, 15.9° front, 8.4° back |
| Rails | front Ø20 (axis at 199), sides Ø22 (axis at 170) |

Overall size, seat size and step height follow published figures for this kind of stool.
Leg taper and angles, rail sizes, edge radii and the step's width and position are
estimated from photos.

## Files

| Path | What it is |
|---|---|
| `cad/step-stool.sc` | SolidCraft design, including the drawing sheet |
| `cad/step-stool.step` | STEP export for other CAD tools |
| `cad/step-stool.glb` | Mesh export (metres, Y up) |
| `cad/blueprint.pdf` / `.svg` / `.png` | A2 drawing sheet, views at 1:3 |
| `docs/` | The viewer, served by GitHub Pages |

## Run the viewer locally

```bash
python3 -m http.server 8000 --directory docs
```

Then open http://localhost:8000. The page loads three.js from a CDN, so it needs a
network connection.

`docs/assets/step-stool.json` is `cad/step-stool.glb` base64-encoded in a JSON wrapper,
so the same page also works on hosts that do not serve `.glb` files.
