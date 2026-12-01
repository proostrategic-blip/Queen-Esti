# Queen Esti — static creator website

Plain HTML, CSS, and JavaScript. `npm run build` creates seven prerendered route folders in `dist/`; each route loads directly from static hosting. `npm start` prepares and serves the local preview at `http://127.0.0.1:3000/`.

## Routes

- `/` Home
- `/booking` browser-only Details → Review → Ready request composer
- `/gallery` Queen Esti’s selected photographs with progressive reveal and accessible viewer
- `/links` the eight supplied official destinations
- `/policies` booking information
- `/privacy` privacy details, available without entering
- `/exit` ungated exit page

## Images

The supplied `Esti Castle_2026_12_01` photo set is processed into local responsive WebP variants. Thumbnails use lazy loading; larger viewer images are fetched only when opened. To regenerate the image manifest and derivatives, run:

```powershell
python scripts/prepare-assets.py --source "C:\Users\Nasrallah\Downloads\xbd-downloader\Esti Castle_2026_12_01"
```

The production build publishes assigned derivatives from `assets/images/` and never copies source filenames or source photo metadata. Queen Esti’s copper silhouette logo is `assets/images/queen-esti-logo.webp`.

## Local preview

```powershell
npm start
```

The preview uses `http://127.0.0.1:3000/`. The booking email and final site domain are unset, so email handoff and canonical URLs remain disabled until those owner details are supplied.

## Checks

The project includes `npm run test:booking` for booking rules. The preview build remains static and does not contact third-party services except when a visitor intentionally follows one of Queen Esti’s supplied links.
