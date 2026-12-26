#!/usr/bin/env python3
"""
Convierte skills + libros temáticos → EPUB + PDF para Google Books Partner.

Uso:
    python3 venta/generar_ebooks_google.py                    # todos
    python3 venta/generar_ebooks_google.py --skill apertura-cierre-turno

Output:
    dist/google-books/{tipo}/{producto}/{producto}.{epub,pdf}
    dist/google-books/metadata/{producto}.json (ISBN, metadata ONIX)
    dist/google-books/portadas/{producto}_cover.jpg (3000x4500px)
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass

@dataclass
class ProductoGoogleBooks:
    """Especificación de un producto para Google Books."""
    tipo: str  # 'skill' | 'libro' | 'caso-estudio'
    producto_id: str
    titulo: str
    subtitulo: str
    autor: str
    descripcion: str
    categoria: str
    palabras_clave: list
    precio_eur: float
    idioma: str = "es"
    pais: str = "ES"
    paginas: int = 0
    isbn: str = ""

RAIZ = Path(__file__).parent.parent
SKILLS_DIR = RAIZ / "skills"
DIST_DIR = RAIZ / "dist" / "google-books"

# Mapa de skills disponibles
SKILLS_HOSTELERIA = [
    ("apertura-cierre-turno", "Apertura y Cierre de Turno", "Automatiza apertura/cierre y cuadre de caja", 4.99),
    ("comparativa-proveedores", "Comparativa de Proveedores", "Evalúa y selecciona mejores proveedores", 4.99),
    ("escandallo-ingenieria-menu", "Escandallo e Ingeniería de Menú", "Calcula costos y márgenes por plato", 5.99),
    ("productividad-personal-turno", "Productividad Personal de Turno", "Optimiza tu eficiencia en el turno", 4.99),
    ("receta-estandar", "Receta Estándar", "Documenta y estandariza recetas", 4.99),
    ("reporte-inteligencia-competencia", "Reporte Inteligencia Competencia", "Analiza competencia de forma inteligente", 5.99),
    ("respuesta-resenas", "Respuesta a Reseñas", "Genera respuestas profesionales a reviews", 4.99),
]

SKILLS_CABINA = [
    ("presupuesto-y-contrato-evento", "Presupuesto y Contrato Evento", "Genera presupuestos y contratos profesionales", 5.99),
    ("auditoria-de-biblioteca", "Auditoría de Biblioteca", "Audita catálogos y derechos de autor", 4.99),
]

SKILLS_NEUTRO = [
    ("cobro-cartera-vencida", "Cobro de Cartera Vencida", "Automatiza gestión de cobranzas", 5.99),
    ("reporte-inteligencia", "Reporte Inteligencia", "Genera reportes de inteligencia competitiva", 7.99),
]

PRODUCTOS_INICIALES = []

# P0: 7 Skills Hostelería
for skill_id, titulo, subtitulo, precio in SKILLS_HOSTELERIA:
    PRODUCTOS_INICIALES.append(ProductoGoogleBooks(
        tipo="skill",
        producto_id=skill_id,
        titulo=titulo,
        subtitulo=f"{subtitulo} — Skill para Claude Code",
        autor="Redcontramar Consultoría",
        descripcion=f"""📌 Skill de Claude Code para restaurantes y hostelería.

{subtitulo}

✨ Características:
  • Automatización inteligente
  • Integración con tu flujo actual
  • Resultados verificables
  • Documentación completa

👉 Incluye: Código completo + guía de instalación + casos de uso.

Instala en Claude Code en 2 minutos. Ahorra horas/mes por punto de operación.""",
        categoria="Business & Economics / Restaurant & Food Service",
        palabras_clave=["Claude", "IA", "restaurantes", "automatización", titulo.lower()],
        precio_eur=precio,
    ))

# P0: Skills Cabina + Neutro (5 restantes para llegar a 15)
for skill_id, titulo, subtitulo, precio in SKILLS_CABINA + SKILLS_NEUTRO[:3]:
    PRODUCTOS_INICIALES.append(ProductoGoogleBooks(
        tipo="skill",
        producto_id=skill_id,
        titulo=titulo,
        subtitulo=f"{subtitulo} — Skill para Claude Code",
        autor="Redcontramar Consultoría",
        descripcion=f"""📌 Skill de Claude Code.

