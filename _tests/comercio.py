"""Pruebas aisladas de las plantillas Jekyll y la navegación. Sin pagos ni red externa."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://nanitre.test"
LINK = "https://mpago.la/prueba"


def build(workspace):
    src, site = workspace / "src", workspace / "site"
    shutil.copytree(ROOT, src, ignore=shutil.ignore_patterns(
        ".git", "_site", "_tests", ".jekyll-cache", "vendor", "node_modules"))
    for image in ("principal", "detalle"):
        (src / f"assets/img/{image}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400"></svg>')
    with (src / "_data/certificados.yml").open("a") as records:
        records.write("""
- id: ENSAYO
  titulo: vendida
  estado: Original
  imagen: /assets/img/principal.svg
""")
    cases = {
        "correcta": {},
        "alias": {"precio": 2000, "url_pago": "https://link.mercadopago.com.mx/estudio"},
        "reservada": {"estado_comercial": "reservada"},
        "vendida": {"estado_comercial": "vendida", "certificado_id": "ENSAYO"},
        "archivo": {"estado_comercial": "no_en_venta"},
        "desconocida": {"estado_comercial": "otro"},
        "incompleta": {"url_pago": None},
        "sinprecio": {"precio": None, "title": "Óleo & luz"},
        "consulta": {"precio": None, "url_pago": None},
        "cero": {"precio": 0},
        "decimales": {"precio": 1.234},
        "texto": {"precio": "sin precio"},
    }
    for i, invalid in enumerate([
        "http://mpago.la/x", "https://mpago.la.ejemplo.test/x", "https://mpago.la@ejemplo.test/x",
        "https://mpago.la:4000/x", "https://mpago.la/", "https://mpago.la/..",
        "javascript:alert(1)", "https://mpago.la/x y", "https://mpago.la/%2f",
        "https://link.mercadopago.com.mx.ejemplo.test/x",
    ]):
        cases[f"invalida{i}"] = {"url_pago": invalid}
    for name, changes in cases.items():
        data = dict(layout="obra", title=name, imagen_principal="principal.svg",
                    fotos_adicionales=[dict(imagen="detalle.svg", alt="Detalle")],
                    estado_comercial="disponible", precio=12450.5, url_pago=LINK,
                    entrega="Entrega de prueba")
        data.update(changes)
        front = "\n".join(f"{k}: {json.dumps(v)}" for k, v in data.items() if v is not None)
        (src / f"_portfolio/{name}.md").write_text(f"---\n{front}\n---\nTexto de prueba.")
    subprocess.run(["jekyll", "build", "--source", src, "--destination", site,
                    "--disable-disk-cache"], check=True, cwd=ROOT)
    portfolio = (site / "portfolio/index.html").read_text()
    assert "Comprar esta obra" not in portfolio and LINK not in portfolio
    for name in cases:
        assert f'href="/obra/{name}/"' in portfolio
        html = (site / f"obra/{name}/index.html").read_text()
        assert ('class="cert-panel"' in html) == (name == "vendida")
        if name in ("correcta", "alias"):
            assert f'href="{cases[name].get("url_pago", LINK)}"' in html
            assert html.count("Comprar esta obra") == 1 and "Entrega de prueba" in html
        else:
            assert "Comprar esta obra" not in html and "mpago.la" not in html, name
        if name in ("correcta", "alias", "reservada", "vendida", "archivo", "desconocida"):
            assert "obra-inquiry" not in html
        elif name in ("sinprecio", "consulta", "cero", "decimales", "texto"):
            assert "Precio por confirmar" in html and "Consultar precio" in html
        else:
            assert "Consultar compra" in html
        if name in ("reservada", "vendida"):
            assert name.capitalize() in html and "data-precio" not in html
        if name in ("archivo", "desconocida"):
            assert "obra-sale" not in html and "Entrega de prueba" not in html
    print(f"{len(cases)} casos de generación verificados")
    return site


def browser_checks(site):
    errors, clicks = [], []

    def local(route):
        url = route.request.url
        if url == LINK:
            clicks.append(url)
            return route.fulfill(status=204)
        if not url.startswith(ORIGIN + "/"):
            errors.append(url)
            return route.abort()
        path = site / unquote(urlsplit(url).path.lstrip("/"))
        if path.is_dir():
            path = path / "index.html"
        return route.fulfill(path=path)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page(reduced_motion="reduce")
        page.set_default_timeout(6000)
        page.route("**/*", local)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.add_init_script("""
            window.events = [];
            for (const name of ["ViewContent", "InitiateCheckout", "Purchase"]) {
                document.addEventListener(name, e => events.push([name, e.detail]));
            }
        """)
        page.goto(ORIGIN + "/obra/correcta/?utm_source=instagram&utm_campaign=arte&status=approved")
        for width in (320, 390, 760, 768, 1440):
            page.set_viewport_size({"width": width, "height": 800})
            page.evaluate("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
            page.wait_for_function("""() => {
                const bar = document.querySelector('.obra-purchase');
                const height = innerWidth <= 760 ? bar.offsetHeight : 0;
                return parseFloat(getComputedStyle(document.body).paddingBottom) === height;
            }""")
            page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
            page.wait_for_function("document.documentElement.scrollWidth <= innerWidth")
            if width <= 760:
                page.wait_for_function("""() => {
                  const bar = document.querySelector('.obra-purchase').getBoundingClientRect();
                  return bar.bottom === innerHeight &&
                    document.querySelector('footer').getBoundingClientRect().bottom <= bar.top + 1;
                }""")
            else:
                assert page.locator(".obra-purchase").evaluate("el=>getComputedStyle(el).position") == "static"
        page.locator(".obra-thumbs a").last.click()
        assert page.locator(".obra-image").get_attribute("alt") == "Detalle"
        page.locator(".obra-purchase a").click()
        assert clicks == [LINK]
        view, checkout = page.evaluate("events")
        assert view[0] == "ViewContent" and checkout[0] == "InitiateCheckout"
        assert view[1] == checkout[1] == dict(content_ids=["/obra/correcta/"], content_name="correcta",
            content_type="product", currency="MXN", value=12450.5, utm_source="instagram", utm_campaign="arte")
        page.set_viewport_size({"width": 320, "height": 650})
        page.goto(ORIGIN + "/obra/sinprecio/")
        inquiry = page.locator(".obra-inquiry")
        link = urlsplit(inquiry.get_attribute("href"))
        assert link.scheme == "mailto" and link.path == "edtm1990@gmail.com"
        assert "Óleo & luz" in parse_qs(link.query)["subject"][0]
        assert "Óleo & luz" in parse_qs(link.query)["body"][0]
        assert inquiry.bounding_box()["height"] >= 44
        inquiry.evaluate("el => el.addEventListener('click', e => e.preventDefault())")
        inquiry.click()
        assert page.evaluate("events.map(e => e[0])") == ["ViewContent"]
        page.goto(ORIGIN + "/obra/vendida/?status=approved")
        assert page.evaluate("events.map(e => e[0])") == ["ViewContent"]
        assert not page.locator(".obra-purchase").count()
        page.locator(".cert-panel").click()
        assert page.locator("#resultTitle").text_content() == "vendida"
        assert page.locator(".result-row strong").last.text_content() == "Vendida"
        page.keyboard.press("Escape")
        page.locator("#certId").fill("desconocido")
        page.locator(".verify-form button").click()
        assert page.locator(".result-invalid").is_visible()
        browser.close()
    assert not errors, errors
    print("Barra móvil, galería, enlace, certificados y eventos verificados sin solicitudes externas")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        browser_checks(build(Path(directory)))
