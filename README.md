# Yavatmal — Postal Ground

A sunset driving, crash and free-roam game set around the **Postal Ground (Samata Maidan)** in Yavatmal, Maharashtra, running in a browser tab.
Drive a white Premier Padmini on a 3 km loop of real streets, on the left side of the road, weaving through motorbikes, autos, the red ST bus, cotton tractors and bullock carts.
Or step out as the town's *tapori*, walk the maidan, pick fights, dodge the havaldars and ride a Yamaha RX100.

> A sister game to [Marine Drive — Mumbai](https://github.com/ajzz1234/marine-drive-mumbai), and built on **Low Sun by [Lovis Odin](https://github.com/lovisdotio)** (MIT licence).
> The engine, physics, crash system and much of the code are his work.

## Play online

**https://ajzz1234.github.io/yavatmal-postal-ground/**

The first load takes a little while: the browser compiles the shaders and the game builds the town.

## The loop

Samata Maidan (Post Office Road) → Head Post Office → Dhamangaon Road → State Bank Chowk → towards the old market → City Police Station → Nagpur–Tuljapur Highway and the ST bus stand → Sanvidhan Chowk → Shivtirth → B. N. Rau Chowk → along the south of the maidan → Tiranga Chowk → B. C. Mor Marg → back to the maidan gate.

The name of the street you are on shows in Marathi and English, above a small map that turns with the road.

## Walk, ride and fight (keys G and B)

Press **G** (or the walking button) to get out, **B** (or the bike button) to start on the RX100. The whole town is open: the maidan, side streets, compounds and shopfronts.

- **The tapori**: red flowered shirt open over a white vest, gold chain, neckerchief, kada, dark glasses, blue jeans, white shoes, and a rolling walk.
- **Real motion**: walking, running, boxing guard, punches and kicks are motion-capture clips (Carnegie Mellon University) retargeted onto each character; falls, hits and riding are animated in code.
- **Fighting**: punches and kicks. Townspeople run, the local *dada* squares up and hits back, and hitting people raises up to five wanted stars. Havaldars in khaki chase you. Lose your health and you wake at the District Hospital (*खल्लास!*); get caught and you start again at the City Police Station (*पकडला!*).
- **Yamaha RX100**: modelled in code (tank, chrome silencer, spoked wheels, MH 29 plate), with a two-stroke engine note. Hit traffic hard and you fall off. Add `?rx=noir` for black paint or `?rx=blanc` for white.
- **Everything on the road breaks**: motorbikes, autos, cars, the ST bus, tractors and bullock carts all crash when you hit them, and bikes and buses burn or explode like cars do. Only the Navratri Durga truck and her idol are unbreakable.
- **Roam crashes**: the RX100 and the Padmini now crash for real in free roam, not only on the road loop. Ride into a traffic bike, auto or car and it becomes a crumpling, spinning wreck (bikes catch fire), hit a parked car and it is shoved out of its slot, hit a kerbside parked bike, kiosk, bus shelter or street lamp and it breaks into flying pieces and falls (score for each). Harder hits throw you off the bike.
- **Parked two-wheelers fall**: the 175 bikes parked along the shop fronts, the Postal Ground gate, the maidan edge and the Natraj street are real RX100s on their stands, no longer part of the scenery. Run into one on foot (Shift), ride into it or drive the Padmini through a row and it topples sideways, slides, spins and knocks its neighbours down like dominoes; a hard hit on the RX100 throws you off too. A rocket or any explosion blows them over, and a slow walk or a gentle bump just makes them an obstacle. Fallen bikes stay where they land.
- **Parkour, ladders and jetpacks**: a proper jump (about a metre high, with a thud on landing) hops you onto anything up to knee height; for a wall, fence, stall or low roof up to about 2.7 m, face it and press **Space**: you grab the edge, haul yourself up and stand on top, so the Postal Ground can be entered from any side. About 26 buildings have an iron ladder to their roof (press **F** at the foot, **S** to let go). Ten glowing cyan jetpack pads (one in the middle of the maidan) give you a full tank of two minutes, up to 260 m high at about 55 km/h (hold **Shift** to go faster): hold **Space** to rise, steer with WASD, release to glide down, and land on any roof: roofs, terraces and the stepped upper floors of the concrete blocks are solid, so you stand on them instead of falling through. Climb an iron ladder to a roof and the camera follows you up, so you see your character on the roof. You wear a red twin-bottle jetpack while it lasts, with flickering flames when you thrust. On a phone there are JUMP and JET buttons.
- **Khau Galli**: the food lane behind the steps at the south end of the Postal Ground (marked खाऊ गल्ली on the minimap), now a packed street of **26 small eateries**, thirteen a side, shoulder to shoulder under tin and tarpaulin roofs, each with its own board (Wah Momos, Rolls Nation, Rio Foods, Momo G, Chaat Khazana, MH29 Chaha, Pizza Puzzle, plus dosa, pav bhaji, misal, biryani, noodles, ice cream and more), a counter with its steamer, griddle, kettles or sweets cabinet, and a queue of customers at every one. Ten tables with nearly every chair taken run down the aisle, around 90 more people stroll and queue between them, and in free roam the lane fills with up to 30 walking townsfolk around you. Strings of bulbs, a banner over the entrance, fruit and juice carts and a red-and-white umbrella snack cart at the far end, scooters along the road. The stalls stand on a stone plinth two steps above the beige-tiled aisle (walk up and down them), and the aisle is wide enough to ride the RX100 through.
- **Premacha Chaha (प्रेमाचा चहा)** at Tiranga Chowk, built from its Google Maps pin, Street View (Nov 2025) and the shop's own photos: a tea stall under a long white fascia (red Marathi lettering, yellow teacup panel) at the foot of an old four-storey building, in a courtyard walled into the old building and sunk 1.25 m below the footpath. From the road you climb **five steps up** onto the high footpath (a blade sign at the head of the stair points the way), then go **down a stone stair of six steps** into the paved yard (a retaining wall and railing shut it off from the road, so from the street you only see the fascia above the wall), with the steel counter and kettles against an orange brick wall, black benches, and a black wall painted with a blue kettle. An outside stair with an orange rail leads to the first floor and an iron ladder to the roof. Marked प्रेमाचा चहा on the minimap.
- **Vehicles**: the camera swings round behind any vehicle the moment you get on it, even standing still, and keeps following it until you get off (drag to look around; it returns when you let go). The road's central median can be crossed with any vehicle: the kerb throws the car or bike into a short hop (wheels leave the ground, the nose lifts, the camera rises with it), with a thud on take-off and another on landing, and the speed drops each time.
- **Map (GTA style)**: tap the minimap or the map button (or press **Tab**) for a full-screen map: drag to pan, pinch or wheel to zoom, search any name, and tap anywhere to drop a waypoint that also shows on the minimap. Every shop, landmark, street and chowk from the game (and the named places of the OpenStreetMap data) is tagged with its name; labels appear as you zoom in.
- **Easter egg: Natraj Music Academy.** The real academy (a recording studio on Tanga Chowk Road, 50 m west of the City Police chowk, pin taken from Google Maps) is marked with a sparkling gold star on the minimap and a tall gold beam in the town. It sits on **Tanga Chowk Road, which runs east–west**, like the real one (an earlier version wrongly put a north–south road there). The street is rebuilt by hand from Street View: the unfinished concrete block with the green "पराग ॲग्रो एजन्सीज" board, the grey and stepped concrete blocks, the Assam Tea stall, the old brown wall with the rust grill, the shuttered shops, with their poles and wires, the banyan and a handcart. A helicopter waits on the roof helipad (ladder at the west end of the long block, or fly there with the jetpack): see the next point.
- **The Natraj gunship** (red cabin, gold stripe, rocket pods, chin minigun) is a real flyable machine, not a prop. Walk up to it and press **F** to board: the rotor spools up, then **Space** climbs, **Shift** or **X** descends, **W / S** fly forward and back, **A / D** turn, and you can drag the mouse to look around. The camera sits behind and above and swings back behind the helicopter by itself. **J** (or hold the left mouse button) fires the minigun with tracers at whatever is under the crosshair: people, passers-by, cars, bikes, the traffic and street furniture all react (people go down, vehicles smoke, catch fire and blow up, stalls and poles break). **K** (or right-click) launches a homing rocket, 12 on board with one more every five seconds, that blasts a crater, throws a fireball and sparks, knocks over what is near and sets cars alight. Firing raises your wanted level. The helicopter takes damage from walls and from its own blasts; land it on the helipad, a roof or a street, or press **F** to jump out (at altitude you simply fall). It switches crash mode on while you fly. Phones get UP, DOWN, GUN, ROCKET and EXIT buttons. The rotor, gun and rocket sounds are synthesised in the browser (no samples for them in the sound library); explosions use the real recorded ones. Buildings themselves are not destroyed.
- **Steal any vehicle** (GTA style): walk up to an auto-rickshaw, taxi, Maruti, Nano, Ambassador, modern car or a motorbike on the road and press **F** (parked cars along the kerb can be taken too, nobody inside). The driver is dragged out (a civilian runs, a dada comes to fight), you get wanted stars, and the vehicle keeps its paint and shape. Stand in front of traffic and it stops for you. The ST bus, tractor and bullock cart cannot be taken.
- **The Padmini** can be driven anywhere too: walk up to it and press **F**.
- Vidarbha-style one-liners pop up now and then ("Yavatmal me train kab banegi re?", "Fight ke sapne na dekh Yavatmal me").

| | |
|---|---|
| Walk / run / jump or climb | W A S D, Shift, Space (a jump hops onto low ledges; face a wall, fence or roof edge up to 2.7 m and press Space to climb it) |
| Full-screen map | Tab, or tap the minimap / map button |
| Punch / kick | J or click, K or right-click |
| Ride or drive, get off | F or Enter |
| Look around / zoom | drag, mouse wheel, Q / E |
| Back to the road loop | G |
| Phone | touch anywhere on the left half of the screen to walk or steer (the stick appears under your thumb); PUNCH, KICK, F and RUN buttons on the right |

Start straight in this mode with `?libre=1` (on foot) or `?libre=moto` (on the bike).

## What is modelled

- **The street plan** comes from OpenStreetMap: the loop, the side streets, the compounds, parks and fields are at their real positions and real scale. Roads are then checked against Google Maps: the whole built-up area was compared with Google Maps tiles at zoom 18, and the roughly 5 km of lanes, alleys and compound roads that OpenStreetMap has but Google Maps does not draw (748 pieces of 10 m, listed in `tools/data/not_on_google.json`) are left out, so the town has no streets that are not on the map.
- **The Postal Ground**: the black-soil field with its football lines and cricket wicket, the curved paver walk, the stepped gallery at the south end, the "समता मैदान" gate, the cream arch on B. C. Mor Marg, floodlights, parked two-wheelers, tea stalls and players.
- **Shops and malls**: 35 real businesses on their streets, among them Trends at Westend Mall, Reliance Digital, JioMart / Smart Superstore, Tanishq, Titan World, Bank of Baroda, local fashion stores, hotels and cafés.
- **Landmarks**: Head Post Office, District Collector Office and its arch, District and Sessions Court, the District Women's Hospital, Shivtirth (the equestrian statue of Chhatrapati Shivaji Maharaj), Sanvidhan Chowk, the new ST bus stand, City Police Station, the roundabout, City Park, Kedareshwar temple, Jama Masjid, water towers and the hills around the town.
- **Weather and time of day** (key **T**): morning, sunset, night with the Durga Utsav lights, monsoon rain, thunderstorm.
- **Navratri Durga procession**: every so often a decorated truck takes over a chowk with a huge idol of Durga Mata (ten arms, trident, her lion, Mahishasura underfoot), dhol players and dancers. Stop for it and she blesses you.
- **NATRAJ MUSIC ACADEMY, YAVATMAL ( MAIN LINE )**: a huge hoarding stands on the median of Post Office Road, and more hoardings, roadside boards and banners strung across the street repeat about every 235 m.
- **Ajzz**, the on-board voice, in Marathi (with a Varhadi flavour) and Hindi, with Yavatmal's own street food (Budhi's chiwda, anda rice, goli vada pav) and the NATRAJ MUSIC ACADEMY advert whenever one of its boards comes up.
- **Radio**: five stations of Indian instruments, synthesised live.