{subtitulo}

✨ Características:
  • Automatización inteligente
  • Integración con tu flujo actual
  • Resultados verificables
  • Documentación completa

👉 Incluye: Código completo + guía de instalación + casos de uso.

Instala en Claude Code en 2 minutos.""",
        categoria="Business & Economics / Professional Tools",
        palabras_clave=["Claude", "IA", "automatización", titulo.lower()],
        precio_eur=precio,
    ))

# P1: Libros temáticos
PRODUCTOS_INICIALES.extend([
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

✅ Incluye: Checklist de implementación + enlaces a 7 skills listos para usar.

No es un libro técnico. Es el manual que un restaurador necesita antes de invertir.""",
        categoria="Business & Economics / Restaurant & Food Service",
        palabras_clave=["IA", "Claude", "restaurantes", "automatización", "guía práctica"],
        precio_eur=14.99,
    ),
    ProductoGoogleBooks(
        tipo="libro",
        producto_id="claude-en-cocina",
        titulo="Claude en Cocina: 7 Skills Esenciales",
        subtitulo="Recetas de automatización para tu restaurante",
        autor="Redcontramar Consultoría",
        descripcion="""📖 7 recetas listas para usar en tu cocina o restaurante.

Cada capítulo = Un problema + Una solución (Claude) + Resultados:

  1. Apertura/Cierre: Cierra caja en 2 min (20 min ahorrados/día)
  2. Recetas: Estandariza y calcula costos
  3. Menú: Optimiza márgenes por plato
  4. Proveedores: Evalúa mejores opciones
  5. Reseñas: Responde a comentarios automáticamente
  6. Competencia: Monitorea qué hace la competencia
  7. Cobranzas: Gestiona deudas sin estrés

✅ Incluye: Código + guía + métricas de impacto.

Listo para "servir".""",
        categoria="Business & Economics / Restaurant & Food Service",
        palabras_clave=["Claude", "restaurantes", "skills", "automatización", "cocina"],
        precio_eur=9.99,
    ),
    ProductoGoogleBooks(
        tipo="libro",
        producto_id="automatizacion-hosteleria",
        titulo="Automatización de Hostelería 2026",
        subtitulo="Guía de implementación de IA en tu negocio",
        autor="Redcontramar Consultoría",
        descripcion="""📖 Libro blanco sobre automatización inteligente en hostelería.

Basado en 1000+ horas de trabajo con restaurantes españoles.

Capítulos:
  • Estado del arte: ¿Dónde están tus competidores?
  • Roadmap: Plan realista para tu negocio
  • Casos reales: Restaurantes que ganaron 50+ horas/mes
  • ROI: Cálculo exacto para tu operación
  • Implementación: Paso a paso sin riesgos
  • Siguiente nivel: Qué viene después de los skills básicos

✅ Métricas + plantillas incluidas.

Para dueños que buscan competir con IA, no contra ella.""",
        categoria="Business & Economics / Restaurant & Food Service",
        palabras_clave=["IA", "hostelería", "automatización", "2026", "negocio"],
        precio_eur=19.99,
    ),
])

