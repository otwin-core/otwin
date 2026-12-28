# Rendering the README

The Quickstart drawing is a process flow diagram of the four Python components.
Its layers separate equipment, water lines, initial levels, notes and the frame.
The DXF is in millimetres on paper. Equipment geometry is schematic.

Run from the repository root in an isolated environment with Python 3.12 and Node.js 20+.

```sh
python -m pip install ezdxf==1.4.5 matplotlib resvg-py==0.6.0
npm install --prefix tutorials --no-save --no-package-lock --ignore-scripts d3@7.9.0
node tutorials/architecture.mjs
node tutorials/inflow.mjs
python assets/engineering/pump.py
```

D3 lays out the architecture and plots the saved results of tutorial 10.
The Python script writes and reopens the DXF, audits it, renders the CAD entities
and exports all three PNGs. Font substitution can change text metrics.
Review the PNGs before updating the image URLs in the root README.
