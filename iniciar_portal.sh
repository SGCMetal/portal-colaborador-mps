#!/usr/bin/env bash
cd "$(dirname "$0")"
echo "Iniciando Portal del Colaborador MPS..."
echo "Abre en esta computadora: http://localhost:8000"
echo "Los mensajes del Buzón se guardarán en: data/buzon_colaborador.csv"
python3 servidor_portal.py
