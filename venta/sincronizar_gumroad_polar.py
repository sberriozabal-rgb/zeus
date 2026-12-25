#!/usr/bin/env python3
"""Deja en Polar lo mismo que hay publicado en Gumroad. Gumroad manda.

Copia nombre, descripción, precio, portadas y archivos de cada producto publicado en Gumroad.
Lo que no existe en Polar se crea, público y con enlace de pago; lo que existe se iguala.
Con --catalogo añade las skills de `zeus-entrega` que aún no estén en Gumroad (hay un límite de altas
al día): ficha, precio, portada y zip de catalogo.json. En cuanto se publican allí, manda Gumroad.
No toca los demás productos de Polar: solo los lista.

Uso:
    python3 venta/sincronizar_gumroad_polar.py            # simulacro: lee, no escribe
    python3 venta/sincronizar_gumroad_polar.py --catalogo ../zeus-entrega --aplicar

Credenciales: GUMROAD_ACCESS_TOKEN y POLAR_ACCESS_TOKEN, o el proxy de la sesión, que las inyecta.
Moneda: Polar exige USD. Un precio en otra moneda se pone con la misma cifra en ambas; los del
catálogo, que están en euros, también.
"""
import base64
import hashlib
import html
import json
import os
import re
import sys
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from polar_api import Polar, slug_de  # noqa: E402

# Archivos que Gumroad aún lista pero que otra versión del mismo producto sustituye.
ARCHIVOS_SUSTITUIDOS = {"RohXJV8orv9e1fk40yRsVw=="}  # Plan de cobro, zip anterior a la 1.3.0
MIME = {"pdf": "application/pdf", "epub": "application/epub+zip", "zip": "application/zip"}


def gumroad(ruta):
    req = urllib.request.Request("https://api.gumroad.com/v2" + ruta, headers={
        "Authorization": "Bearer " + os.environ.get("GUMROAD_ACCESS_TOKEN", "inyectado-por-el-proxy")})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def baja(url):
    with urllib.request.urlopen(url, timeout=90) as r:
        return r.read()


def markdown(h):
    h = h.replace("\n", " ")
    h = re.sub(r"<li>(.*?)</li>", lambda m: "<li>" + re.sub(r"</?p>", "", m[1]).strip() + "</li>", h)

    def numera(m):
        n = iter(range(1, 100))
        return "\n" + re.sub(r"\s*<li>(.*?)</li>\s*", lambda x: f"{next(n)}. {x[1].strip()}\n", m[1]) + "\n"
    h = re.sub(r"<ol>(.*?)</ol>", numera, h)
    h = re.sub(r"<ul>(.*?)</ul>", lambda m: "\n" + re.sub(r"\s*<li>(.*?)</li>\s*", lambda x: f"- {x[1].strip()}\n", m[1]) + "\n", h)
    h = re.sub(r"<h3>(.*?)</h3>", r"\n\n### \1\n\n", h)
    h = re.sub(r"<p>(.*?)</p>", lambda m: "\n\n" + m[1].strip() + "\n\n", h)
    h = re.sub(r"</?strong>", "**", h)
    h = re.sub(r"</?em>", "*", h)
    h = re.sub(r"<br\s*/?>", "\n", h)
    if re.search(r"</?[a-z]", h):
        sys.exit(f"HTML sin convertir: {re.findall(r'<[^>]+>', h)[:3]}")
    h = "\n".join(l.strip() for l in html.unescape(h).split("\n"))
    return re.sub(r"\n{3,}", "\n\n", h).strip()


# Polar admite 64 caracteres de nombre. Los que no caben, abreviados a mano.
NOMBRES_CORTOS = {
    "el-repertorio-recetas": "El Repertorio. 92 platos y 16 bases de cocina española",
    "pack-contexto": "Pack Contexto · ordena y respalda tus proyectos (2 skills)",
    "fabrica-de-skills": "Fábrica de skills · 8 skills para crear skills de Claude",
    "prompt-creator": "Prompt Creator · crea y puntúa tus prompts (2 skills)",
    "pack-control-local": "Control del local · 4 skills de Claude para restaurantes",
    "project-maker-magic": "Project Maker Magic · plugin para montar un proyecto de cero",
    "escritura-verificada": "Escritura verificada · skill para artículos y discursos",
    "universal-compilador-contexto": "Compilador de contexto · ordena la carpeta de tu proyecto",
    "cabina-core": "Cabina Core · 3 skills para DJ: biblioteca, set y parte",
    "cabina-eventos": "Cabina Eventos · 2 skills para DJ: peticiones y contrato",
}


def nombre_polar(slug, nombre):
    if len(nombre) > 64:
        nombre = NOMBRES_CORTOS.get(slug) or sys.exit(f"{slug}: falta un nombre de 64 caracteres o menos")
    return nombre


def extension(datos):
    if datos[:4] == b"%PDF":
        return "pdf"
    if datos[:2] == b"PK":
        return "epub" if b"application/epub+zip" in datos[:100] else "zip"
    if datos[:3] == b"\xff\xd8\xff":
        return "jpg"
    if datos[:4] == b"\x89PNG":
        return "png"
    sys.exit("Archivo de tipo desconocido")


