# website

Static site built with Vite and TypeScript.

- `npm ci`, then `npm run build` (runs `build/project_data.py`, then writes `dist/`).
- `npm run check`: `build/check_projection.py` compares the projected data in `public/data.json` back with the run rows and analysis.
- `python3 tools/check_export.py <export.json>`: checks a JSON export from the image bench against `public/data.json`.
- `SITE_BASE` sets the base path (default `./`).

`design-entry.json` and `node_modules/` are local and are not part of the public release.
