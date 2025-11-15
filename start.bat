@echo off
echo ============================================
echo RAG AI Asszisztens - Gyors Inditas
echo ============================================
echo.

REM Check if qdrant_storage exists
if not exist "qdrant_storage" (
    echo [1/2] Dokumentum feldolgozasa...
    python scripts/process_documents.py
    echo.
) else (
    echo [OK] Vektor adatbazis mar letezik
    echo.
)

echo [2/2] Alkalmazas inditasa...
echo.
echo ============================================
echo Alkalmazas elerheto: http://localhost:5000
echo ============================================
echo.
echo Nyomj Ctrl+C a leallitashoz
echo.

python app.py
