# Novella Foods

A server-rendered confectionery catalogue for trade buyers. Django 5.2 handles account management, forms, SEO pages and the staff dashboard. PostgreSQL holds the products, company information, optimized image uploads and enquiries together. The seven initial products are inserted once by migration. Vanilla JavaScript adds carousel, search panel, navigation, galleries and quick views. Product URLs and form submissions use normal HTTP requests.

See [Deployment guide](DEPLOY.md) and [test report](TESTING.md).

## Local development

Use Python 3.12 in the folder containing manage.py. On Linux or macOS run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Open the address printed by Django in a browser on the same computer. Use /admin/ for management. There is no default account. The local SQLite file is ignored by Git. The default development signing key changes on restart, so sign in again after restarting. Restart after changing templates when template caching is active. Never point development or QA at a live database.

## Editing and maintenance

- Under Products, select a product or Add. Choose an unchanging URL slug such as mini-candy. Enter a category using the same spelling as existing entries. New categories appear automatically. Set Featured and Position then save. Lower numbers appear first. The featured products with images drive the hero. Keep at least one featured photo and product.
- The homepage pairs each product with a visual theme and caption by slug in `catalogue/showcase.py`. The artwork is in `assets/scenes/` and the layouts and motion are in `assets/showcase.css`. New slugs use a default design with the product description. Review the caption if you change a product or its packaging.
- Use Product photos → Add another for wrappers and packaging. Use the Image control on an existing row to replace an example. Supply a descriptive alt text and set position 0 for the cover. Use clear cropped PNG, WebP or JPEG images up to 8 MB and 24 megapixels each. A transparent background works best for the hero. Keep originals separately. Uploads are re-encoded to WebP, up to 1440 pixels on the long side. Product deletion removes associated uploads. Browsers may cache photos for a day.
- Company & contact information contains the company story, manufacturing sections, factory photos, phone, email, social URLs, address and WhatsApp number. Use international digits including country code for WhatsApp. The map link and contact links only appear after values are saved.
- Check Enquiries daily, filter by trade type, reply using the listed business details and mark reviewed. The site stores enquiries without external mail or SMS delivery. Set a retention policy and delete expired records, including appropriate backup expiry. Use individual staff logins with only necessary permissions.
- Run python manage.py clearsessions regularly. Review login logs and hosting alerts. Five unsuccessful logins can trigger a 15-minute lockout. Check reverse proxy client IP handling before launch. An IP shared by a proxy may affect more than one visitor. Use provider-level abuse controls in addition to the in-process email submission limit.
- Back up PostgreSQL daily, before upgrades and before a bulk edit. Protect backups as personal data. Restore to an isolated database periodically, then verify product photos, enquiry count and login. Monitor database usage as photos grow. Update Python, Django, Pillow and other dependencies in a branch, run tests, check migrations and deploy to staging before merging. Roll back only with a compatible schema and a verified backup.

## Project map and design

- catalogue contains data models, forms, admin controls, migrations, views, upload lifecycle and tests. novella contains settings, security headers, URL routes and application entry points.
- templates contains shared layout, cards, page and gallery markup. assets contains local fonts with licenses, the proposed wordmark, sample artwork, CSS and JavaScript.
- Deep plum #351856 for headings, berry #df1358 for actions, yellow #ffdc4a for highlights and cream #fffbf2 for page sections. Fredoka One display type, Nunito body, Lobster-based custom wordmark. Shared rounded buttons, outlined icons, pastel photo panels and responsive grids. Use short transitions and preserve reduced-motion support. The carousel is manually controlled.
- The Albanese HTML reference was inspected for information hierarchy and navigation patterns. Its external assets were unavailable. No reference HTML, logos or scripts are included. The other brand websites could not be reached from the workspace.
- Current artwork is generated concept material informed by the supplied images. Confirm Kesh vs Keshn. Unassigned concepts in reference/ are outside the live static folder. The previous Fruity 99 listing now redirects to Fruitz 9999. Its six wrapper colours are visual labels. Enter verified flavours separately in the product editor. Obtain Aiteen imagery. Replace all generated packaging and the proposed logo with approved versions before marketing.
