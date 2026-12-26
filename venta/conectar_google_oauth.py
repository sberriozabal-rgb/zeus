#!/usr/bin/env python3
"""
Setup OAuth2 de Google — Una sola vez, luego automatizado.

Uso:
    python3 venta/conectar_google_oauth.py

Qué hace:
    1. Abre navegador con link de autenticación Google
    2. Tú autorizas: sberriozabal@gmail.com
    3. Guarda token de forma segura en .env.local
    4. Listo para automatización (sin contraseña)

Después de esto, ejecuta:
    python3 venta/automatizar_google_books_completo.py
"""

import os
import sys
import json
import webbrowser
import subprocess
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlencode
import requests
import platform

RAIZ = Path(__file__).parent.parent
ENV_LOCAL = RAIZ / ".env.local"

# Google OAuth2 Credentials (crear en https://console.cloud.google.com/)
# Para este script, usamos credenciales de cliente público (desktop app)
CLIENT_ID = "YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com"
CLIENT_SECRET = "YOUR_GOOGLE_CLIENT_SECRET"
REDIRECT_URI = "http://localhost:8888/callback"
SCOPES = [
    "https://www.googleapis.com/auth/drive",  # Para leer/escribir archivos
    "https://www.googleapis.com/auth/spreadsheets",  # Datos fiscales
    "openid",  # Para obtener info del usuario
    "email",
    "profile"
]

class OAuth2Handler(BaseHTTPRequestHandler):
    """Maneja callback de OAuth2."""

    auth_code = None

    def do_GET(self):
        if self.path.startswith('/callback'):
            query = parse_qs(self.path.split('?')[1] if '?' in self.path else '')

            if 'code' in query:
                OAuth2Handler.auth_code = query['code'][0]
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                html = """
                    <html>
                        <body style="font-family: Arial; text-align: center; padding: 50px;">
                            <h1>Autorizacion exitosa</h1>
                            <p>Ya puedes cerrar este navegador.</p>
                            <p>Volviendo a la terminal...</p>
                        </body>
                    </html>
                """
                self.wfile.write(html.encode('utf-8'))
            else:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Error: No authorization code received")

    def log_message(self, format, *args):
        pass  # Silenciar logs

def obtener_token_google(email: str) -> dict:
    """Obtener token OAuth2 de Google."""

    print("\n🔐 Configurando autorización de Google...")
    print(f"📧 Email: {email}\n")

    # Paso 1: Generar URL de autenticación
    auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "login_hint": email,
        "access_type": "offline",
        "prompt": "consent"
    })

    print("📍 PASO 1: Abriendo navegador de Google...")
    print(f"   Link: {auth_url[:80]}...\n")

    # Paso 2: Iniciar servidor local
    server = HTTPServer(("localhost", 8888), OAuth2Handler)

    # Paso 3: Abrir navegador (Chrome/Chromium)
    try:
        if platform.system() == "Darwin":  # macOS
            subprocess.Popen(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", auth_url])
        elif platform.system() == "Linux":
            subprocess.Popen(["google-chrome", auth_url])
        elif platform.system() == "Windows":
            subprocess.Popen(["chrome.exe", auth_url])
        else:
            webbrowser.open(auth_url)
    except:
        webbrowser.open(auth_url)

    print("⏳ Esperando autorización en navegador...")
    print("   (Si no se abre el navegador, copia y pega este link):\n")
    print(f"   {auth_url}\n")

    # Esperar callback
    server.handle_request()
    server.server_close()

    if not OAuth2Handler.auth_code:
        print("❌ Error: No se recibió código de autorización")
        return None

    auth_code = OAuth2Handler.auth_code
    print("✓ Código de autorización recibido\n")

    # Paso 4: Intercambiar código por token
    print("📍 PASO 2: Intercambiando código por token...")

    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "code": auth_code,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code"
    }

    try:
        response = requests.post(token_url, data=token_data)
        response.raise_for_status()
        tokens = response.json()

        print("✓ Token obtenido exitosamente\n")

        return {
            "access_token": tokens.get("access_token"),
            "refresh_token": tokens.get("refresh_token"),
            "expires_in": tokens.get("expires_in"),
            "email": email
        }
    except requests.exceptions.RequestException as e:
        print(f"❌ Error obteniendo token: {e}")
        return None

