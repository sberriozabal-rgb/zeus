#!/usr/bin/env python3
"""
SCRIPT MAESTRO: Ejecuta TODO automáticamente para publicar en Google Books.

Uso:
    python3 venta/ejecutar_google_books_ahora.py "tu_contraseña_google"

Qué hace:
    1. ✓ Actualiza .env.local con contraseña
    2. ✓ Ejecuta OAuth2 (conectar_google_oauth.py)
    3. ✓ Ejecuta automatización completa (automatizar_google_books_completo.py)
    4. ✓ Ejecuta optimización de ventas (optimizar_para_ventas.py)
    5. ✓ En 15-20 minutos: 13 productos EN VENTA en Google Books

Estado: 🟢 PRODUCCIÓN TOTAL
"""

import os
import sys
import subprocess
import time
from pathlib import Path

RAIZ = Path(__file__).parent.parent
ENV_LOCAL = RAIZ / ".env.local"

def actualizar_env(password: str):
    """Actualizar .env.local con contraseña."""
    print("📝 Actualizando configuración...")

    with open(ENV_LOCAL) as f:
        content = f.read()

    content = content.replace("GOOGLE_PASSWORD=PLACEHOLDER_WAITING_FOR_PASSWORD",
                             f"GOOGLE_PASSWORD={password}")

    with open(ENV_LOCAL, "w") as f:
        f.write(content)

    # Proteger archivo
    os.chmod(ENV_LOCAL, 0o600)
    print("✓ Configuración actualizada\n")

def ejecutar_script(script_path: Path, nombre: str) -> bool:
    """Ejecutar un script de Python."""
    print(f"\n{'='*60}")
    print(f"🚀 EJECUTANDO: {nombre}")
    print(f"{'='*60}\n")

    try:
        resultado = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=RAIZ,
            timeout=300  # 5 minutos max
        )

        if resultado.returncode == 0:
            print(f"\n✅ {nombre} completado\n")
            return True
        else:
            print(f"\n⚠️ {nombre} retornó código: {resultado.returncode}\n")
            return False
    except subprocess.TimeoutExpired:
        print(f"\n❌ {nombre} excedió timeout (5 min)\n")
        return False
    except Exception as e:
        print(f"\n❌ Error ejecutando {nombre}: {e}\n")
        return False

def main():
    """Punto de entrada."""

    if len(sys.argv) < 2:
        print("❌ Uso: python3 venta/ejecutar_google_books_ahora.py \"tu_contraseña\"")
        sys.exit(1)

    password = sys.argv[1]

    print("\n" + "="*60)
    print("🚀 AUTOMATIZACIÓN TOTAL: GOOGLE BOOKS")
    print("="*60)
    print("\nPublicando 13 productos automáticamente...")
    print("⏱️  Tiempo estimado: 15-20 minutos\n")

    # Paso 1: Actualizar configuración
    actualizar_env(password)

    # Paso 2: Ejecutar scripts en secuencia
    scripts = [
        (RAIZ / "venta" / "conectar_google_oauth.py", "PASO 1: OAuth2 Setup"),
        (RAIZ / "venta" / "automatizar_google_books_completo.py", "PASO 2: Publicación Google Books"),
        (RAIZ / "venta" / "optimizar_para_ventas.py", "PASO 3: Optimización de Ventas"),
    ]

    resultados = []
    for script_path, nombre in scripts:
        if script_path.exists():
            resultado = ejecutar_script(script_path, nombre)
            resultados.append((nombre, resultado))
            time.sleep(2)  # Pausa entre scripts
        else:
            print(f"⚠️  Script no encontrado: {script_path}")
            resultados.append((nombre, False))

    # Resumen final
    print("\n" + "="*60)
    print("📊 RESUMEN DE EJECUCIÓN")
    print("="*60 + "\n")

    todos_ok = True
    for nombre, resultado in resultados:
        status = "✅" if resultado else "❌"
        print(f"{status} {nombre}")
        if not resultado:
            todos_ok = False

    print("\n" + "="*60)

    if todos_ok:
        print("✅ AUTOMATIZACIÓN COMPLETADA EXITOSAMENTE")
        print("="*60)
        print("\n🎉 TUS 13 PRODUCTOS ESTÁN EN GOOGLE BOOKS")
        print("\n📊 Próximos pasos:")
        print("   1. Esperar aprobación Google (24-48 horas)")
        print("   2. Comenzar campaña de marketing (venta/PLAN-MARKETING-VENTAS.md)")
        print("   3. Monitorear ventas en Google Play Books Partner")
        print("\n📈 Meta: 2,500+ unidades vendidas (Año 1)")
        print("💰 Proyección: €25,000+ en ingresos\n")
    else:
        print("⚠️  EJECUCIÓN INCOMPLETA")
        print("="*60)
        print("\n❌ Uno o más scripts fallaron")
        print("   Revisa los logs arriba para más detalles\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
