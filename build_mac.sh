#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# Build script para macOS  →  produce RegistroAsesorias.app + .dmg
# Requisito único: Python 3.11+ con pip
# ─────────────────────────────────────────────────────────────────────────────

set -e

echo "📦 Instalando dependencias..."
pip install -r requirements.txt --quiet

echo "🔨 Compilando aplicación..."
pyinstaller \
  --noconfirm \
  --clean \
  --windowed \
  --name "Registro de Asesorías" \
  --add-data "*.py:." \
  app.py

echo ""
echo "✅ Listo. La aplicación está en:  dist/Registro de Asesorías.app"
echo "   Puedes arrastrarla a /Applications o enviarla directamente."
