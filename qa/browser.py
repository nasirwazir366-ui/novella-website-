"""Run with Python and Playwright from the repository root. Uses an isolated database."""

from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory
from subprocess import Popen, check_call, DEVNULL
import os, sys, time, shutil, secrets
from urllib.request import urlopen

base = "http://127.0.0.1:8173"


def check(browser):
    errors = []
    p = browser.new_page(reduced_motion="reduce")
    p.set_default_timeout(4000)
    p.on("pageerror", lambda error: errors.append(str(error)))
    p.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)

    def go(path):
        assert p.goto(base + path).status == 200

    go("/")
    p.evaluate("document.fonts.ready")
    print(
        "Home load ms",
        p.evaluate("performance.getEntriesByType('navigation')[0].loadEventEnd"),
    )
    print(
        "Resource bytes",
        p.evaluate(
            "performance.getEntriesByType('resource').reduce((s,r)=>s+r.transferSize,0)"
        ),
    )
    for w in [320, 390, 720, 768, 980, 981, 1121, 1251, 1366, 1440]:
        p.set_viewport_size({"width": w, "height": 900})
        assert p.evaluate("""() => {
        const box=document.querySelector('.brand').getBoundingClientRect();
        return [...document.querySelectorAll('nav a:not(.brand), nav button, nav summary')].every(el=>{
         const r=el.getBoundingClientRect();return !r.width||r.left>=box.right||r.right<=box.left
        })}"""), w
    for theme, slug in [
        ("mini", "mini-candy"),
        ("delvor", "eclair-delvor"),
        ("love", "love-candy"),
        ("kesh", "kesh-candy"),
        ("monstix", "monstix"),
        ("fruitz", "fruitz-9999"),
    ]:
        assert p.get_attribute(".hero", "data-theme") == theme
        scene = p.locator(".scene:visible")
        assert scene.get_attribute("data-theme") == theme
        for link in (".discover", ".slide"):
            assert scene.locator(link).get_attribute("href") == f"/products/{slug}/"
        assert scene.locator(".large").get_attribute("href") == "/products/"
        assert scene.locator(".show-pack").evaluate("img => img.naturalWidth > 0")
        p.click(".forward")

    p.locator(".hero").scroll_into_view_if_needed()
    for delta, target in [(150, "delvor"), (-150, "mini")]:
        box = p.locator(".slide:visible").bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        p.mouse.move(x, y)
        p.mouse.down()
        p.mouse.move(x + delta, y, steps=5)
        p.mouse.up()
        assert p.url == base + "/"
        assert p.get_attribute(".hero", "data-theme") == target

    p.locator(".discover:visible").press("ArrowRight")
    assert p.locator(".scene:visible .discover").evaluate(
        "a=>a===document.activeElement"
    )
    p.locator(".discover:visible").press("ArrowLeft")
    p.click(".forward")
    assert "delvor" in p.locator(".slide:visible").get_attribute("href")
    p.click(".prev")
    p.locator(".dots button").nth(2).click()
    p.click(".slide:visible")
    assert p.url.endswith("/products/love-candy/")
    p.click("#find")
    p.fill("#quick input", "mini")
    p.click("#quick button")
    assert p.locator(".card").count() == 1
    go("/products/")
    cards = p.locator(".card > a").evaluate_all("els=>els.map(e=>e.pathname)")
    assert len(set(cards)) == 7
    for i, path in enumerate(cards):
        go("/products/")
        p.locator(".peek").nth(i).click()
        p.click("dialog[open] .close")
        p.locator(".card > a").nth(i).click()
        assert p.url == base + path
        assert p.inner_text("h1").lower().replace(" ", "-") == path.split("/")[2]
    for w in [320, 390, 768, 1024, 1440]:
        p.set_viewport_size({"width": w, "height": 900})
        for path in [
            "/",
            "/contact/",
            "/wholesale/",
            "/about/",
            "/manufacturing/",
            "/privacy/",
            "/products/",
        ] + cards:
            go(path)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                path,
                w,
            )
            assert p.evaluate(
                """async()=>{const imgs=[...document.images];imgs.forEach(i=>i.loading='eager');await Promise.all(imgs.map(i=>i.decode()));return imgs.every(i=>i.naturalWidth)}"""
            )
        print("All routes and images", w)
    p.set_viewport_size({"width": 390, "height": 850})
    p.click("#menu")
    p.click("summary")
    p.get_by_text("Toffees", exact=True).first.click()
    assert p.locator(".card").count() == 2
    p.locator('.card > a[href="/products/fruitz-9999/"]').click()
    assert p.locator(".fruitz-stage .toffee-ring img").count() == 6
    assert p.locator(".thumbs button").count() == 7
    for colour in ["lavender", "copper", "green", "blue", "pink", "orange"]:
        p.locator(".wrapper-list button", has_text=colour).click()
        assert f"fruitz-{colour}.webp" in p.get_attribute(".toffee-main", "src")
    p.click(".gallery-next")
    assert p.get_attribute(".toffee-main", "src").endswith("/fruitz.webp")
    p.click(".detail .btn")
    assert "Fruitz 9999" in p.locator("label:has(input:checked)").inner_text()
    go("/products/eclair-delvor/")
    stage = p.locator(".delvor-stage")
    assert stage.locator(".toffee-ring img").count() == 6

    def selected():
        assert p.locator(".thumbs [aria-pressed=true]").count() == 1
        thumb = p.locator(".thumbs [aria-pressed=true] img")
        src = stage.locator(".toffee-main").evaluate("el=>el.src")
        assert src == thumb.evaluate("el=>el.src")
        return src

    pouch = selected()
    p.click(".gallery-back")
    assert "emerald" in selected()
    p.click(".gallery-next")
    assert selected() == pouch
    p.locator(".wrapper-list button").nth(1).click()
    assert "plum" in selected()
    p.locator(".thumbs button").nth(2).press("ArrowRight")
    assert "turquoise" in selected()
    assert not stage.evaluate("el=>el.getAnimations({subtree:true}).length")
    box = stage.bounding_box()
    assert box["y"] >= -1
    x = box["x"] + box["width"] / 2
    y = box["y"] + box["height"] / 2
    for dx, expected in [(-90, "red"), (90, "turquoise")]:
        p.mouse.move(x, y)
        p.mouse.down()
        p.mouse.move(x + dx, y, steps=4)
        p.mouse.up()
        assert expected in selected()

    go("/products/kesh-candy/")
    p.locator(".thumbs button").last.click()
    assert "peach" in p.get_attribute(".detail .pack img", "src")
    p.click(".detail .btn")
    assert p.locator("input:checked").count() == 1
    for trade in [True, False]:
        if not trade:
            go("/contact/")
        for name, value in dict(
            full_name="Browser Test",
            email="browser@example.org",
            phone="+923001234567",
            message="Website test",
        ).items():
            p.fill("#id_" + name, value)
        if trade:
            p.fill("#id_business_name", "Test shop")
            p.fill("#id_city", "Test City")
            p.select_option("#id_business_type", "Wholesaler")
            p.fill("#id_estimated_order_quantity", "10 cases")
        p.click(".enquiry button")
        p.wait_for_selector("[role=status]")
    go("/admin/")
    p.fill("#id_username", "tester")
    p.fill("#id_password", password)
    p.click("input[type=submit]")
    go("/admin/catalogue/enquiry/")
    assert p.locator("#result_list tbody tr").count() == 2
    assert not errors, errors
    print("Browser checks passed")


with TemporaryDirectory() as tmp:
    password = secrets.token_urlsafe(36)
    env = dict(
        os.environ,
        DATABASE_URL="sqlite:///" + tmp + "/test.sqlite3",
        PRODUCTION="0",
        SITE_URL=base,
        DJANGO_SUPERUSER_PASSWORD=password,
    )
    cmd = [sys.executable, "manage.py"]
    check_call(cmd + ["migrate"], env=env, stdout=DEVNULL)
    check_call(
        cmd
        + [
            "createsuperuser",
            "--username=tester",
            "--email=tester@example.org",
            "--noinput",
        ],
        env=env,
        stdout=DEVNULL,
    )
    env.pop("DJANGO_SUPERUSER_PASSWORD")
    server = Popen(
        cmd + ["runserver", "127.0.0.1:8173", "--noreload"],
        env=env,
        stdout=DEVNULL,
        stderr=DEVNULL,
    )
    try:
        for _ in range(60):
            if server.poll() is not None:
                raise RuntimeError("Test server failed")
            try:
                urlopen(base).close()
                break
            except OSError:
                time.sleep(0.15)
        else:
            raise RuntimeError("Server unavailable")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            check(browser)
            browser.close()
    finally:
        server.terminate()
        server.wait()
