#!/usr/bin/env python3
"""Da de alta en Polar el catálogo suelto, con su portada y su zip.

Lee las fichas de `zeus-entrega` (catalogo.json, portadas/, zips/). Cada comprador recibe
SOLO el zip de lo que compró (ventaja «downloadables»), no acceso al repositorio entero.

Uso:
    python3 venta/publicar_polar.py ../zeus-entrega                     # simulacro, sin red
    python3 venta/publicar_polar.py ../zeus-entrega --crear             # crea en BORRADOR
    python3 venta/publicar_polar.py ../zeus-entrega --crear --publicar  # públicos y con enlace de pago
    ... --solo cabina-core,demo-a-sello    solo esos slugs
    ... --sandbox                          contra sandbox-api.polar.sh

Se puede repetir: archivos, ventajas, productos y enlaces se buscan antes de crearse (por
nombre de archivo + huella, o por metadata.slug), así que un corte a medias se retoma sin
duplicar. No modifica precio ni texto de un producto que ya exista: si difiere, avisa.

Token: el de la variable POLAR_ACCESS_TOKEN. En una sesión en la nube lo inyecta el proxy y
la variable puede faltar. Permisos del token de organización: organizations:read y lectura y
escritura de products, benefits, files y checkout_links.
"""
import argparse
import base64
import hashlib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

VERSION_API = "2026-10"
# Polar exige precio en la moneda por defecto de la organización (USD). Regla de la casa
# (GUMROAD-ALTA.md, «Moneda»): la cifra no se convierte, el número es el precio.
MONEDAS = ("usd", "eur")

# Precios que el titular fijó aparte y que mandan sobre catalogo.json (DECISIONES.md, punto 14).
PRECIOS_TITULAR = {"cobro-cartera-vencida": 9}


def markdown(h):
    """HTML de catalogo.json (p, ul, li, strong, em, a) a Markdown, que es lo que admite Polar."""
    h = re.sub(r'<a href="([^"]+)"[^>]*>(.*?)</a>', r"[\2](\1)", h)
    h = re.sub(r"</?strong>", "**", h)
    h = re.sub(r"</?em>", "*", h)
    h = re.sub(r"<li>", "- ", h)
    h = re.sub(r"</li>", "\n", h)
    h = re.sub(r"<ul>", "", h)
    h = re.sub(r"</ul>", "\n", h)
    h = re.sub(r"<p>", "", h)
    h = re.sub(r"</p>", "\n\n", h)
    resto = re.findall(r"</?[a-z]+[^>]*>", h)
    if resto:
        sys.exit(f"Etiqueta HTML sin convertir: {resto[:3]}")
    # Los «<» y «>» literales se quedan como entidad: en Markdown se leerían como HTML.
    h = html.unescape(h.replace("&lt;", "&amp;lt;").replace("&gt;", "&amp;gt;"))
    return re.sub(r"\n{3,}", "\n\n", h).strip()


