# scripts/generate_sd_images_automatic1111.py
# usage: python generate_sd_images_automatic1111.py --csv perfumes_list.csv --out dataset_parfums --per 200 --host http://127.0.0.1:7860
import os, csv, argparse, requests, time, random
from urllib.parse import urljoin
from slugify import slugify

# ===== defaults =====
DEFAULT_HOST = "http://127.0.0.1:7860"  # Automatic1111 WebUI default
PROMPTS = [
    # studio clean
    "{brand} {name} perfume bottle, product photo, studio white background, soft shadows, high detail, 35mm, cinematic lighting",
    # luxury dark
    "{brand} {name} perfume bottle, luxury product photo, dark moody background, specular highlights, high detail",
    # close-up
    "{brand} {name} perfume bottle close-up, glass reflection, shallow depth of field, bokeh",
    # lifestyle
    "{brand} {name} perfume bottle on wooden table with spritz mist, warm sunlight, cinematic",
    # flatlay
    "{brand} {name} perfume bottle flatlay, accessories, minimal composition, top-down",
    # spray mist
    "{brand} {name} perfume bottle spraying mist, motion blur, artistic, high detail"
]

def call_txt2img(host, prompt, width=768, height=768, steps=28, cfg=7.5, seed=None, sampler="Euler a"):
    url = urljoin(host, "/sdapi/v1/txt2img")
    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "sampler_name": sampler,
        "steps": steps,
        "cfg_scale": cfg,
        "seed": -1 if seed is None else seed,
        "batch_size": 1
    }
    r = requests.post(url, json=payload, timeout=120)
    r.raise_for_status()
    return r.json()

def save_b64_image(output_json, dest_path):
    import base64
    images = output_json.get("images", [])
    if not images:
        return False
    b64 = images[0]
    data = base64.b64decode(b64.split(",",1)[-1] if "," in b64 else b64)
    with open(dest_path, "wb") as f:
        f.write(data)
    return True

def main(csv_path, out_root="dataset_parfums", per=200, host=DEFAULT_HOST, delay=0.6):
    os.makedirs(out_root, exist_ok=True)
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = [r for r in reader]
    count=0
    for row in rows:
        name = row.get("perfume_name") or row.get("name")
        brand = row.get("brand","")
        if not name: continue
        slug = slugify(name)
        class_dir = os.path.join(out_root, slug)
        os.makedirs(class_dir, exist_ok=True)
        for i in range(per):
            # rotate prompts for diversity
            prompt_template = PROMPTS[i % len(PROMPTS)]
            prompt = prompt_template.format(name=name, brand=brand)
            # random seed for variety
            seed = random.randint(1, 2**31-1)
            try:
                out = call_txt2img(host, prompt, width=768, height=768, steps=28, cfg=7.5, seed=seed)
                fname = f"{slug}_{i:04d}_s{seed}.png"
                dest = os.path.join(class_dir, fname)
                ok = save_b64_image(out, dest)
                if ok:
                    count += 1
                    if count % 50 == 0:
                        print(f"Generated total {count} images so far...")
                time.sleep(delay)
            except Exception as e:
                print("Error generating:", name, e)
                time.sleep(2)
    print("Done. Total generated:", count)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True)
    p.add_argument("--out", default="dataset_parfums")
    p.add_argument("--per", type=int, default=50)
    p.add_argument("--host", default=DEFAULT_HOST)
    p.add_argument("--delay", type=float, default=0.6)
    args = p.parse_args()
    main(args.csv, args.out, per=args.per, host=args.host, delay=args.delay)