### How close is it to the real place?

The layout is measured. The look is a stylised reconstruction: landmarks were modelled in code from the map and from public photos, and ordinary houses are generated along the real streets (OpenStreetMap holds very few building outlines for Yavatmal). The named shops stand where public map listings put them, to within a building or so; their facades are simplified drawings, without logos, and many smaller businesses are missing. Expect to recognise the places, not to find every building as it stands.

Shop names and trade marks belong to their owners. They appear only as scenery; this fan project is not affiliated with or endorsed by any of them.

## Controls

| | |
|---|---|
| Steer | Left / Right, or A / D |
| Get out and walk / ride the RX100 | G / B |
| Accelerate | Up, or W |
| Brake | Down, S or Space |
| Camera view | V, or the camera button |
| Weather and time | T, or the weather button |
| Crash mode on / off | C |
| Board / leave the helicopter | F, next to it on the Natraj roof |
| Helicopter: climb, descend | Space, Shift or X |
| Helicopter: fire the gun, rockets | J or hold click, K or right-click |
| Next radio track | R |
| Mute | M |
| Best runs | L |
| Phone | tilt to steer, one finger to accelerate, two fingers to brake |

URL options: `?mode=normal` calm drive without crashes, `?meteo=night|monsoon|thunder|morning`, `?navratri=1` start the procession soon, `?s0=1300` start further along the loop,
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

