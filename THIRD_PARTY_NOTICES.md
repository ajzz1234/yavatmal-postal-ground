# Third-party notices

## GLSL Studies, by Gökay Aydoğan (MIT)

https://github.com/gokayfem/glsl-studies

Some material functions in `src/sh_ville.js` are compact adaptations of studies from that repository: plaster cracks (`urban/05`), fired-clay roof tiles (`construction/13`), brick courses (`construction/08`) and the tide line of a water stain (`wear/16`).

```text
MIT License

Copyright (c) 2026 Gökay Aydoğan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Inigo Quilez, Voronoi edge distance (MIT)

`crackEdge` in `src/sh_ville.js` uses the nearest-cell and bisector search of his Voronoi edges shader (https://www.shadertoy.com/view/ldl3W8), as carried by GLSL Studies.

```text
Copyright (c) 2013 Inigo Quilez

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## David Hoskins, Hash without Sine (MIT)

The `hash` functions in the shaders (https://www.shadertoy.com/view/4djSRW).

```text
Copyright (c) 2014 David Hoskins.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## engine-sound-generator, by Antonio-R1 (MIT)

The engine sound model in `src/sfx.js` is adapted from https://github.com/Antonio-R1/engine-sound-generator.

```text
Copyright (c) 2021-2022 Antonio-R1

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Motion capture, Carnegie Mellon University

`src/mocap_data.js` holds walk, run, boxing-guard, punch and kick motions (joint positions only) taken from the CMU Graphics Lab Motion Capture Database, in the BVH conversion by Bruce Hahne (https://github.com/meshula/cmu-mocap, originally from cgspeed.com), and reduced by `tools/make_anims.py`. Source clips: 35_01 (walk), 35_17 (run), 13_17 (boxing), 135_04, 135_07 and 135_11 (martial-arts kicks).

> CMU places no restrictions on the use of the original dataset, and I (Bruce) place no additional restrictions on the use of this particular BVH conversion.
>
> The data was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

## Sound effects (`sons/fx`, `sons/moto`), built by `tools/make_sons.py`

- **Punches, body hits, falls, footsteps**: *Impact Sounds* by Kenney (https://kenney.nl/assets/impact-sounds), CC0 1.0.
- **Swishes**: *Swishes Sound Pack* by artisticdude (https://opengameart.org/content/swishes-sound-pack), CC0 1.0.
- **Grunts and shouts**: *Male Grunt/Yelling sounds* by HaelDB (https://opengameart.org/content/male-gruntyelling-sounds), CC0 1.0.
- **Yamaha-style motorbike engine, start-up and kick-stand** (`sons/moto`): *Engines - Startup, Idle & Rev* by **dklon** (https://opengameart.org/content/engines-startup-idle-rev), licensed **CC BY-SA 3.0**. The files in `sons/moto` are trimmed, looped and re-encoded from those recordings, and are shared under the same CC BY-SA 3.0 licence (https://creativecommons.org/licenses/by-sa/3.0/). The rest of the repository keeps its own licences.

## Low Sun sounds and scanned characters, Lovis Odin

The car, crash, glass, skid, horn and explosion sounds in `sons/*.mp3` and the eight scanned characters in `persos/` are from Low Sun by Lovis Odin (https://github.com/lovisdotio). He gave permission to use them in this project. They are not under this repository's MIT licence; ask him before reusing them elsewhere.
