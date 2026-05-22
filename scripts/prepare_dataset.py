# scripts/prepare_dataset.py
# Usage:
#   pip install requests python-slugify tqdm
#   python scripts/prepare_dataset.py --csv perfumes_list.csv --out dataset_parfums --per 300 --delay 0.6 --resume
import os
import time
import argparse
import requests
import csv
import random
import logging
from slugify import slugify
from urllib.parse import urlparse
from tqdm import tqdm

# -----------------------------
# Config / Logging
# -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("prepare_dataset")

HEADERS_TEMPLATE = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
    "Mozilla/5.0 (KarmaDataset/1.0)"
]

def safe_slug(s):
    return slugify(s)[:100]

# -----------------------------
# DuckDuckGo helpers (robust)
# -----------------------------
def ddg_get_vqd(session, query, tries=4):
    """Try to obtain vqd token from duckduckgo. Return None on failure."""
    for attempt in range(tries):
        try:
            session.headers.update({"User-Agent": random.choice(HEADERS_TEMPLATE)})
            resp = session.post("https://duckduckgo.com/", data={"q": query}, timeout=12)
            if resp.status_code != 200:
                logger.debug(f"vqd post status {resp.status_code}, attempt {attempt+1}")
                time.sleep(0.8 * (attempt+1))
                continue
            txt = resp.text
            if "vqd='" in txt:
                return txt.split("vqd='")[1].split("'")[0]
            if 'vqd="' in txt:
                return txt.split('vqd="')[1].split('"')[0]
            # not found
            logger.debug("vqd token not present in page (attempt %d)" % (attempt+1))
        except Exception as e:
            logger.debug("vqd attempt error: %s" % e)
            time.sleep(0.8 * (attempt+1))
    return None

def ddg_search_images(session, query, max_results=50):
    """Search images using DuckDuckGo i.js endpoint. Returns list of result dicts."""
    vqd = ddg_get_vqd(session, query)
    if not vqd:
        logger.warning(f"No vqd token for query: {query}")
        return []
    params = {"l":"us-en","o":"json","q":query,"vqd":vqd,"f":",,,"}
    url = "https://duckduckgo.com/i.js"
    results = []
    tries = 0
    while len(results) < max_results and tries < 8:
        try:
            session.headers.update({"User-Agent": random.choice(HEADERS_TEMPLATE)})
            resp = session.get(url, params=params, timeout=15)
            if resp.status_code != 200:
                logger.debug(f"i.js status {resp.status_code}")
                tries += 1
                time.sleep(0.8 * tries)
                continue
            data = resp.json()
            batch = data.get("results", []) or []
            results.extend(batch)
            if "next" not in data:
                break
            url = "https://duckduckgo.com" + data.get("next")
            time.sleep(0.3 + random.random()*0.5)
        except ValueError as e:
            logger.debug("JSON decode error: %s" % e)
            break
        except Exception as e:
            logger.debug("search error: %s" % e)
            tries += 1
            time.sleep(0.8 * tries)
    return results[:max_results]

# -----------------------------
# Utilities: extract image url + download with retries
# -----------------------------
def extract_image_url(item):
    """Robust extraction of an image URL from the DuckDuckGo result item."""
    if not item:
        return None
    # common keys
    for key in ("image","thumbnail","url","src","media","icon"):
        val = item.get(key)
        if isinstance(val, str) and val.startswith("http"):
            return val
        # sometimes thumbnail is nested dict
        if isinstance(val, dict):
            for sub in ("url","src","data","value"):
                subval = val.get(sub)
                if isinstance(subval, str) and subval.startswith("http"):
                    return subval
    # fallback: scan values for http string
    for v in item.values():
        if isinstance(v, str) and v.startswith("http"):
            return v
    return None

