"""
Stáhne fotky z www.tropicalsun.cz a uloží je do photos/
"""
import urllib.request
import urllib.parse
import re
import os
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE_URL = "http://www.tropicalsun.cz/"
PAGES = [
    "http://www.tropicalsun.cz/index.php",
    "http://www.tropicalsun.cz/fotogalerie.php",
]
OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'photos')

def fetch(url):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode('utf-8', errors='replace')

def fetch_binary(url):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def extract_images(html, base):
    srcs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', html, re.I)
    full = []
    for s in srcs:
        if s.startswith('data:'):
            continue
        url = s if s.startswith('http') else urllib.parse.urljoin(base, s)
        full.append(url)
    return full

def filter_photos(urls):
    keep = []
    skip = re.compile(r'(icon|logo|pixel|sprite|thumb|\.gif$|1x1|spacer|arrow|btn|star|bg-|nav_)', re.I)
    for u in urls:
        path = urllib.parse.urlparse(u).path.lower()
        if not re.search(r'\.(jpg|jpeg|png|webp)$', path):
            continue
        if skip.search(path):
            continue
        keep.append(u)
    return list(dict.fromkeys(keep))

def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    all_imgs = []
    for page in PAGES:
        print(f"Stahuji: {page}")
        try:
            html = fetch(page)
            imgs = extract_images(html, page)
            all_imgs.extend(imgs)
            print(f"  -> {len(imgs)} obrázků nalezeno")
        except Exception as e:
            print(f"  ERR: {e}")

    photos = filter_photos(all_imgs)
    print(f"\nFotky k stažení: {len(photos)}")
    for u in photos:
        print(f"  {u}")

    if not photos:
        print("\nŽádné fotky nenalezeny.")
        sys.exit(1)

    print(f"\nStahuji do {OUT_DIR}/ ...")
    saved = 0
    for i, url in enumerate(photos, 1):
        ext = os.path.splitext(urllib.parse.urlparse(url).path)[1] or '.jpg'
        if not ext.lower().lstrip('.') in ('jpg','jpeg','png','webp'):
            ext = '.jpg'
        fname = f"foto-{i}{ext}"
        fpath = os.path.join(OUT_DIR, fname)
        try:
            data = fetch_binary(url)
            if len(data) < 2000:
                print(f"  SKIP {fname} (prilis maly: {len(data)} B)")
                continue
            with open(fpath, 'wb') as f:
                f.write(data)
            print(f"  OK {fname}  ({len(data)//1024} kB)  <- {url}")
            saved += 1
        except Exception as e:
            print(f"  ERR {url}: {e}")

    print(f"\nHotovo. Stazeno {saved} fotek.")

if __name__ == '__main__':
    main()
