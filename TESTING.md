# Verification report

Run from the project root with the virtual environment activated.

| Check | Result in this workspace |
| --- | --- |
| python manage.py makemigrations --check | No pending model changes |
| python manage.py test | 5 integration tests passed on SQLite. The earlier 4-test suite also passed on a temporary PostgreSQL server |
| python qa/browser.py | Passed in headless Chromium using an isolated database and temporary admin |
| Production settings with Gunicorn, two workers and PostgreSQL | HTTP redirect 301, simulated HTTPS via local proxy header returned 200 for home, catalogue, contact, wholesale, admin login, CSS and sitemap. Canonical URL used the configured test origin. |
| python manage.py check --deploy | Two warnings for HSTS subdomains and preload. Both deliberately disabled pending control and HTTPS verification of all subdomains. |
| Local performance sample | About 0.81 seconds to the load event and 2.81 MB of transferred resources before final wrapper compression on one Chromium run. Loopback timing is not a public site benchmark. |

The Django tests visit sitemap routes and public internal links, parse structured data, check missing pages, search and filters, validate forms, check CSRF enforcement, save and read enquiries, exercise rejected and successful login, and test admin product creation, upload and retrieval, edits, deletion, company settings, WhatsApp and Maps link generation.

The browser test checks header geometry at ten widths, all 14 public pages and image decoding at 320, 390, 768, 1024 and 1440 pixels. It opens all seven quick views and product cards, checks all six homepage themes and their links, drags both ways across product images, checks arrow key focus, uses search and mobile navigation, switches gallery photos, checks preselection, submits both forms and signs into the dashboard to verify two records. To repeat, install Playwright separately with `python -m pip install playwright` and provide Chromium on PATH or use `python -m playwright install chromium`. Keep port 8173 free. Use a disposable development environment.

A separate Chromium mobile emulation check at 390 × 844 swiped through six products in each direction, verified the animated pack on each change, tapped through to Fruitz 9999 and cycled through the six wrappers and pouch. Visual checks included all six banners at 320, 390, 768 and 1366 pixels with reduced motion enabled.

Outstanding checks include real iOS Safari and Android devices, hosted deployment, domain and DNS, certificate issuance, real business contact destinations, backup restoration, traffic load, accessibility audit, legal review and independent security review. No live enquiries were submitted to a business. This project has no card payments or checkout.