class Polar:
    def __init__(self, base):
        self.base = base
        self.token = os.environ.get("POLAR_ACCESS_TOKEN", "inyectado-por-el-proxy")

    def pide(self, metodo, ruta, cuerpo=None, **params):
        url = self.base + ruta + ("?" + urllib.parse.urlencode(params) if params else "")
        req = urllib.request.Request(
            url, method=metodo, data=None if cuerpo is None else json.dumps(cuerpo).encode(),
            headers={"Authorization": f"Bearer {self.token}", "Polar-Version": VERSION_API,
                     "Content-Type": "application/json", "Accept": "application/json",
                     "User-Agent": "catalogo/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                datos = r.read()
                return json.loads(datos) if datos else None
        except urllib.error.HTTPError as e:
            sys.exit(f"{metodo} {ruta}: HTTP {e.code}\n{e.read().decode(errors='replace')[:1500]}")

    def todos(self, ruta, **params):
        pagina, salida = 1, []
        while True:
            r = self.pide("GET", ruta, page=pagina, limit=100, **params)
            salida += r["items"]
            if pagina >= r["pagination"]["max_page"]:
                return salida
            pagina += 1

    def sube(self, camino, servicio, mime):
        datos = open(camino, "rb").read()
        huella = base64.b64encode(hashlib.sha256(datos).digest()).decode()
        f = self.pide("POST", "/v1/files/", {
            "name": os.path.basename(camino), "mime_type": mime, "size": len(datos),
            "service": servicio, "checksum_sha256_base64": huella,
            "upload": {"parts": [{"number": 1, "chunk_start": 0, "chunk_end": len(datos),
                                  "checksum_sha256_base64": huella}]}})
        parte = f["upload"]["parts"][0]
        req = urllib.request.Request(parte["url"], method="PUT", data=datos, headers=parte.get("headers") or {})
        # urllib añade un Content-Type propio que la firma de S3 no espera.
        if not any(k.lower() == "content-type" for k in (parte.get("headers") or {})):
            req.add_header("Content-Type", "")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                etag = r.headers["ETag"]
        except urllib.error.HTTPError as e:
            sys.exit(f"Subida de {camino}: HTTP {e.code}\n{e.read().decode(errors='replace')[:800]}")
        except urllib.error.URLError as e:
            anfitrion = urllib.parse.urlsplit(parte["url"]).hostname
            sys.exit(f"Subida de {camino}: no se llega a {anfitrion}: {e.reason}")
        self.pide("POST", f"/v1/files/{f['id']}/uploaded", {
            "id": f["upload"]["id"], "path": f["upload"]["path"],
            "parts": [{"number": 1, "checksum_etag": etag, "checksum_sha256_base64": huella}]})
        return f["id"]


def slug_de(objeto):
    return (objeto.get("metadata") or {}).get("slug")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrega")
    ap.add_argument("--crear", action="store_true")
    ap.add_argument("--publicar", action="store_true")
    ap.add_argument("--solo", default="")
    ap.add_argument("--sandbox", action="store_true")
    a = ap.parse_args()

    catalogo = json.load(open(os.path.join(a.entrega, "catalogo.json"), encoding="utf-8"))
    solo = {s for s in a.solo.split(",") if s}
    desconocidos = solo - {p["slug"] for p in catalogo}
    if desconocidos:
        sys.exit(f"No están en el catálogo: {sorted(desconocidos)}")
    for p in catalogo:
        p["precio"] = PRECIOS_TITULAR.get(p["slug"], p["precio"])
    lote = []
    for p in catalogo:
        if solo and p["slug"] not in solo:
            continue
        portada = os.path.join(a.entrega, "portadas", p["slug"] + ".png")
        if not p["zip"] or not os.path.isfile(os.path.join(a.entrega, p["zip"])):
            print(f"FUERA   {p['slug']}: no tiene archivo que entregar")
            continue
        if not os.path.isfile(portada):
            sys.exit(f"{p['slug']}: falta la portada")
        lote.append((p, os.path.join(a.entrega, p["zip"]), portada, markdown(p["descripcion_html"])))

    if not a.crear:
        for p, z, _, d in lote:
            print(f"{p['precio']:>4} €  {p['slug']:<32} {os.path.getsize(z)//1024:>4} KB  {p['tanda']:<10} {p['nombre']}")
        print(f"\nSimulacro: {len(lote)} productos. No se ha tocado Polar.")
        return

    polar = Polar("https://sandbox-api.polar.sh" if a.sandbox else "https://api.polar.sh")
    orgs = polar.todos("/v1/organizations/")
    if len(orgs) != 1:
        sys.exit(f"El token ve {len(orgs)} organizaciones; usa uno de organización.")
    print(f"Organización: {orgs[0]['name']} ({orgs[0]['slug']})")
    archivos = {(f["service"], f["name"], f["checksum_sha256_base64"]): f["id"]
                for f in polar.todos("/v1/files/") if f.get("is_uploaded")}
    ventajas = {slug_de(b): b for b in polar.todos("/v1/benefits/") if slug_de(b)}
    productos = {slug_de(x): x for x in polar.todos("/v1/products/", is_archived="false") if slug_de(x)}
    enlaces = {slug_de(e): e for e in polar.todos("/v1/checkout-links/") if slug_de(e)}

    def archivo(camino, servicio, mime):
        h = base64.b64encode(hashlib.sha256(open(camino, "rb").read()).digest()).decode()
        clave = (servicio, os.path.basename(camino), h)
        if clave not in archivos:
            archivos[clave] = polar.sube(camino, servicio, mime)
        return archivos[clave]

    for p, z, portada, descripcion in lote:
        slug, meta = p["slug"], {"slug": p["slug"]}
        ventaja = ventajas.get(slug)
        if not ventaja:
            ventaja = polar.pide("POST", "/v1/benefits/", {
                "type": "downloadables", "description": "Descarga del archivo .zip", "metadata": meta,
                "properties": {"files": [archivo(z, "downloadable", "application/zip")]}})
        x, estado = productos.get(slug), "ya estaba"
        if not x:
            x = polar.pide("POST", "/v1/products/", {
                "name": p["nombre"], "description": descripcion, "visibility": "draft",
                "recurring_interval": None, "metadata": meta,
                "medias": [archivo(portada, "product_media", "image/png")],
                "prices": [{"amount_type": "fixed", "price_currency": m,
                            "price_amount": p["precio"] * 100, "tax_behavior": "inclusive"} for m in MONEDAS]})
            estado = "creado"
        importes = {(q.get("price_amount"), q.get("price_currency")) for q in x["prices"]}
        if importes != {(p["precio"] * 100, m) for m in MONEDAS}:
            print(f"AVISO   {slug}: en Polar está a {importes}, la ficha dice {p['precio']} €")
        if ventaja["id"] not in [b["id"] for b in x["benefits"]]:
            x = polar.pide("POST", f"/v1/products/{x['id']}/benefits",
                           {"benefits": [b["id"] for b in x["benefits"]] + [ventaja["id"]]})
        enlace = enlaces.get(slug)
        if a.publicar:
            if x["visibility"] != "public":
                x = polar.pide("PATCH", f"/v1/products/{x['id']}", {"visibility": "public"})
            if not enlace:
                enlace = polar.pide("POST", "/v1/checkout-links/", {
                    "payment_processor": "stripe", "products": [x["id"]], "label": slug, "metadata": meta})
        print(f"{estado:<9} {p['precio']:>4} €  {x['visibility']:<7} {slug:<32} {enlace['url'] if enlace else ''}", flush=True)


if __name__ == "__main__":
    main()
