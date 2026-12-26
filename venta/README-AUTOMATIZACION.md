# Automatización Google Play Books Partner — ZEUS

Dos scripts para automatizar completamente la publicación de ebooks en Google Play Books.

---

## 📋 Scripts Disponibles

### 1. `automatizar_google_books.py` (Simulado)
**Para testing y dry-run sin credenciales reales.**

```bash
python3 venta/automatizar_google_books.py \
    --email sberriozabal@gmail.com \
    --password "dummy" \
    --nif "TUNIFDEEEMPRESA" \
    --phone "+34666777888" \
    --iban "ES9121000418450200051332"
```

✅ **Ventajas:**
- No necesita credenciales reales
- Perfecto para testing del flujo
- Genera logs completos
- Mapea ISBNs automáticamente

❌ **Limitaciones:**
- No hace login real
- No sube archivos reales
- No publica en Google

---

### 2. `automatizar_google_books_selenium.py` (PRODUCCIÓN) ⭐
**Automatiza REALMENTE todo el proceso usando Selenium.**

```bash
python3 venta/automatizar_google_books_selenium.py \
    --email sberriozabal@gmail.com \
    --password "tu_contraseña_google_real" \
    --nif "TUNIFDEEEMPRESA" \
    --phone "+34666777888" \
    --iban "ES9121000418450200051332" \
    --headless false  # Mostrar navegador (true para headless)
```

✅ **Automatiza:**
1. ✓ Login en Google (con soporte 2FA)
2. ✓ Crear cuenta Google Play Books Partner
3. ✓ Configurar perfil de publicador
4. ✓ Configurar datos fiscales
5. ✓ Configurar método de pago
6. ✓ Generar/mapear ISBN bloque (13 ISBNs)
7. ✓ Generar 13 EPUBs desde README.md
8. ✓ Subir EPUBs al portal
9. ✓ Publicar todos los productos

---

## 🔐 Seguridad

### ⚠️ Credenciales
- **NUNCA** commits credenciales a GitHub
- Usa variables de entorno:
  ```bash
  export GOOGLE_EMAIL="sberriozabal@gmail.com"
  export GOOGLE_PASSWORD="tu_contraseña"
  export GOOGLE_NIF="TUNIFDEEEMPRESA"
  export GOOGLE_PHONE="+34666777888"
  export GOOGLE_IBAN="ES9121000418450200051332"
  ```

- Luego en script:
  ```bash
  python3 venta/automatizar_google_books_selenium.py \
      --email "$GOOGLE_EMAIL" \
      --password "$GOOGLE_PASSWORD" \
      --nif "$GOOGLE_NIF" \
      --phone "$GOOGLE_PHONE" \
      --iban "$GOOGLE_IBAN"
  ```

### 2FA en Google
Si Google pide autenticación de 2 factores:
1. Script pausará con mensaje: "Por favor completa en el navegador..."
2. Completa la verificación (código SMS, app authenticator, etc.)
3. Presiona ENTER en terminal para continuar

---

## 📊 Flujo de Ejecución

```
INICIO
  │
  ├─ [1] Login Google
  │       ├─ Envía email
  │       ├─ Envía contraseña
  │       └─ Maneja 2FA si es necesario
  │
  ├─ [2] Acceder Google Play Books
  │       └─ Navega a https://play.google.com/books/publish
  │
  ├─ [3] Completar Perfil
  │       ├─ Nombre: "Redcontramar Consultoría"
  │       ├─ País: ES
  │       └─ Teléfono: [tu teléfono]
  │
  ├─ [4] Datos Fiscales
  │       ├─ NIF: [tu NIF]
  │       ├─ País: España
  │       └─ Tipo: Empresa
  │
  ├─ [5] Método de Pago
  │       ├─ Tipo: Transferencia bancaria
  │       └─ IBAN: [tu IBAN]
  │
  ├─ [6] Generar ISBN Bloque
  │       └─ 13 ISBNs: 978-84-999999-00 a -12
  │
  ├─ [7] Generar 13 EPUBs
  │       ├─ Pandoc: README.md → EPUB
  │       ├─ Portadas: 3000x4500px
  │       └─ Metadatos: ISBN + categorías
  │
  ├─ [8] Subir EPUBs
  │       └─ Upload a Google Play Books
  │
  ├─ [9] Publicar Productos
  │       └─ Habilitar venta en Google Books
  │
  └─ FIN
     ⏳ Esperar aprobación Google (24-48h)
```

