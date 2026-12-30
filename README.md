# Light side, dark side

Four light and dark mode sliders you can play with. Drag the knob, or tap it, and the whole page changes from day to night.

**[Try them live](https://sydbaret.github.io/light-side-dark-side/)**

![The four sliders, caught halfway between light and dark](preview/sliders.jpg)

| Slider | What happens | Link |
| --- | --- | --- |
| The Two-Sided Blade | A gold blade is swallowed by its handle while a violet one grows behind it | [Open](https://sydbaret.github.io/light-side-dark-side/#blade) |
| Two Suns, One Ember Moon | Two suns set through a stone arch and a cracked, glowing moon rises | [Open](https://sydbaret.github.io/light-side-dark-side/#suns) |
| The Long Jump | A glider leaves a bright planet, the stars stretch, and it arrives in deep space | [Open](https://sydbaret.github.io/light-side-dark-side/#jump) |
| The Lamplighter | A one-wheeled robot rolls through a spaceport town, switching on the street lamps | [Open](https://sydbaret.github.io/light-side-dark-side/#lamps) |

The sliders work with a mouse, touch and the keyboard (Space, Enter and the arrow keys). "Hide text" clears the page for screen recording.

## Run it

There is nothing to install. Open `index.html` in a browser, or use `dist/four-sliders.html`, which is the whole page in one file.

## How it is made

The pictures are 3D scenes rendered in Blender and split into layers. The page puts the layers back together in WebGL shaders, which also draw everything that moves: the blade, the skies, the stretched stars, the robot's eye and the lamp light. Sparks are drawn on a second canvas, and the sound is generated in the browser.

```
index.html            the page
css/style.css         layout and text
js/app.js             slider control, drawing, sparks and sound
js/shaders/           one shader per slider, plus shared helpers
js/art.js             the picture layers, packed as WebP (generated)
art/scenes/           the 3D scenes, written in Python for Blender
art/lib.py            shared modelling, materials and rendering
art/render_layers.py  renders the layers for the blade, suns and jump
art/render_all.sh     renders every layer again
art/pack.py           packs art/layers into js/art.js and dist/
art/layers/           the rendered layers
dist/                 the page in a single file
tests/sliders.js      tries tap, drag and keyboard on every slider
```

## Change the art

```sh
pip install -r art/requirements.txt
python3 art/render_layers.py moon        # render one layer
python3 art/scenes/lamps.py bot-light    # the Lamplighter's layers
python3 art/pack.py                      # put them into the page
```

`SPP=128` before a render command gives a cleaner picture and takes longer.