The loop, the landmark positions and the building rules are at the top of `tools/gen_map.py`; the models are in `src/ville.js`. `tools/data/not_on_google.json` lists the 10 m road pieces (`[x0, z0, x1, z1]` in game metres) that the generator skips because Google Maps does not show them; delete an entry to bring that piece back.

## Credits and licences

- **Map data** © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, under the Open Database Licence (ODbL) 1.0. This covers `tools/data/osm_yavatmal.json` and the data derived from it in `src/mapdata.js`.
- **Code**: MIT, see `LICENSE`. Original code © 2026 Lovis Odin; Marine Drive and Yavatmal modifications © 2026 their contributors, under the same licence.
- **Shader materials** adapted from [GLSL Studies](https://github.com/gokayfem/glsl-studies) by Gökay Aydoğan (MIT), and the other helpers listed in `THIRD_PARTY_NOTICES.md`.
- **Voice lines** in `sons/ajzz/`, where present, are generated with [AI4Bharat Indic Parler-TTS](https://huggingface.co/ai4bharat/indic-parler-tts) (Apache-2.0) by `tools/record_voice.py`. Without them the browser's own speech is used.
- Public map views, business listings and visitors' photos were looked at for reference; no imagery is copied into this repository.

The car, crash, glass, skid and horn sounds in `sons/` and the eight scanned pedestrian characters in `persos/` come from Low Sun by Lovis Odin, who gave permission to use them in this project. Treat them as his work: they are not covered by this repository's MIT licence, so ask him before reusing them elsewhere. The game repaints three of the characters as the tapori, the dada and the havaldar (`src/tenues.js`); `?persos=inde` switches to code-built characters. Other sounds (punches, grunts, footsteps, the motorbike) are free samples credited in `THIRD_PARTY_NOTICES.md`; the radio music is synthesised live.
