#!/usr/bin/env bash
# Yeni bir bulut makinesinde gerekenleri kurar (tekrar çalıştırmak zararsızdır).
set -euo pipefail
cd "$(dirname "$0")"
pip install -q edge-tts numpy 2>&1 | grep -v -i warning || true
# Yedek ses (Microsoft sesi alınamazsa): Piper "fettah" (CC0). Kurulamazsa sadece uyarır.
pip install -q "sherpa-onnx==1.13.8" 2>&1 | grep -v -i warning || echo "uyarı: yedek ses motoru kurulamadı"
node -e "require('playwright')" >/dev/null 2>&1 || { echo "HATA: Playwright bulunamadı"; exit 1; }
command -v ffmpeg >/dev/null || { echo "HATA: ffmpeg bulunamadı"; exit 1; }
mkdir -p cache/emoji out models
echo "kurulum tamam"
