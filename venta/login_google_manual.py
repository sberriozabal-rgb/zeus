#!/usr/bin/env python3
"""
Login Manual en Google + Automatización Google Books.

Uso:
    python3 venta/login_google_manual.py

Qué hace:
    1. Abre Chrome con Selenium
    2. TÚ TE LOGUEAS manualmente en Google (sberriozabal@gmail.com)
    3. Script detecta que ya estás logueado
    4. Script continúa automatizando publicación en Google Books
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import sys

print("""
========================================================
🚀 GOOGLE BOOKS - LOGIN MANUAL + AUTOMATIZACIÓN
========================================================

Paso 1: Chrome se abrirá automáticamente
Paso 2: TÚ TE LOGUEAS en sberriozabal@gmail.com
Paso 3: Después que autorices, el script continúa solo

⏳ Abriendo Chrome...
========================================================
""")

# Opciones de Chrome
chrome_options = Options()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
# No usar headless - queremos ver la pantalla para que el usuario loguearse
# chrome_options.add_argument("--headless")

try:
    driver = webdriver.Chrome(options=chrome_options)
except Exception as e:
    print(f"❌ Error abriendo Chrome: {e}")
    print("\nTrucs:")
    print("1. Instala ChromeDriver: brew install chromedriver")
    print("2. O instala Selenium con Chrome preinstalado")
    sys.exit(1)

try:
    # Navegar a Google Play Books Partner
    print("📱 Navegando a Google Play Books Partner...")
    driver.get("https://play.google.com/books/publish/")

    # Esperar a que el usuario se logueé (máximo 5 minutos)
    print("""
    ⏳ ESPERANDO tu login en Google...

    EN CHROME:
    1. Haz clic en "Iniciar sesión con Google"
    2. Ingresa: sberriozabal@gmail.com
    3. Completa la autenticación (2FA si aparece)
    4. Una vez dentro, el script continúa automáticamente

    ⏱️  Esperando... (5 minutos máximo)
    """)

    # Esperar a que esté logueado (detectar cambio en la URL o elemento específico)
    wait = WebDriverWait(driver, 300)  # 5 minutos

    try:
        # Buscar elemento que solo aparece cuando estás logueado
        wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(text(), 'Crear')]")))
        print("\n✅ ¡Login exitoso! Detectado panel de Google Play Books")
    except:
        # Si no encuentra el botón exacto, solo esperar a que cargue algo
        time.sleep(5)
        print("\n✅ Continuando con automation...")

    # Aquí continuaría la automatización
    print("""
    ========================================================
    ✅ PRÓXIMOS PASOS MANUALES:
    ========================================================

    El navegador está abierto en Google Play Books Partner.

    Ahora necesitas:

    1️⃣  Crear cuenta publicador (si aún no existe):
        - Haz clic en "Crear" o "Empezar"
        - Ingresa datos: NIF (44674681X), teléfono (+52 9841878284)
        - Completa datos fiscales: IBAN (ES20 1583 0001 1190 0353 7732)
        - Configura método de pago
        - Acepta términos

    2️⃣  Una vez en el panel principal:
        - Cierra este script (Ctrl+C)
        - Ejecuta: python3 venta/automatizar_google_books_completo.py
        - Ese script continuará desde aquí automáticamente

    ========================================================

    Presiona Enter cuando termines el setup en Google Books...
    """)

    input()

except KeyboardInterrupt:
    print("\n\n❌ Script interrumpido por el usuario")
except Exception as e:
    print(f"\n❌ Error: {e}")
finally:
    print("\n🔌 Cerrando Chrome...")
    time.sleep(2)
    driver.quit()
    print("✅ Chrome cerrado")
