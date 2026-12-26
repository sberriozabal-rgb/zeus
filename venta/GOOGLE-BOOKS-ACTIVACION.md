# Activación Google Books Partner — ZEUS Decision 13+

**Objetivo:** Monetización directa en Google Play Books de todos los productos ZEUS (ebooks de skills, libros temáticos, casos de estudio).

**Responsable:** Sergio  
**Inicio:** 2026-12-26  
**Timeline:** 2-4 semanas (sandbox → producción)

---

## Fase 1: Preparación de Contenido (5-7 días)

### 1.1 Inventario de Productos para Google Books

| Tipo | Producto | Formato | Precio 📊 | Prioridad |
|---|---|---|---|---|
| **Ebooks de Skills** | 15 skills individuales (SKILL.md → EPUB) | EPUB 3.0 | €4.99–€9.99 | 🔴 P0 |
| | "Octava Completa" (pack de 15) | PDF + EPUB | €39.99 | 🔴 P0 |
| **Libros Temáticos** | "IA para Restaurantes: Guía Completa" | PDF + EPUB | €14.99 | 🟠 P1 |
| | "Claude en Cocina: 7 Skills Esenciales" | EPUB | €9.99 | 🟠 P1 |
| | "Automatización Hostelería 2026" | PDF | €19.99 | 🟠 P1 |
| **Casos de Estudio** | "ZEUS Decision 13: Estudio de Caso" | PDF + EPUB | €7.99 | 🟡 P2 |
| | "Métricas de Implementación IA en Restaurantes" | EPUB | €5.99 | 🟡 P2 |

**Total SKUs:** 7 productos iniciales | Ingresos proyectados: €350–€500/mes (año 1)

### 1.2 Conversión de Contenido

```bash
# Estructura de archivos a preparar:
dist/google-books/
├── ebooks-skills/              # 15 skills → EPUB
│   ├── apertura-cierre-turno.epub
│   ├── reporte-inteligencia.epub
│   └── ... (13 más)
├── libros-tematicos/           # 3 libros → PDF + EPUB
│   ├── ia-para-restaurantes/
│   │   ├── ia-para-restaurantes.epub
│   │   ├── ia-para-restaurantes.pdf
│   │   └── portada.jpg (3000x4500px)
│   └── ...
├── casos-estudio/
│   ├── zeus-decision-13.pdf
│   ├── zeus-decision-13.epub
│   └── portada.jpg
└── metadata/
    ├── isbn-mapping.json       # SKU local → ISBN Google Books
    ├── productos.json          # Metadatos estructurados
    └── descripciones.md        # Textos de Google Books
```

### 1.3 Herramientas Requeridas

| Herramienta | Función | Link |
|---|---|---|
| Pandoc | Convertir MD → EPUB/PDF | https://pandoc.org |
| Calibre | Validar EPUB, generar PDF | https://calibre-ebook.com |
| Google Play Books Partner | Portal de publicación | https://play.google.com/books/publish |
| Canva / GIMP | Portadas profesionales | venta/generar_portadas.py (mejorar) |

---

## Fase 2: Configuración Google Play Books Partner (2-3 días)

### 2.1 Setup de Cuenta

**Pasos:**

1. **Acceso a Google Play Books Partner Center**
   - URL: https://play.google.com/books/publish
   - Usar cuenta: sergio@redcontramar.com
   - Verificación: Código de confirmación por email
   - Validar teléfono y datos fiscales

2. **Crear Perfil de Publicador**
   - Nombre: "Redcontramar Consultoría"
   - País: España (ES)
   - Moneda: EUR
   - Datos fiscales: VAT/NIF

3. **Configurar Pago**
   - Método: Transferencia bancaria (EUR)
   - Cuenta: [Redcontramar]
   - Umbral de pago: €100 (configurable)
   - Frecuencia: Mensual

4. **Revisar Términos**
   - Google Play Books: 70/30 (autor 70%)
   - Período de pago: 30 días tras cierre de mes
   - Control de precio: sí, rango permitido €0.99–€199.99

### 2.2 Distribución (Opcional)

**Decisión:** ¿Solo Google Play Books o también agregadores?

- **Solo Google:** ✅ Control total, 70%, pero menor reach
- **Agregadores** (Draft2Digital, PublishDrive, Smashwords):
  - Distribución a 50+ librerías (Kindle, Apple Books, Kobo, etc.)
  - Comisión: 10–15%
  - **Recomendación:** Usar agregador para máx distribución

---

## Fase 3: Creación de Ebooks

