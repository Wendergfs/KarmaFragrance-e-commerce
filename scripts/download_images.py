# scripts/download_images.py
# pip install requests pandas tqdm python-slugify
import os, time, argparse, requests
import pandas as pd
from slugify import slugify
from tqdm import tqdm
from urllib.parse import urlparse

HEADERS = {"User-Agent":"Mozilla/5.0 (Karma/1.0)"}

def safe_fname(s):
    return slugify(s)[:120]

def fetch_vqd(session, query):
    try:
        r = session.post("https://duckduckgo.com/", data={"q": query}, timeout=10, headers=HEADERS)
        text = r.text
        if "vqd='" in text:
            return text.split("vqd='")[1].split("'")[0]
        if 'vqd="' in text:
            return text.split('vqd="')[1].split('"')[0]
    except:
        return None

def ddg_images(session, query, max_results=20):
    vqd = fetch_vqd(session, query)
    if not vqd:
        return []
    params = {"l":"us-en","o":"json","q":query,"vqd":vqd,"f":",,,"}
    url = "https://duckduckgo.com/i.js"
    results=[]
    try:
        while len(results) < max_results:
            r = session.get(url, params=params, timeout=12, headers=HEADERS)
            if r.status_code!=200: break
            data = r.json()
            results.extend(data.get("results",[]))
            if "next" not in data: break
            url = "https://duckduckgo.com" + data.get("next")
            time.sleep(0.3)
    except Exception:
        pass
    return results[:max_results]

def download(url, dest):
    try:
        r = requests.get(url, stream=True, timeout=12, headers=HEADERS)
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
        return True
    except Exception:
        return False

def main(csv_path, out_dir="dataset/images", per=200, limit=None, delay=0.6):
    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(csv_path, dtype=str).fillna("")
    rows = df.to_dict(orient="records")
    if limit: rows=rows[:limit]
    session = requests.Session()
    idx=0
    for row in tqdm(rows):
        name = row.get("perfume_name") or row.get("name") or ""
        brand = row.get("brand","")
        if not name: continue
        query = f"{brand} {name} perfume bottle"
        imgs = ddg_images(session, query, max_results=per*2)
        saved=0
        for r in imgs:
            url = r.get("image") or r.get("thumbnail") or r.get("url")
            if not url: continue
            ext = os.path.splitext(urlparse(url).path)[1] or ".jpg"
            fname = f"{safe_fname(name)}-{idx}{ext}"
            dest = os.path.join(out_dir, fname)
            ok = download(url, dest)
            if ok:
                saved+=1
                idx+=1
            if saved>=per: break
            time.sleep(0.2)
        time.sleep(delay)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--csv", required=True)
    p.add_argument("--out", default="dataset/images")
    p.add_argument("--per", type=int, default=200)
    p.add_argument("--limit", type=int, default=None)
    args=p.parse_args()
    main(args.csv, args.out, per=args.per, limit=args.limit)
