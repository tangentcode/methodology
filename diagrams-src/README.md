# Diagram sources

Mermaid sources for the pre-rendered SVGs in `assets/diagrams/`. To re-render:

    npx -y @mermaid-js/mermaid-cli -i loop.mmd -o ../assets/diagrams/loop.svg -c mermaid-config.json -b white
    npx -y @mermaid-js/mermaid-cli -i board.mmd -o ../assets/diagrams/board.svg -c mermaid-config.json -b white

`petri.py` is different. It is a plain Python script (standard library only) that draws the board as a Petri net, in portrait, straight to SVG. Edit its tables of columns and steps, then re-render:

    python3 petri.py ../assets/diagrams/petri.svg
