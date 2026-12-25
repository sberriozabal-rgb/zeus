#!/usr/bin/env python3
"""Cliente mínimo de la API de Polar. Lo usa sincronizar_gumroad_polar.py.

Token: POLAR_ACCESS_TOKEN. En una sesión en la nube lo inyecta el proxy y la variable puede faltar.
Permisos del token de organización: organizations:read y lectura y escritura de products, benefits,
files y checkout_links.
"""
import base64
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

VERSION_API = "2026-10"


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
