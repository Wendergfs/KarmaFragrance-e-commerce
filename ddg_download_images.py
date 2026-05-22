#!/usr/bin/env python3
"""
ddg_download_images.py
Télécharge des images via DuckDuckGo pour un CSV de produits (brand + title).
Usage:
  python ddg_download_images.py --csv /path/to/ebay_womens_perfume.csv --out media/products --titlecol title --brandcol brand --limit 50

Requirements:
  pip install requests pandas tqdm python-slugify
"""

import os
import time
import json
import argparse
import requests
import pandas as pd
from slugify import slugify
from tqdm import tqdm
from urllib.parse import urlparse

# ----------------------------
# DuckDuckGo helper functions
# ----------------------------
def ddg_get_vqd(query, session):
    """
    Obtient le token 'vqd' requis par l'API JS de DuckDuckGo.
    """
    url = "https://duckduckgo.com/"
    r = session.post(url, data={"q": query}, timeout=10)
    if r.status_code != 200:
        return None
    text = r.text
    # extraction robuste du param vqd
    start = text.find("vqd='")
    if start == -1:
        start = text.find('vqd="')
        if start == -1:
            # fallback: try to search pattern vqd=
            idx = text.find("vqd=")
            if idx == -1:
                return None
            # try to extract after vqd=
            part = text[idx:idx+100]
            # naive extraction
            import re
            m = re.search(r"vqd=\\?['\"]?([0-9-]+)\\?['\"]?", part)
            if m:
                return m.group(1)
            return None
    # normally pattern: vqd='...'
    try:
        # common pattern
        vqd = text.split("vqd='")[1].split("'")[0]
        return vqd
    except Exception:
        try:
            vqd = text.split('vqd="')[1].split('"')[0]
            return vqd
        except Exception:
            return None

def ddg_search_images(query, max_results=10, session=None):
    """
    Retourne une liste d'objets image depuis DuckDuckGo.
    """
    if session is None:
        session = requests.Session()
    vqd = ddg_get_vqd(query, session)
    if not vqd:
        return []

    params = {
        "l": "us-en",
        "o": "json",
        "q": query,
        "vqd": vqd,
        "f": ",,,",
        "p": "1"
    }
    api = "https://duckduckgo.com/i.js"
    results = []
    try:
        while len(results) < max_results:
            r = session.get(api, params=params, timeout=10)
            if r.status_code != 200:
                break
            data = r.json()
            batch = data.get("results", [])
            results.extend(batch)
            if "next" not in data or not data["next"]:
                break
            # prepare next url - duckduckgo uses cursor in 'next'
            api = "https://duckduckgo.com" + data.get("next")
            # small sleep to be polite
            time.sleep(0.4)
    except Exception:
        pass
    return results[:max_results]

# ----------------------------
# utilitaires
# ----------------------------
def safe_filename(name):
    name = slugify(name, lowercase=False)
    return name[:120]

def download_binary(url, dest_path, timeout=12):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; KarmaFragranceBot/1.0)"}
        resp = requests.get(url, timeout=timeout, stream=True, headers=headers)
        resp.raise_for_status()
        with open(dest_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        return True, None
    except Exception as e:
        return False, str(e)

# ----------------------------
# Process CSV
# ----------------------------
def process_csv(csv_path, out_dir, title_col="title", brand_col="brand", max_images=3, limit=None, delay=0.6):
    os.makedirs(out_dir, exist_ok=True)
    session = requests.Session()
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    rows = df.to_dict(orient="records")
    if limit:
        rows = rows[:limit]

    manifest = []
    for row in tqdm(rows, desc="rows"):
        brand = (row.get(brand_col) or "").strip()
        title = (row.get(title_col) or "").strip()
        if not title:
            manifest.append({"brand": brand, "title": title, "status": "no_title"})
            continue

        query = f"{brand} {title} perfume bottle".strip()
        # search on DuckDuckGo
        images = ddg_search_images(query, max_results=max_images, session=session)
        saved_path = None
        found_url = None
        status = "no_image_found"

        for img in images:
            # img usually contains 'image', 'thumbnail', 'url'
            img_url = img.get("image") or img.get("thumbnail") or img.get("url") or img.get("source")
            if not img_url:
                # some items have 'image' field under nested key
                img_url = img.get("image")
            if not img_url:
                continue

            # prepare filename
            fname = safe_filename(f"{brand} {title}")
            parsed = urlparse(img_url)
            ext = os.path.splitext(parsed.path)[1]
            if not ext or len(ext) > 6:
                ext = ".jpg"
            dest = os.path.join(out_dir, fname + ext)

            ok, err = download_binary(img_url, dest)
            if ok:
                saved_path = dest
                found_url = img_url
                status = "ok"
                break
            else:
                status = f"download_failed:{err}"
                time.sleep(0.3)

        manifest.append({
            "brand": brand,
            "title": title,
            "query": query,
            "found_url": found_url,
            "saved_path": saved_path,
            "status": status
        })

        time.sleep(delay)

    # save manifest
    manifest_path = os.path.join(out_dir, "manifest.csv")
    pd.DataFrame(manifest).to_csv(manifest_path, index=False, encoding="utf-8")
    print("Done. Manifest saved to:", manifest_path)
    return manifest_path

# ----------------------------
# CLI
# ----------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    parser.add_argument("--out", default="media/products", help="Output directory for images")
    parser.add_argument("--titlecol", default="title", help="Column name for product title")
    parser.add_argument("--brandcol", default="brand", help="Column name for brand")
    parser.add_argument("--max_images", type=int, default=3, help="How many candidate images to try per product")
    parser.add_argument("--limit", type=int, default=None, help="Limit rows (for tests)")
    parser.add_argument("--delay", type=float, default=0.6, help="Delay between products (seconds)")
    args = parser.parse_args()

    process_csv(args.csv, args.out, title_col=args.titlecol, brand_col=args.brandcol,
                max_images=args.max_images, limit=args.limit, delay=args.delay)
