# Chronoglobe data pipeline

From this directory, run `uv run python -m chronoglobe_pipeline all` to build
and validate both datasets. uv manages Python 3.13 and the dependencies.

| Step | Result |
| --- | --- |
| `borders` | Writes Natural Earth countries except Antarctica to `public/data/borders/ne-modern.geojson` and indexes the snapshot in `index.json`. |
| `metrics` | Writes observed OWID values to `public/data/metrics/<id>.json` and metadata to `public/data/metrics/index.json`. Missing years stay null. |
| `validate` | Checks the generated files offline for duplicate border IDs, geometry and label issues, country codes, and series lengths. |

Replace `all` with a step name to run it alone. Downloads are cached under
`data/raw/` at the repository root. Remove a cached file to refresh it on
the next build. Refresh each OWID CSV and its metadata together.
