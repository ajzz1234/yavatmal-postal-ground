# Yavatmal — Postal Ground

A sunset driving and crash game set around the **Postal Ground (Samata Maidan)** in Yavatmal, Maharashtra, running in a browser tab.
Drive a white Premier Padmini on a 3 km loop of real streets, on the left side of the road, weaving through motorbikes, autos, the red ST bus, cotton tractors and bullock carts.

> A sister game to [Marine Drive — Mumbai](https://github.com/ajzz1234/marine-drive-mumbai), and built on **Low Sun by [Lovis Odin](https://github.com/lovisdotio)** (MIT licence).
> The engine, physics, crash system and much of the code are his work.

## Play online

**https://ajzz1234.github.io/yavatmal-postal-ground/**

The first load takes a little while: the browser compiles the shaders and the game builds the town.

## The loop

Samata Maidan (Post Office Road) → Head Post Office → Dhamangaon Road → State Bank Chowk → towards the old market → City Police Station → Nagpur–Tuljapur Highway and the ST bus stand → Sanvidhan Chowk → Shivtirth → B. N. Rau Chowk → along the south of the maidan → Tiranga Chowk → B. C. Mor Marg → back to the maidan gate.

The name of the street you are on shows in Marathi and English, above a small map that turns with the road.

## What is modelled

- **The street plan** comes from OpenStreetMap: the loop, the side streets, the compounds, parks and fields are at their real positions and real scale.
- **The Postal Ground**: the black-soil field with its football lines and cricket wicket, the curved paver walk, the stepped gallery at the south end, the "समता मैदान" gate, the cream arch on B. C. Mor Marg, floodlights, parked two-wheelers, tea stalls and players.
- **Landmarks**: Head Post Office, District Collector Office and its arch, District and Sessions Court, the District Women's Hospital, Shivtirth (the equestrian statue of Chhatrapati Shivaji Maharaj), Sanvidhan Chowk, the new ST bus stand, City Police Station, the roundabout, City Park, Kedareshwar temple, Jama Masjid, water towers and the hills around the town.
- **Weather and time of day** (key **T**): morning, sunset, night with the Durga Utsav lights, monsoon rain, thunderstorm.
- **Ganpati Visarjan**: a procession takes over a chowk now and then.
- **Ajzz**, the on-board voice, in Marathi (with a Varhadi flavour) and Hindi.
- **Radio**: five stations of Indian instruments, synthesised live.

### How close is it to the real place?

The layout is measured. The look is a stylised reconstruction: landmarks were modelled in code from the map and from public photos, and ordinary houses are generated along the real streets (OpenStreetMap holds very few building outlines for Yavatmal). Shop names are invented. Expect to recognise the places, not to find every building as it stands.

## Controls

| | |
|---|---|
| Steer | Left / Right, or A / D |
| Accelerate | Up, or W |
| Brake | Down, S or Space |
| Camera view | V, or the camera button |
| Weather and time | T, or the weather button |
| Crash mode on / off | C |
| Next radio track | R |
| Mute | M |
| Best runs | L |
| Phone | tilt to steer, one finger to accelerate, two fingers to brake |

URL options: `?mode=normal` calm drive without crashes, `?meteo=night|monsoon|thunder|morning`, `?visarjan=1` start the procession soon, `?s0=1300` start further along the loop,
`?vue=east,north,height,toEast,toNorth` hold the camera at a point of the map (metres from the middle of the maidan), `?fps=1` show the frame rate.

## Run it locally

No build step and no dependencies:

```
python tools/serve.py 8000
```

then open `http://localhost:8000`.

## Rebuild the map

`src/mapdata.js` is generated from the extract in `tools/data/`:

```
python -I tools/gen_map.py
```

The loop, the landmark positions and the building rules are at the top of `tools/gen_map.py`; the models are in `src/ville.js`.

## Credits and licences

- **Map data** © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, under the Open Database Licence (ODbL) 1.0. This covers `tools/data/osm_yavatmal.json` and the data derived from it in `src/mapdata.js`.
- **Code**: MIT, see `LICENSE`. Original code © 2026 Lovis Odin; Marine Drive and Yavatmal modifications © 2026 their contributors, under the same licence.
- **Shader materials** adapted from [GLSL Studies](https://github.com/gokayfem/glsl-studies) by Gökay Aydoğan (MIT), and the other helpers listed in `THIRD_PARTY_NOTICES.md`.
- **Voice lines** in `sons/ajzz/`, where present, are generated with [AI4Bharat Indic Parler-TTS](https://huggingface.co/ai4bharat/indic-parler-tts) (Apache-2.0) by `tools/record_voice.py`. Without them the browser's own speech is used.
- Public map views and visitors' photos were looked at for reference; no imagery is copied into this repository.

The sounds, music and scanned characters of the original Low Sun are **not** in this repository: their author's permission was given for the Mumbai game. Sound effects are synthesised (`src/sfx.js`) and pedestrians are built in code (`src/persos_gen.js`).
