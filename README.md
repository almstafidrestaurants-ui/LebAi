# Leb AI | لبنان بذكاء

Mobile-first bilingual Arabic/English, dependency-free local business and services finder. GitHub Pages-ready static web/PWA source. No API key is required.

## Quick start
1. Extract the ZIP. Upload its contents (including `index.html`, `assets`, `data`, `scripts`) to a new repository named Leb-AI.
2. In GitHub: Settings → Pages → Deploy from a branch → main → /(root) → Save.
3. Visit the published HTTPS address. Install from a compatible browser's menu, or use that address in your Android project.
4. For local development: `python -m http.server 8080`, then open http://localhost:8080. Directly opening index.html also supports the bundled directory, but browser features requiring a secure context may be unavailable.

Read [README-AR.md](README-AR.md) for Arabic instructions.

## Data
On 2026-12-18 the imported OSM snapshot contains **13,890 points of interest across 20 categories**, plus 1,904 named localities in Lebanon. This is not a complete or official nationwide registry. Phone numbers, hours, URLs and other attributes are shown only when included in the source, and may be stale. Locality inferred from nearby coordinates is approximate. Distance is straight-line distance, not a driving estimate. No live opening-status or rating claims.

Data © OpenStreetMap contributors. [OpenStreetMap copyright](https://www.openstreetmap.org/copyright). Extract source: [Geofabrik Lebanon](https://download.geofabrik.de/asia/lebanon/). The derivative database is available in `data/places.json` and `data/cities.json` under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See [LICENSE-DATA.md](LICENSE-DATA.md). The source is not a database of private individuals.

## Update data
Download the latest Lebanon .osm.pbf from the Geofabrik page. Install Python with GDAL/OGR and GDAL's OSM config (on Debian/Ubuntu: python3-gdal, gdal-bin).
```sh
/usr/bin/python3 scripts/import-osm.py /path/to/lebanon-latest.osm.pbf
python3 scripts/build-data.py
```
After updates, increment CACHE in sw.js to replace the offline cache. The database and site are static; there is no server-side synchronization. See metadata.json for source/date/counts.

## Implementation
- Smart search uses local category, place, phrase and attribute matching, not an AI API.
- GPS is optional; coordinates remain in the page session for ranking by distance. Site location data is not transmitted by its JavaScript. Browser voice recognition is optional and may be processed by the browser provider.
- Favorites, local profile, and additions are stored in localStorage on the device. Local additions can be exported; they are not publicly published or verified.
- Public business/username lookup opens public platform search links; it does not identify account owners, correlate private profiles, or discover personal phone numbers.
- Offline directory works after a successful online visit and service-worker cache installation. External map/directions/social/web links need connectivity.
- Logo artwork is an original generated illustration incorporating Lebanon's flag, Raouche and airport imagery. The hero is an illustrative generated image, not a documentary photograph.
- This is the web source, not a compiled or signed Android AAB. Before publication, configure an Android wrapper or TWA, package name, version, signing, permissions, privacy disclosures and Play Console review. No ad SDK is installed.

## App identity
- Display name: Leb AI
- GitHub repository: Leb-AI
- Suggested Android application ID (for the future native wrapper): com.almstafid.lebai