def prepara(resumen):
    p = gumroad("/products/" + urllib.parse.quote(resumen["id"], safe=""))["product"]
    slug = p["custom_permalink"] or p["short_url"].rstrip("/").split("/")[-1]
    archivos = []
    for f in p["files"]:
        if f["id"] in ARCHIVOS_SUSTITUIDOS:
            continue
        datos = baja(f["url"])
        if len(datos) != int(f["size"]):
            sys.exit(f"{slug}: descarga incompleta")
        nombre = f["name"] or urllib.parse.unquote(urllib.parse.urlsplit(f["url"]).path.split("/")[-1])
        nombre = re.sub(r"\.(pdf|epub|zip)$", "", nombre)
        if extension(datos) == "zip":
            nombre = slug
        archivos.append((f"{nombre}.{extension(datos)}", datos))
    if not archivos:
        sys.exit(f"{slug}: sin archivos que entregar")
    orden = sorted(p["covers"], key=lambda c: c["id"] != p["main_cover_id"])
    portadas = [baja(c["original_url"]) for c in orden]
    monedas = ["usd"] + ([p["currency"]] if p["currency"] != "usd" else [])
    return {"slug": slug, "nombre": nombre_polar(slug, p["name"]), "descripcion": markdown(p["description"]),
            "precios": {m: p["price"] for m in monedas}, "archivos": archivos,
            "portadas": [(f"{slug}-{i + 1}.{extension(d)}", d) for i, d in enumerate(portadas)]}


def del_catalogo(carpeta, ya_estan):
    def lee(ruta):
        with open(os.path.join(carpeta, ruta), "rb") as f:
            return f.read()
    salida = []
    for p in json.loads(lee("catalogo.json")):
        slug = p["slug"]
        if slug in ya_estan:
            continue
        if not p["zip"]:
            print(f"fuera    {slug}: no tiene archivo que entregar")
            continue
        salida.append({"slug": slug, "nombre": nombre_polar(slug, p["nombre"]),
                       "descripcion": markdown(p["descripcion_html"]),
                       "precios": {"usd": p["precio"] * 100, "eur": p["precio"] * 100},
                       "archivos": [(f"{slug}.zip", lee(p["zip"]))],
                       "portadas": [(f"{slug}-1.png", lee(p["portada"]))]})
    return salida


def main():
    aplicar = "--aplicar" in sys.argv[1:]
    publicados = [p for p in gumroad("/products")["products"] if p["published"]]
    with ThreadPoolExecutor(4) as ex:
        origen = list(ex.map(prepara, publicados))
    if "--catalogo" in sys.argv:
        origen += del_catalogo(sys.argv[sys.argv.index("--catalogo") + 1], {o["slug"] for o in origen})
    polar = Polar("https://api.polar.sh")
    subidos = {(f["service"], f["name"], f["checksum_sha256_base64"]): f["id"]
               for f in polar.todos("/v1/files/") if f.get("is_uploaded")}
    productos = {slug_de(x): x for x in polar.todos("/v1/products/", is_archived="false") if slug_de(x)}
    ventajas = {slug_de(b): b for b in polar.todos("/v1/benefits/") if slug_de(b)}
    enlaces = {slug_de(e): e for e in polar.todos("/v1/checkout-links/") if slug_de(e)}

    def ids(lista, servicio):
        salida = []
        for nombre, datos in lista:
            clave = (servicio, nombre, base64.b64encode(hashlib.sha256(datos).digest()).decode())
            if clave not in subidos:
                with tempfile.TemporaryDirectory() as d:
                    camino = os.path.join(d, nombre)
                    with open(camino, "wb") as f:
                        f.write(datos)
                    ext = nombre.rsplit(".", 1)[1]
                    subidos[clave] = polar.sube(camino, servicio, MIME.get(ext) or {"jpg": "image/jpeg", "png": "image/png"}[ext])
            salida.append(subidos[clave])
        return salida

    for o in origen:
        slug, meta = o["slug"], {"slug": o["slug"]}
        x = productos.get(slug)
        precio = " / ".join(f"{v / 100:.2f} {m.upper()}" for m, v in o["precios"].items())
        if not aplicar:
            print(f"{'igualar' if x else 'crear':<8} {precio:<22} {slug:<30} {len(o['portadas'])} portadas, " + ", ".join(n for n, _ in o["archivos"]))
            continue
        archivos = ids(o["archivos"], "downloadable")
        b = ventajas.get(slug)
        if not b:
            b = polar.pide("POST", "/v1/benefits/", {"type": "downloadables", "description": "Descarga del producto",
                                                     "metadata": meta, "properties": {"files": archivos}})
        elif b["properties"]["files"] != archivos:
            b = polar.pide("PATCH", f"/v1/benefits/{b['id']}", {"type": "downloadables",
                                                                "properties": {"files": archivos, "archived": {}}})
        campos = {"name": o["nombre"], "description": o["descripcion"], "visibility": "public",
                  "medias": ids(o["portadas"], "product_media")}
        precios = [{"amount_type": "fixed", "price_currency": m, "price_amount": v, "tax_behavior": "inclusive"}
                   for m, v in o["precios"].items()]
        if x:
            if {(q["price_currency"], q["price_amount"]) for q in x["prices"]} != set(o["precios"].items()):
                campos["prices"] = precios
            x = polar.pide("PATCH", f"/v1/products/{x['id']}", campos)
        else:
            x = polar.pide("POST", "/v1/products/", {**campos, "prices": precios, "recurring_interval": None, "metadata": meta})
        if b["id"] not in [q["id"] for q in x["benefits"]]:
            polar.pide("POST", f"/v1/products/{x['id']}/benefits", {"benefits": [b["id"]]})
        e = enlaces.get(slug) or polar.pide("POST", "/v1/checkout-links/", {
            "payment_processor": "stripe", "products": [x["id"]], "label": slug, "metadata": meta})
        print(f"{'igualado' if slug in productos else 'creado':<8} {precio:<22} {slug:<30} {e['url']}", flush=True)
    sobran = sorted(set(productos) - {o["slug"] for o in origen})
    print(f"\nEn Polar y fuera de esta sincronización ({len(sobran)}): {', '.join(sobran)}")


if __name__ == "__main__":
    main()