def download_file(session, url, dest, timeout=15, tries=3, min_bytes=2000):
    """Download with retries and simple file-size check."""
    for attempt in range(tries):
        try:
            session.headers.update({"User-Agent": random.choice(HEADERS_TEMPLATE)})
            r = session.get(url, stream=True, timeout=timeout)
            r.raise_for_status()
            # write temp file first
            tmp = dest + ".tmp"
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(8192):
                    if chunk:
                        f.write(chunk)
            # quick check
            size = os.path.getsize(tmp)
            if size < min_bytes:
                logger.debug(f"Downloaded file too small ({size} bytes), discarding: {url}")
                os.remove(tmp)
                raise Exception("file too small")
            os.replace(tmp, dest)
            return True
        except Exception as e:
            logger.debug(f"download error ({attempt+1}/{tries}) for {url}: {e}")
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except:
                    pass
            time.sleep(0.6 * (attempt+1))
    return False

# -----------------------------
# Main prepare function
# -----------------------------
def prepare(csv_path, out_root="dataset_parfums", per=300, delay_between_classes=1.0, resume=False, max_results_factor=3):
    os.makedirs(out_root, exist_ok=True)
    session = requests.Session()
    # helpful header initially
    session.headers.update({"User-Agent": random.choice(HEADERS_TEMPLATE)})
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = [r for r in reader]
    logger.info(f"Loaded {len(rows)} classes from {csv_path}")
    for row in tqdm(rows, desc="classes"):
        name = row.get("perfume_name") or row.get("name") or row.get("title") or row.get("product")
        brand = row.get("brand","")
        if not name:
            logger.debug("Skipping row with no name")
            continue
        query = f"{brand} {name} perfume bottle".strip()
        slug = safe_slug(name)
        class_dir = os.path.join(out_root, slug)
        os.makedirs(class_dir, exist_ok=True)
        existing = len([n for n in os.listdir(class_dir) if n.lower().endswith((".jpg",".jpeg",".png",".webp"))])
        if resume and existing >= per:
            tqdm.write(f"Skipping {name}: already {existing} images")
            time.sleep(delay_between_classes)
            continue
        # do the search
        max_search = per * max_results_factor
        items = ddg_search_images(session, query, max_results=max_search)
        if not items:
            tqdm.write(f"Saved {existing} images for '{name}' (0 new - no search results)")
            time.sleep(delay_between_classes)
            continue
        saved = existing
        idx = existing
        for item in items:
            url = extract_image_url(item)
            if not url:
                continue
            # make extension robust
            parsed = urlparse(url)
            ext = os.path.splitext(parsed.path)[1]
            if ext.lower() not in (".jpg",".jpeg",".png",".webp"):
                # sometimes url ends with query params - default to .jpg
                ext = ".jpg"
            fname = f"{slug}-{idx:05d}{ext}"
            dest = os.path.join(class_dir, fname)
            # if file exists, bump index
            if os.path.exists(dest):
                idx += 1
                continue
            ok = download_file(session, url, dest)
            if ok:
                saved += 1
                idx += 1
                # debug log every 10 saved
                if saved % 10 == 0:
                    tqdm.write(f"Saved {saved} images for '{name}'")
            else:
                logger.debug(f"Failed download: {url}")
            if saved >= per:
                break
            time.sleep(0.12 + random.random() * 0.18)
        tqdm.write(f"Saved {saved} images for '{name}'")
        time.sleep(delay_between_classes)

# -----------------------------
# CLI
# -----------------------------
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True, help="CSV list (perfumes_list.csv)")
    p.add_argument("--out", default="dataset_parfums", help="output folder")
    p.add_argument("--per", type=int, default=300, help="images per class target")
    p.add_argument("--delay", type=float, default=0.6, help="delay between classes (s)")
    p.add_argument("--resume", action="store_true", help="skip classes already having >= per images")
    args = p.parse_args()

    CSV = args.csv
    OUT = args.out
    PER = args.per
    DELAY = args.delay
    RESUME = args.resume

    if not os.path.exists(CSV):
        logger.error("CSV file not found: %s" % CSV)
        raise SystemExit(1)

    logger.info(f"Starting prepare: csv={CSV}, out={OUT}, per={PER}, delay={DELAY}, resume={RESUME}")
    prepare(CSV, out_root=OUT, per=PER, delay_between_classes=DELAY, resume=RESUME)
    logger.info("Done.")
