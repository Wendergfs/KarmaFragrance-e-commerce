# products/management/commands/fetch_images_ddg.py
from django.core.management.base import BaseCommand
from django.conf import settings
from products.models import Product
import os, time, requests
from slugify import slugify
from urllib.parse import urlparse
import pandas as pd
from pathlib import Path

# import helper functions from script or reimplement basic ddg search here
# For simplicity we'll call the external ddg_download_images script's manifest, assuming you already ran it.
# This command will map files by slug(title) and assign image path to product.image

def safe_filename(name):
    return slugify(name)[:120]

class Command(BaseCommand):
    help = "Attach downloaded images (media/products) to Product.image when filenames match product titles."

    def add_arguments(self, parser):
        parser.add_argument('--manifest', type=str, default=None, help='Path to manifest.csv produced by ddg_download_images.py')
        parser.add_argument('--outdir', type=str, default='media/products', help='Directory where images are stored')
        parser.add_argument('--dry', action='store_true', help='Dry run (show actions only)')

    def handle(self, *args, **options):
        manifest = options['manifest']
        outdir = options['outdir']
        dry = options['dry']

        if manifest:
            df = pd.read_csv(manifest, dtype=str, keep_default_na=False)
        else:
            self.stdout.write(self.style.ERROR("Please provide --manifest path produced by ddg_download_images.py"))
            return

        # Build map: slug -> saved_path
        mapping = {}
        for _, row in df.iterrows():
            title = row.get('title') or ''
            path = row.get('saved_path') or ''
            if title and path and os.path.exists(path):
                mapping[safe_filename(title)] = path

        products = Product.objects.all()
        assigned = 0
        for p in products:
            key = safe_filename(p.name)
            if key in mapping:
                saved_path = mapping[key]
                rel_dest = os.path.join('products', os.path.basename(saved_path))
                # move/copy file into MEDIA_ROOT/products if not already
                media_products = os.path.join(settings.MEDIA_ROOT, 'products')
                os.makedirs(media_products, exist_ok=True)
                dest_full = os.path.join(media_products, os.path.basename(saved_path))
                if os.path.abspath(saved_path) != os.path.abspath(dest_full):
                    try:
                        import shutil
                        shutil.copy2(saved_path, dest_full)
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f"Failed to copy {saved_path} -> {dest_full}: {e}"))
                        continue

                if dry:
                    self.stdout.write(f"[dry] Would set product {p.pk} image -> products/{os.path.basename(saved_path)}")
                else:
                    p.image = os.path.join('products', os.path.basename(saved_path))
                    p.save()
                    assigned += 1
                    self.stdout.write(self.style.SUCCESS(f"Assigned image to {p.pk} ({p.name})"))

        self.stdout.write(self.style.SUCCESS(f"Done. Assigned images to {assigned} products."))