### 3.1 Estándar de Producción

**EPUB 3.0 Specification:**
- Encoding: UTF-8
- Metadatos: ONIX 3.0 (Dublin Core)
- Portada: 3000 × 4500px @ 300 DPI (JPEG/PNG)
- Fuentes incluidas: sí (Noto Sans)
- Validación: EpubCheck v5.0+

**PDF Specification:**
- Formato: PDF/X-1a (compatible con Amazon KDP)
- Portada: same as EPUB
- Resolución: 300 DPI
- Compresión: Flate (máx calidad)

### 3.2 Script: Generar Ebooks Automáticamente

**Crear:** `venta/generar_ebooks_google.py`

```python
#!/usr/bin/env python3
"""
Convierte skills + libros temáticos → EPUB + PDF para Google Books.

Uso:
    python3 venta/generar_ebooks_google.py                    # todos
    python3 venta/generar_ebooks_google.py --skill apertura-cierre-turno
    python3 venta/generar_ebooks_google.py --libro ia-restaurantes
    python3 venta/generar_ebooks_google.py --publish          # sube a Google Books

Dependencias:
    - pandoc >= 2.19
    - calibre >= 5.0
    - pillow >= 9.0
    - pyyaml >= 6.0

Output:
    dist/google-books/{tipo}/{producto}/{producto}.{epub,pdf}
    dist/google-books/metadata/{producto}.json (ISBN, metadata ONIX)
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

# TO IMPLEMENT
```

### 3.3 Portadas Profesionales

**Mejora:** `venta/generar_portadas.py`

Especificaciones:
- Tamaño: 3000 × 4500 px (ratio 2:3)
- Estilo: Consistencia visual con marca Redcontramar
- Elementos: Título, subtítulo, autor, logo, ISBN

