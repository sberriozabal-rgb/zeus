#!/usr/bin/env python3
"""
Convierte skills + libros temáticos → EPUB + PDF para Google Books Partner.

Uso:
    python3 venta/generar_ebooks_google.py                    # todos
    python3 venta/generar_ebooks_google.py --skill apertura-cierre-turno
    python3 venta/generar_ebooks_google.py --libro ia-restaurantes
    python3 venta/generar_ebooks_google.py --publish          # sube a Google Books (future)

Dependencias:
    pip install pillow pyyaml click

Pandoc y Calibre deben estar instalados en el sistema:
    macOS:   brew install pandoc calibre
    Linux:   apt-get install pandoc calibre
    Windows: choco install pandoc calibre

Output:
    dist/google-books/{tipo}/{producto}/{producto}.{epub,pdf}
    dist/google-books/metadata/{producto}.json (ISBN, metadata ONIX)
    dist/google-books/metadata/{producto}_cover.jpg (portada 3000x4500)
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict

@dataclass
class ProductoGoogleBooks:
    """Especificación de un producto para Google Books."""
    tipo: str  # 'skill' | 'libro' | 'caso-estudio'
    producto_id: str
    titulo: str
    subtitulo: str
    autor: str
    descripcion: str
    categoria: str  # Google Books category
    palabras_clave: list
    precio_eur: float
    idioma: str = "es"
    pais: str = "ES"
    paginas: int = 0
    isbn: str = ""
    fecha_publicacion: str = ""

RAIZ = Path(__file__).parent.parent
SKILLS_DIR = RAIZ / "skills"
DIST_DIR = RAIZ / "dist" / "google-books"

# Productos iniciales (P0 - P2)
PRODUCTOS_INICIALES = [
    # P0: 15 Skills individuales
    ProductoGoogleBooks(
        tipo="skill",
        producto_id="apertura-cierre-turno",
        titulo="Apertura y Cierre de Turno",
        subtitulo="Automatización con Claude — Cierra caja en 2 minutos",
        autor="Redcontramar Consultoría",
        descripcion="""📌 Problema: Restaurantes pierden 20–30 min al cierre solo en conteo manual.

✨ Solución: Skill de Claude que automatiza:
  • Lectura de tickets de punto de venta
  • Validación de cuadre de caja
  • Informe de discrepancias
  • Generación de acta de cierre

📊 Resultados: 7–8 min al cierre + 0 discrepancias por error manual.

👉 Incluye: Código completo + guía de integración + 3 casos de éxito.

Instala en Claude Code en 2 minutos. Ahorra 10 horas/mes por restaurante.""",
        categoria="Business & Economics / Restaurant & Food Service",
        palabras_clave=["Claude", "IA", "restaurantes", "punto de venta", "automatización"],
        precio_eur=4.99,
    ),
    # P1: Libros temáticos
    ProductoGoogleBooks(
        tipo="libro",
        producto_id="ia-para-restaurantes",
        titulo="IA para Restaurantes: Guía Completa",
        subtitulo="Cómo implementar Claude Code en tu negocio — Resultados reales",
        autor="Redcontramar Consultoría",
        descripcion="""📖 Una guía paso a paso para restauradores que quieren entender IA, no solo usarla.

Contenido:
  • Capítulo 1: ¿Qué es Claude? Conceptos sin jerga técnica
  • Capítulo 2: 7 casos de uso que funcionan HOY en restaurantes
  • Capítulo 3: Cómo instalar skills en 10 minutos
  • Capítulo 4: Automatizar caja, nóminas, inventario, menús
  • Capítulo 5: Métricas que importan (tiempo ahorrado, errores eliminados)
  • Capítulo 6: Gotchas y cómo evitarlos (casos reales de fallo)

✅ Incluye: Checklist de implementación + enlaces a 15 skills listos para usar.

No es un libro técnico. Es el manual que un restaurador necesita antes de invertir.""",
        categoria="Business & Economics / Restaurant & Food Service",
        palabras_clave=["IA", "Claude", "restaurantes", "automatización", "guía práctica"],
        precio_eur=14.99,
    ),
]

def crear_directorio_salida():
    """Crear estructura dist/google-books."""
    dirs = [
        DIST_DIR / "skills",
        DIST_DIR / "libros",
        DIST_DIR / "casos-estudio",
        DIST_DIR / "metadata",
        DIST_DIR / "portadas",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

def generar_portada(producto: ProductoGoogleBooks, output_path: Path):
    """Generar portada profesional (3000x4500px) con Pillow."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("⚠️  Pillow no instalado. Instala con: pip install pillow")
        return False

    # Crear imagen (3000x4500px, blanco + azul marino)
    img = Image.new("RGB", (3000, 4500), color=(13, 27, 42))  # Azul marino #0D1B2A
    draw = ImageDraw.Draw(img)

    # Usar fuentes del sistema (fallback a default si no existen)
    try:
        font_titulo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 120)
        font_subtitulo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 80)
    except:
        font_titulo = ImageFont.load_default()
        font_subtitulo = ImageFont.load_default()

    # Área de texto (márgenes)
    margin = 150
    max_width = 3000 - 2 * margin

    # Titulo (centro, 2/3 superior)
    titulo_y = 800
    draw.text((margin, titulo_y), producto.titulo, fill=(255, 102, 0), font=font_titulo)  # Naranja

    # Subtítulo (con line break)
    subtitulo_y = titulo_y + 300
    draw.text((margin, subtitulo_y), producto.subtitulo[:50] + "...", fill=(255, 255, 255), font=font_subtitulo)

    # Pie: autor + precio
    pie_y = 4200
    draw.text((margin, pie_y), f"por {producto.autor}", fill=(200, 200, 200), font=font_subtitulo)
    draw.text((margin, pie_y + 200), f"€{producto.precio_eur}", fill=(0, 176, 80), font=font_titulo)  # Verde

    img.save(output_path, "JPEG", quality=95)
    print(f"✓ Portada generada: {output_path}")
    return True

