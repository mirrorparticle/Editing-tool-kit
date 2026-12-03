# Maps

## India: always the official boundary
India's official map includes **Pakistan-occupied Kashmir (incl. Gilgit-Baltistan) and Aksai Chin**.
Default datasets (Natural Earth "de facto", OSM, most web maps) cut those areas off. Never use them for India.

- File: `assets/maps/south_asia_ind.geojson` (~0.7 MB): Natural Earth 10m admin-0 countries,
  **India point of view** (`geojson/ne_10m_admin_0_countries_ind.geojson` in nvkelso/natural-earth-vector),
  cut to South Asia (lon 55-105, lat -2-45) and simplified to ~0.02 deg. Neighbours are drawn as India sees them too.
- Need a wider area or more detail? Re-cut from the full 13 MB file (same source; script in LEARNINGS / below).
- Check before delivery: point-in-polygon tests for Gilgit (74.3, 35.9), Muzaffarabad (73.47, 34.37) and
  Aksai Chin (79.5, 35.2) must all return India, and a still frame must show the full Kashmir crown.
- Frame the camera so the crown (lat ~37) is not cut off by the top of the frame.
- In After Effects: import the shape as a PNG/SVG rendered from this file (never AE's or stock maps).
  Filmit `map_create` / stock maps: do NOT use for India unless you have verified the boundary.

## Projection used in the animatics
Equirectangular with cos(lat0) x-scaling (lat0 = 20 for India), K = 30 px per degree at zoom 1.
Credit on screen: "Map: India official boundary (Natural Earth, India view)".