**Paleta McKinsey + Redcontramar:**
- Fondo: Azul marino (#0D1B2A) o blanco
- Acentos: Naranja (#FF6600), Verde (#00B050)
- Tipografía: Montserrat (títulos), Open Sans (body)

---

## Fase 4: Metadatos y SEO

### 4.1 Estructura ONIX para Google Books

```json
{
  "isbn": "978-84-123456-00-1",
  "titulo": "Apertura y Cierre de Turno: Automatización con Claude",
  "subtitulo": "7 pasos para cerrar caja en 2 minutos",
  "autor": "Sergio Redcontramar Consultoría",
  "descripcion": "Skill para Claude Code que automatiza la apertura y cierre de turno...",
  "categoria": "Business & Economics / Restaurant & Food Service",
  "subcategorias": [
    "Computers / Artificial Intelligence",
    "Business / Operations"
  ],
  "palabras_clave": ["Claude", "IA", "restaurantes", "automatización", "punto de venta"],
  "precio_eur": 4.99,
  "idioma": "es",
  "pais_publicacion": "ES",
  "fecha_publicacion": "2026-12-26",
  "paginas": 32,
  "formato": "EPUB 3.0",
  "editorial": "Redcontramar Consultoría"
}
```

### 4.2 Descripciones para Google Books

**Fórmula:** Problema → Solución (Claude) → Beneficios → CTA

**Ejemplo - Apertura Cierre:**
```
📌 Problema: Restaurantes pierden 20–30 min al cierre de turno solo en conteo manual.

✨ Solución: Skill de Claude que automatiza:
  • Lectura de tickets de punto de venta
  • Validación de cuadre de caja
  • Informe de discrepancias
  • Generación de acta de cierre

📊 Resultados: 7–8 min al cierre + 0 discrepancias por error manual.

👉 Incluye: Código completo + guía de integración + 3 casos de éxito.

[Compra aquí] → Instalar en Claude Code en 2 minutos.
```

---

## Fase 5: Publicación y Distribución

### 5.1 Publicar en Google Play Books

1. **Acceder a Google Play Books Partner**
   - Sign in → https://play.google.com/books/publish
   - Create new publication → Select language (Spanish)

2. **Upload Files**
   - Formato: EPUB 3.0 (recomendado) o PDF
   - Tamaño máx: 2 GB
   - Verificar con EpubCheck

3. **Completar Metadatos**
   - ISBN: Asignar o generar (Redcontramar)
   - Portada: 3000 × 4500 px
   - Descripción: Usar textos de §4.2
   - Categoría: Seleccionar 2 de 20+

4. **Establecer Precio**
   - Moneda: EUR
   - Rango: €0.99–€199.99
   - Formato: €X.99 (psicológico)

5. **Revisar y Publicar**
   - Esperar aprobación: 24–48h
   - Google Books: inmediato
   - Agregadores (si aplica): 7–14 días

### 5.2 Distribución Extendida (Opcional)

**Via Draft2Digital / PublishDrive:**

| Plataforma | Comisión | Tiempo | Alcance |
|---|---|---|---|
| Kindle (Amazon) | 30% | 24h | 50M+ readers |
| Apple Books | 30% | 2–3 días | 20M+ readers |
| Kobo | 30% | 24h | 10M+ readers |
| Google Play Books | Directo 70% | 48h | 5M+ readers |
| Tolino, Scribd, etc. | 20–30% | 7–14 días | 15M+ readers |

**Recomendación:** Publicar primero en Google Play Books (70%), luego via Draft2Digital si se abre.

---

## Fase 6: Seguimiento y Métricas

### 6.1 Dashboard de Ventas

**Tracking mensual:**

```
Google Play Books Dashboard
├── Impresiones (search results)
├── Clics (a página de producto)
├── Conversiones (descargas/compras)
├── Ingresos netos (EUR)
├── Rating & reviews
└── Top markets (países)
```

**KPIs Objetivo (Año 1):**
- P0 (15 skills): 50 ventas/mes c/u = €750/mes
- P1 (libros temáticos): 100 ventas/mes = €1,500/mes
- P2 (casos estudio): 20 ventas/mes = €150/mes
- **Total proyectado: €2,400/mes = €28,800/año**

### 6.2 Optimización Contínua

- **Mensual:** Revisar analytics, ajustar descripciones y precios
- **Trimestral:** Crear variantes temáticas (bundles, ediciones especiales)
- **Anual:** Evaluar agregadores, traducir a ENG/FR/PT

---

## Checklist de Implementación

- [ ] **§1: Preparación de Contenido**
  - [ ] Listar 7 productos iniciales
  - [ ] Recopilar documentación (MD → SKILL.md)
  - [ ] Crear portadas profesionales
  - [ ] Validar estructura EPUB/PDF

- [ ] **§2: Google Play Books Partner**
  - [ ] Crear cuenta
  - [ ] Verificar email + teléfono
  - [ ] Ingresar datos fiscales
  - [ ] Configurar pago

- [ ] **§3: Crear Ebooks**
  - [ ] Script `generar_ebooks_google.py`
  - [ ] Convertir MD → EPUB (Pandoc)
  - [ ] Validar EPUB (EpubCheck)
  - [ ] Generar PDF paralelo

- [ ] **§4: Metadatos**
  - [ ] Crear JSON ONIX para cada producto
  - [ ] Escribir descripciones SEO-optimized
  - [ ] Asignar ISBN (13 dígitos)
  - [ ] Validar palabras clave

- [ ] **§5: Publicación**
  - [ ] Upload EPUB a Google Play Books
  - [ ] Completar metadatos en portal
  - [ ] Establecer precio (EUR)
  - [ ] Revisar previsualizador

- [ ] **§6: Distribución**
  - [ ] Monitorear Google Books Analytics
  - [ ] Crear dashboard de ventas
  - [ ] Evaluar agregadores (Draft2Digital)
  - [ ] Optimizar descripciones mes 1–3

---

## Presupuesto Estimado

| Concepto | Costo | Notas |
|---|---|---|
| ISBN (13 dígitos × 7 SKUs) | €35–70 | Generar bloque en ISBN España |
| Portadas profesionales | €0–200 | Canva Pro o diseñador freelance |
| Pandoc + Calibre | €0 | Open source |
| Dominio/email | Incluido | Via Redcontramar |
| **TOTAL** | **€35–270** | Inversión baja, retorno alto (mes 2–3) |

---

## Decisiones Pendientes

- **D·16:** ¿ISBN bloques de 7 u individual? → Recomendación: bloque (€50 de una vez)
- **D·17:** ¿Draft2Digital + agregadores desde inicio o solo Google Play Books? → Recomendación: fase 1 solo Google (control); fase 2 (mes 2) agregadores
- **D·18:** ¿Precios fijos o dinámicos (descuentos por volumen)?  → Recomendación: fijos en EUR; bundling de skills en P1
- **D·19:** ¿Marketing integrado con Gumroad/Polar o separado? → Recomendación: separado (público diferente: lectores vs makers)

---

**Status:** 🟡 **PENDIENTE DE APROBACIÓN SERGIO**  
**Próximo paso:** Validar plan + asignar recursos de codificación para script `generar_ebooks_google.py`

