# Study site

Static site for the UrbanSound8K salience study. Data comes only from validated results through `build/project_data.py`.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json)
- `npm run check` compares dist/data.json back to claims.json and results/
- `python3 tools/check_export.py <export.json>` checks a downloaded comparison
- `SITE_BASE=/path/ npm run build` sets the base path
