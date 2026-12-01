import argparse, json, re
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'images'
MANIFEST = ROOT / 'config' / 'assets.json'

parser = argparse.ArgumentParser(description='Generate local Queen Esti WebP crops and responsive gallery metadata.')
parser.add_argument('--source', type=Path, required=True, help='Folder containing the supplied Queen Esti JPEGs.')
args = parser.parse_args()
source_dir = args.source.expanduser().resolve()
files = sorted((p for p in source_dir.iterdir() if p.is_file() and p.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp'}), key=lambda p: p.name.casefold())
if not files:
    raise SystemExit(f'No supported images found in {source_dir}')

OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob('esti-*.webp'):
    old.unlink()

# These three approved photos anchor the homepage while the complete supplied set lives in the gallery.
featured_sources = {'heroPortrait': 54, 'introPortrait': 56, 'galleryLead': 65}
assets = []
def fit(image, width, ratio, focal=(.5, .5)):
    return ImageOps.fit(image, (width, round(width / ratio)), method=Image.Resampling.LANCZOS, centering=focal)
def save(image, name, quality=80):
    path = OUT / name
    image.save(path, 'WEBP', quality=quality, method=6)
    return {'src': '/' + path.relative_to(ROOT).as_posix(), 'width': image.width, 'height': image.height, 'type': 'image/webp'}
def landscape_hint(name):
    text = name.casefold()
    if any(key in text for key in ('car', 'auto')): return 'in a car setting'
    if any(key in text for key in ('garden', 'summer', 'sun', 'golden', 'outdoor', 'patio', 'brick')): return 'in an outdoor setting'
    if any(key in text for key in ('bed', 'bedroom', 'sofa', 'couch', 'pillow')): return 'in a relaxed home setting'
    if any(key in text for key in ('shoe', 'heel', 'sandal')): return 'with shoes nearby'
    if any(key in text for key in ('close', 'wrinkle', 'detail', 'sole')): return 'in a close-up pose'
    return 'in a home-studio pose'

# Build named showcase crops from the same supplied originals.
for role, index in featured_sources.items():
    if index > len(files):
        raise SystemExit(f'Need at least {index} source images for {role}; found {len(files)}.')
    source = files[index - 1]
    with Image.open(source) as opened:
        original = ImageOps.exif_transpose(opened).convert('RGB')
    if role == 'heroPortrait':
        ratio, widths, mobile_widths = 6/7, [480, 768, 1200, 1600], [480, 768]
        alt = 'Queen Esti raising her feet toward the camera in an outdoor seating area.'
        id = role
    elif role == 'introPortrait':
        ratio, widths, mobile_widths = 4/5, [400, 800, 1200], []
        alt = 'Queen Esti seated indoors with her feet raised near a soft ottoman.'
        id = role
    else:
        ratio, widths, mobile_widths = 16/9, [768, 1200, 1600], [480, 768]
        alt = 'Queen Esti posing in a garden seating area.'
        id = role
    variants = [save(fit(original, width, ratio), f'{id}-{width}.webp') for width in widths]
    mobile = [save(fit(original, width, 4/5), f'{id}-mobile-{width}.webp') for width in mobile_widths]
    viewer = ImageOps.contain(original, (2000, 2000), method=Image.Resampling.LANCZOS)
    viewer_path = OUT / f'{id}-viewer.webp'
    save(viewer, viewer_path.name, quality=82)
    src = variants[-2]['src'] if len(variants) > 1 else variants[-1]['src']
    chosen = next(v for v in variants if v['src'] == src)
    semantic_role = {'heroPortrait': 'hero', 'introPortrait': 'intro', 'galleryLead': 'gallery-lead'}[role]
    assets.append({'id': id, 'role': semantic_role, 'type': 'image', 'category': None, 'order': 0,
        'requiredForLaunch': role in {'heroPortrait', 'introPortrait', 'galleryLead'}, 'published': True, 'ownerApproved': True,
        'sourceOriginal': None, 'src': src, 'mobileSrc': mobile[-1]['src'] if mobile else None,
        'viewerSrc': '/' + viewer_path.relative_to(ROOT).as_posix(), 'posterSrc': None,
        'width': chosen['width'], 'height': chosen['height'], 'variants': variants, 'mobileVariants': mobile,
        'alt': alt, 'caption': '', 'frameRatioDesktop': '6:7' if role == 'heroPortrait' else ('4:5' if role == 'introPortrait' else '16:9'),
        'frameRatioMobile': '4:5', 'focalPointDesktop': {'x': 50, 'y': 50}, 'focalPointMobile': {'x': 50, 'y': 48},
        'reviewNote': f'Queen Esti source photo {index:03d}; responsive local WebP derivatives.'})

for index, source in enumerate(files, 1):
    with Image.open(source) as opened:
        original = ImageOps.exif_transpose(opened).convert('RGB')
    image_id = f'esti-{index:03d}'
    variants = [save(fit(original, width, 3/4), f'{image_id}-{width}.webp', quality=78) for width in (400, 800)]
    viewer = ImageOps.contain(original, (2000, 2000), method=Image.Resampling.LANCZOS)
    viewer_path = OUT / f'{image_id}-viewer.webp'
    save(viewer, viewer_path.name, quality=82)
    src = variants[-1]['src']
    assets.append({'id': image_id, 'role': 'gallery-grid', 'type': 'image', 'category': 'portraits', 'order': index,
        'requiredForLaunch': False, 'published': True, 'ownerApproved': True, 'sourceOriginal': None,
        'src': src, 'mobileSrc': variants[0]['src'], 'viewerSrc': '/' + viewer_path.relative_to(ROOT).as_posix(), 'posterSrc': None,
        'width': variants[-1]['width'], 'height': variants[-1]['height'], 'variants': variants,
        'mobileVariants': [], 'alt': f"Queen Esti’s feet {landscape_hint(source.stem)} (photo {index:03d}).", 'caption': '',
        'frameRatioDesktop': '3:4', 'frameRatioMobile': '3:4',
        'focalPointDesktop': {'x': 50, 'y': 50}, 'focalPointMobile': {'x': 50, 'y': 50},
        'reviewNote': f'Queen Esti source photo {index:03d}; lazy-loaded optimized WebP preview.'})

manifest = {'schemaVersion': 1, 'originalsIncluded': False,
    'publishedManifestRule': 'Emit only ownerApproved=true, published=true, assigned derivative paths; no private source paths or draft records.',
    'assets': assets,
    'socialShare': {'id': 'socialShare', 'providedInPackage': 'Queen Esti source photo 054',
        'publicPath': '/assets/images/heroPortrait-1200.webp', 'width': 1200, 'height': 1400,
        'alt': 'Queen Esti official website', 'type': 'brand-graphic', 'usesPersonPhoto': True}}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Prepared responsive WebP images from {len(files)} supplied photos; {len(assets)} public asset records.')

