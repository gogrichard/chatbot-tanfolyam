# 🚀 GYORS TELEPÍTÉSI ÚTMUTATÓ

## ⚡ 1 Perces Gyors Start (Windows)

```bash
# 1. Dupla klikk a start.bat fájlra
start.bat

# Vagy parancssorból:
cd J:\Work\www\chatbot-tanfolyam\vizsga
start.bat
```

Ez automatikusan:
- ✅ Ellenőrzi a vektor DB-t
- ✅ Feldolgozza a dokumentumot (ha szükséges)
- ✅ Elindítja az alkalmazást
- ✅ Megnyitható: http://localhost:5000

---

## 📋 Manuális Telepítés (Részletes)

### 1. Függőségek telepítése

```bash
pip install -r requirements.txt
```

### 2. API kulcs ellenőrzése

A `.env` fájl már tartalmazza az OpenAI API kulcsot. Ellenőrizd:

```bash
# .env fájl tartalma:
OPENAI_API_KEY=sk-proj-...
```

### 3. Dokumentum feldolgozása

```bash
python scripts/process_documents.py
```

⏱️ Időigény: ~2-5 perc

### 4. Alkalmazás indítása

```bash
python app.py
```

### 5. Böngésző megnyitása

```
http://localhost:5000
```

---

## 🎯 Funkciók

| Funkció | URL | Leírás |
|---------|-----|--------|
| Chat | http://localhost:5000 | Fő chat interface |
| Monitoring | http://localhost:5000/monitoring | Költség & latency metrikák |
| Feedback | http://localhost:5000/feedback-dashboard | Felhasználói visszajelzések |
| Evaluation | http://localhost:5000/evaluation-results | Evaluation eredmények |

---

## 🔧 Hibaelhárítás

### Vektor DB nincs inicializálva?
```bash
python scripts/process_documents.py
```

### Port foglalt?
Változtasd meg az `app.py` végén:
```python
app.run(debug=True, port=5001, ...)
```

### Qdrant lock hiba?
```bash
rm qdrant_storage/.lock
python app.py
```

---

## 📊 Evaluation futtatása

### Összes evaluation:
```bash
python evaluation/run_all_evaluations.py
```

### Külön:
```bash
python evaluation/rag_evaluation.py
python evaluation/prompt_evaluation.py
python evaluation/app_evaluation.py  # Alkalmazásnak futnia kell!
```

---

## 💾 Adatok helye

```
vizsga/
├── qdrant_storage/         # Vektor adatbázis
├── monitoring_data.json    # Monitoring adatok
├── feedback_data.json      # Feedback adatok
└── evaluation_results/     # Evaluation eredmények
```

---

## 🎉 Kész!

Most már használhatod a teljes RAG rendszert:
- ✅ Chat funkcionalitás
- ✅ Streaming válaszok
- ✅ Dokumentum feltöltés
- ✅ Feedback gyűjtés
- ✅ Advanced reranking
- ✅ Monitoring & Analytics
- ✅ 3-szintű evaluation

**Élvezd a használatot!** 🚀