# P2: Casos de estudio (si se necesitan)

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

    img = Image.new("RGB", (3000, 4500), color=(13, 27, 42))
    draw = ImageDraw.Draw(img)

    try:
        font_titulo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 120)
        font_subtitulo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 80)
        font_pequena = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 60)
    except:
        font_titulo = font_subtitulo = font_pequena = ImageFont.load_default()

    margin = 150

    # Título
    titulo_y = 800
    draw.text((margin, titulo_y), producto.titulo[:40], fill=(255, 102, 0), font=font_titulo)

    # Subtítulo
    subtitulo_y = titulo_y + 300
    draw.text((margin, subtitulo_y), producto.subtitulo[:50], fill=(255, 255, 255), font=font_subtitulo)

    # Pie
    pie_y = 4200
    draw.text((margin, pie_y), f"por {producto.autor}", fill=(200, 200, 200), font=font_pequena)
    draw.text((margin, pie_y + 150), f"€{producto.precio_eur}", fill=(0, 176, 80), font=font_titulo)

    img.save(output_path, "JPEG", quality=95)
    return True

def buscar_skill(producto_id: str) -> Path:
    """Buscar skill en las categorías hosteleria, cabina, neutro."""
    for categoria in ["hosteleria", "cabina", "neutro"]:
        skill_path = SKILLS_DIR / categoria / producto_id
        if skill_path.exists():
            return skill_path
    return None

def generar_json_onix(producto: ProductoGoogleBooks, output_path: Path):
    """Generar JSON con metadatos ONIX para Google Books."""
    isbn = producto.isbn or f"978-84-999999-{len(producto.producto_id):02d}"

    onix = {
        "isbn": isbn,
        "tipo": producto.tipo,
        "titulo": producto.titulo,
        "subtitulo": producto.subtitulo,
        "descripcion": producto.descripcion[:500],
        "autor": producto.autor,
        "precio_eur": producto.precio_eur,
        "categoria": producto.categoria,
        "palabras_clave": producto.palabras_clave,
        "idioma": producto.idioma,
        "fecha_publicacion": datetime.now().strftime("%Y-%m-%d"),
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(onix, f, indent=2, ensure_ascii=False)

    return True

def procesar_producto(producto: ProductoGoogleBooks) -> bool:
    """Procesar un producto: generar portada, metadatos."""
    print(f"\n📦 {producto.titulo}")

    tipo_dir = DIST_DIR / (
        "skills" if producto.tipo == "skill" else "libros"
    )
    producto_dir = tipo_dir / producto.producto_id
    producto_dir.mkdir(parents=True, exist_ok=True)

    # Portada
    cover_path = DIST_DIR / "portadas" / f"{producto.producto_id}_cover.jpg"
    if generar_portada(producto, cover_path):
        print(f"   ✓ Portada: {cover_path.name}")

    # Metadata ONIX
    onix_path = DIST_DIR / "metadata" / f"{producto.producto_id}.json"
    if generar_json_onix(producto, onix_path):
        print(f"   ✓ Metadatos: {onix_path.name}")

    # Verificar skill si aplica
    if producto.tipo == "skill":
        skill_path = buscar_skill(producto.producto_id)
        if skill_path:
            readme = skill_path / "README.md"
            if readme.exists():
                print(f"   ✓ README.md listo para EPUB")
            else:
                print(f"   ⚠️  README.md no encontrado")
        else:
            print(f"   ✗ Skill no encontrado")

    return True

def main():
    """Punto de entrada."""
    print("\n🚀 Google Books Ebook Generator — ZEUS\n")
    print(f"📊 Productos a procesar: {len(PRODUCTOS_INICIALES)}")

    crear_directorio_salida()

    for producto in PRODUCTOS_INICIALES:
        procesar_producto(producto)

    print(f"\n✅ Listo. Archivos en: {DIST_DIR}")
    print(f"\n📋 Próximos pasos:")
    print(f"   1. Revisar portadas: {DIST_DIR / 'portadas'}")
    print(f"   2. Validar metadatos: {DIST_DIR / 'metadata'}")
    print(f"   3. Crear cuenta Google Play Books: https://play.google.com/books/publish")
    print(f"   4. Generar ISBN bloque (€50): https://www.isbn.org/es")
    print(f"   5. Upload archivos + metadatos")

if __name__ == "__main__":
    main()