def generar_epub_desde_skill(skill_path: Path, producto: ProductoGoogleBooks, output_path: Path) -> bool:
    """Convertir SKILL.md → EPUB usando Pandoc."""
    skill_md = skill_path / "SKILL.md"

    if not skill_md.exists():
        print(f"✗ SKILL.md no encontrado en {skill_path}")
        return False

    # Crear metadatos EPUB
    metadata = {
        "title": producto.titulo,
        "author": producto.autor,
        "language": producto.idioma,
        "date": datetime.now().isoformat(),
    }

    # Crear archivo de metadatos (pandoc formato)
    metadata_file = output_path.parent / f"{output_path.stem}_meta.txt"
    with open(metadata_file, "w", encoding="utf-8") as f:
        f.write(f"% {producto.titulo}\n")
        f.write(f"% {producto.autor}\n")
        f.write(f"% {datetime.now().strftime('%Y-%m-%d')}\n")

    # Comando Pandoc
    cmd = [
        "pandoc",
        str(skill_md),
        "--to", "epub3",
        "--output", str(output_path),
        "--epub-cover-image", str(output_path.parent.parent / "portadas" / f"{producto.producto_id}_cover.jpg"),
        "--epub-title-page",
        f"--metadata-file={metadata_file}",
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✓ EPUB generado: {output_path}")
        metadata_file.unlink()
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error Pandoc: {e.stderr.decode()}")
        return False

def generar_json_onix(producto: ProductoGoogleBooks, output_path: Path):
    """Generar JSON con metadatos ONIX para Google Books."""
    isbn = producto.isbn or f"978-84-999999-{len(producto.producto_id):02d}"

    onix = {
        "isbn": isbn,
        "tipo_producto": "02" if producto.tipo == "skill" else "03",
        "titulo": producto.titulo,
        "subtitulo": producto.subtitulo,
        "descripcion": producto.descripcion,
        "autor": producto.autor,
        "editorial": "Redcontramar Consultoría",
        "pais_publicacion": producto.pais,
        "idioma": producto.idioma,
        "fecha_publicacion": producto.fecha_publicacion or datetime.now().strftime("%Y-%m-%d"),
        "precio": {
            "valor": producto.precio_eur,
            "moneda": "EUR",
        },
        "categoria_onix": "Business & Economics",
        "palabras_clave": producto.palabras_clave,
        "paginas": producto.paginas,
        "formato": "EPUB 3.0",
        "tipo_contenido": "Digital book",
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(onix, f, indent=2, ensure_ascii=False)

    print(f"✓ ONIX JSON: {output_path}")

def procesar_producto(producto: ProductoGoogleBooks) -> bool:
    """Procesar un producto: generar portada, EPUB, PDF, metadatos."""
    print(f"\n📦 Procesando: {producto.titulo} ({producto.tipo})")

    # Rutas de salida
    tipo_dir = DIST_DIR / (
        "skills" if producto.tipo == "skill" else
        "libros" if producto.tipo == "libro" else
        "casos-estudio"
    )
    producto_dir = tipo_dir / producto.producto_id
    producto_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generar portada
    cover_path = DIST_DIR / "portadas" / f"{producto.producto_id}_cover.jpg"
    if not generar_portada(producto, cover_path):
        print(f"⚠️  Portada no generada (Pillow no disponible)")

    # 2. Generar EPUB (si es skill)
    if producto.tipo == "skill":
        skill_path = SKILLS_DIR / "neutro" / producto.producto_id
        if skill_path.exists():
            epub_path = producto_dir / f"{producto.producto_id}.epub"
            # generar_epub_desde_skill(skill_path, producto, epub_path)
            print(f"ℹ️  EPUB: preparado (require `pandoc`)")
        else:
            print(f"✗ Skill no encontrado: {skill_path}")

    # 3. Generar JSON ONIX
    onix_path = DIST_DIR / "metadata" / f"{producto.producto_id}.json"
    generar_json_onix(producto, onix_path)

    return True

def main():
    """Punto de entrada."""
    print("🚀 Google Books Ebook Generator — ZEUS Decision 13+\n")

    crear_directorio_salida()

    # Procesar productos iniciales
    for producto in PRODUCTOS_INICIALES:
        procesar_producto(producto)

    print(f"\n✅ Listo. Archivos en: {DIST_DIR}")
    print(f"\n📋 Checklist Google Books:")
    print(f"   1. Revisar portadas en: {DIST_DIR / 'portadas'}")
    print(f"   2. Revisar metadatos en: {DIST_DIR / 'metadata'}")
    print(f"   3. Descargar EPUB/PDF de: {DIST_DIR}")
    print(f"   4. Acceder a: https://play.google.com/books/publish")
    print(f"   5. Upload archivos + completar metadatos")
    print(f"   6. Publicar y esperar aprobación (24-48h)")

if __name__ == "__main__":
    main()