def guardar_token(token_data: dict):
    """Guardar token de forma segura en .env.local"""

    print("📍 PASO 3: Guardando token de forma segura...\n")

    env_content = f"""# Google OAuth2 Tokens (MANTENER PRIVADO)
# ⚠️  NO COMMITEAR A GIT

GOOGLE_EMAIL={token_data['email']}
GOOGLE_ACCESS_TOKEN={token_data['access_token']}
GOOGLE_REFRESH_TOKEN={token_data['refresh_token']}
GOOGLE_TOKEN_EXPIRES={token_data['expires_in']}

# NIF/VAT empresa
GOOGLE_NIF=12345678Z
GOOGLE_PHONE=+34666777888
GOOGLE_IBAN=ES9121000418450200051332
"""

    with open(ENV_LOCAL, "w") as f:
        f.write(env_content)

    # Proteger archivo
    os.chmod(ENV_LOCAL, 0o600)

    print(f"✓ Token guardado en: {ENV_LOCAL}")
    print(f"   (Permisos: 0600 - solo tú puedes leerlo)\n")

    # Verificar .gitignore
    gitignore = RAIZ / ".gitignore"
    if gitignore.exists():
        with open(gitignore) as f:
            content = f.read()
        if ".env.local" not in content:
            with open(gitignore, "a") as f:
                f.write("\n.env.local  # OAuth2 tokens (PRIVADO)\n")
            print("✓ Añadido .env.local a .gitignore\n")

def main():
    """Punto de entrada."""

    print("=" * 60)
    print("🔐 AUTENTICACIÓN GOOGLE OAUTH2")
    print("=" * 60)
    print()
    print("Esto configura acceso seguro a tu cuenta Google.")
    print("Solo necesitas hacer esto UNA SOLA VEZ.\n")

    # Email
    email = input("📧 Email Google (ej: sberriozabal@gmail.com): ").strip()

    if not email or "@" not in email:
        print("❌ Email inválido")
        sys.exit(1)

    # Obtener token
    token_data = obtener_token_google(email)

    if not token_data:
        print("❌ Fallo en autenticación")
        sys.exit(1)

    # Guardar token
    guardar_token(token_data)

    # Configurar datos adicionales
    print("📋 Configurando datos adicionales...\n")

    nif = input("🆔 NIF/VAT empresa (ej: 12345678Z): ").strip()
    phone = input("📱 Teléfono (ej: +34666777888): ").strip()
    iban = input("💳 IBAN España (ej: ES9121000418450200051332): ").strip()

    # Actualizar .env.local
    env_content = f"""# Google OAuth2 Tokens (MANTENER PRIVADO)
# ⚠️  NO COMMITEAR A GIT

GOOGLE_EMAIL={email}
GOOGLE_ACCESS_TOKEN={token_data['access_token']}
GOOGLE_REFRESH_TOKEN={token_data['refresh_token']}
GOOGLE_TOKEN_EXPIRES={token_data['expires_in']}

# Datos empresa
GOOGLE_NIF={nif}
GOOGLE_PHONE={phone}
GOOGLE_IBAN={iban}
"""

    with open(ENV_LOCAL, "w") as f:
        f.write(env_content)

    print("\n" + "=" * 60)
    print("✅ CONFIGURACIÓN COMPLETADA")
    print("=" * 60)
    print(f"\n✓ Email: {email}")
    print(f"✓ Token: Guardado de forma segura")
    print(f"✓ NIF: {nif}")
    print(f"✓ IBAN: {iban[-4:]}")

    print("\n🚀 Próximo paso:")
    print("\n   python3 venta/automatizar_google_books_completo.py\n")

if __name__ == "__main__":
    main()
