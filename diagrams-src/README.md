# Diagram sources

Mermaid sources for the pre-rendered SVGs in `assets/diagrams/`. To re-render:

    npx -y @mermaid-js/mermaid-cli -i loop.mmd -o ../assets/diagrams/loop.svg -c mermaid-config.json -b white
    npx -y @mermaid-js/mermaid-cli -i board.mmd -o ../assets/diagrams/board.svg -c mermaid-config.json -b white

`petri.py` is different. It is a plain Python script (standard library only) that draws the board as a Petri net, in portrait, straight to SVG. Edit its tables of columns and steps, then re-render:

    python3 petri.py ../assets/diagrams/petri.svg

## petri.gsd: the Petri net as a gs-sketch diagram

`petri.gsd` is the same Petri net as `petri.py` draws, written as a platform gs-sketch diagram. It is the future source of the figure. Every column is a `gs-node` with `data-kind="place"` and the id of the board column (`in-progress`, `human-review`, and so on). Every move is a `gs-node` with `data-kind="transition"`, and every arc is a `gs-edge` from one id to another, so a program can read the net from the file.

`render-gsd.sh` draws it with the platform's own gs-sketch element, inside a platform checkout, with the platform's test setup (vitest and happy-dom). You need a checkout of `tangentcode/platform` where `npm ci` has run:

    PLATFORM_DIR=/path/to/platform ./render-gsd.sh petri.gsd /tmp/petri-gsd.svg

The figure on the site is still `assets/diagrams/petri.svg`, from `petri.py`, because the gs-sketch render is not as good yet. Its return arcs are curves that overlap, the lines are thin, the arrowheads are small, and the place outlines are all black. Replace `petri.svg` with the render, and delete `petri.py`, when gs-sketch can draw the figure as well.
