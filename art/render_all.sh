#!/bin/sh
# Renders every layer into art/layers, two at a time, then packs them.
cd "$(dirname "$0")" || exit 1
{
  for s in light mid dark; do echo "render_layers.py blade-plate-$s"; echo "render_layers.py blade-hilt-$s"; echo "render_layers.py suns-plate-$s"; echo "render_layers.py jump-plate-$s"; done
  echo "render_layers.py moon"; echo "render_layers.py jump-bg-light"; echo "render_layers.py jump-bg-dark"
  for i in 0 1 2 3 4 5 6 7 8; do echo "render_layers.py ship-$i"; done
  for s in light mid dark lit; do echo "scenes/lamps.py plate-$s"; done
  for s in light mid dark; do echo "scenes/lamps.py bot-$s"; echo "scenes/lamps.py wheel-$s"; done
} | xargs -P 2 -L 1 python3
python3 pack.py