---

## 📂 Archivos Generados

```
dist/google-books/
├── portadas/           # 14 portadas profesionales (3000x4500px)
├── metadata/           # 14 JSONs con ISBN + categorías
├── skills/             # EPUBs de skills (vacío hasta generar)
├── libros/             # EPUBs de libros (vacío hasta generar)
└── casos-estudio/      # (futuro)

logs/
└── google_books_selenium.log  # Log completo de ejecución
```

---

## ⚙️ Requisitos

```bash
# Dependencias Python
pip install selenium requests beautifulsoup4 cryptography

# Chrome/Chromium (ya debe estar instalado)
which chromium  # o which google-chrome

# Pandoc (para generar EPUBs)
brew install pandoc  # macOS
apt-get install pandoc  # Linux
choco install pandoc  # Windows
```

---

## 🚀 Ejecución Recomendada

### Paso 1: Testing (sin credenciales reales)
```bash
python3 venta/automatizar_google_books.py \
    --email sberriozabal@gmail.com \
    --password "dummy" \
    --nif "12345678Z" \
    --phone "+34666777888" \
    --iban "ES9121000418450200051332"
```

Revisa `logs/google_books_automation.log`

### Paso 2: Ejecución Real
```bash
# Opción A: Variables de entorno (más seguro)
export GOOGLE_PASSWORD="tu_contraseña_real"

python3 venta/automatizar_google_books_selenium.py \
    --email sberriozabal@gmail.com \
    --password "$GOOGLE_PASSWORD" \
    --nif "12345678Z" \
    --phone "+34666777888" \
    --iban "ES9121000418450200051332" \
    --headless false

# Opción B: Directa (menos seguro, pero funciona)
python3 venta/automatizar_google_books_selenium.py \
    --email sberriozabal@gmail.com \
    --password "tu_contraseña_real" \
    --nif "12345678Z" \
    --phone "+34666777888" \
    --iban "ES9121000418450200051332" \
    --headless false
```

Revisa logs y navegador en tiempo real.

---

## 📋 Troubleshooting

| Problema | Solución |
|---|---|
| "Chrome not found" | Instala Chrome o Chromium |
| "Timeout esperando elemento" | Aumenta esperas en script (wait.until timeout) |
| "2FA required" | Completa en navegador cuando aparezca el mensaje |
| "IBAN inválido" | Verifica formato: 26 dígitos para ES |
| "Tax ID rejected" | Google puede pedir documentación (CIF/DNI) |

---

## 📊 Próximos Pasos

1. **Hoy:** Ejecutar `automatizar_google_books_selenium.py`
2. **24-48h:** Google aprueba y publica los 13 productos
3. **Inmediato:** Revisar en https://play.google.com/books/publish
4. **Semana 2:** Comenzar promoción en redes sociales

---

## 📝 Log de Ejecución

Cada ejecución genera un log:

```
logs/google_books_selenium.log
```

Ejemplo de log exitoso:

```
[2026-12-26 14:30:00] INFO: 🚀 Inicializando automatización para: sberriozabal@gmail.com
[2026-12-26 14:30:01] INFO: 📍 Iniciando navegador Chrome...
[2026-12-26 14:30:03] INFO: ✓ Navegador iniciado
[2026-12-26 14:30:05] INFO: 📍 PASO 1: Login en Google
[2026-12-26 14:30:08] INFO: ✓ Login completado
...
[2026-12-26 14:35:45] INFO: ✅ FLUJO COMPLETO EXITOSO
```

---

## 🤝 Soporte

Si hay problemas:
1. Revisa `logs/google_books_selenium.log`
2. Ejecuta con `--headless false` para ver navegador
3. Captura pantalla del error
4. Contacta a Claude si no es resoluble

---

**Estado:** 🟢 PRODUCCIÓN  
**Última actualización:** 2026-12-26  
**Autor:** Claude Code (automatizado)
