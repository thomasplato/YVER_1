# K-means Clustering - Mælkeproduktion Analyse

En interaktiv web-applikation til K-means clustering analyse af mælkeproduktionsdata fra danske malkekvægsracer (RDM, Jersey, Holstein).

## 📁 Projekt Struktur

```
.
├── App_code/           # Flask web-applikation
│   ├── app.py         # Hovedapplikation
│   ├── templates/     # HTML templates
│   ├── static/        # CSS styling
│   └── data/          # Datasæt (milkman.csv)
├── Pdf/               # Dokumentation (4 PDFs)
└── tex_mappe/         # LaTeX kildefiler (backup)
```

## 📄 Dokumentation

Fire PDF-filer med komplet dokumentation og øvelser:

1. **K_means_algoritmen.pdf** - Forklaring af K-means algoritmen
2. **K_means_mælkedata.pdf** - Anvendelse på mælkedata
3. **K_means_øvelser.pdf** - Praktiske øvelser
4. **Øvelser_noter.pdf** - Lærerens noter og svar

*Note: `tex_mappe/` indeholder LaTeX kildefiler kun til backup formål.*

## 🚀 Sådan Kører Du Applikationen

### Forudsætninger

- Python 3.8 eller nyere
- pip (Python package installer)

### Installation

1. **Klon repository:**
   ```bash
   git clone https://github.com/thomasplato/YVER_1.git
   cd YVER_1/App_code
   ```

2. **Opret et virtuelt miljø (anbefalet):**
   ```bash
   python -m venv venv

   # På macOS/Linux:
   source venv/bin/activate

   # På Windows:
   venv\Scripts\activate
   ```

3. **Installer dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Kør Applikationen

1. **Start serveren:**
   ```bash
   python app.py
   ```

2. **Åbn browseren:**

   Gå til `http://localhost:5001` eller `http://0.0.0.0:5001`

3. **Brug applikationen:**
   - Applikationen starter automatisk med standard indstillinger (fatpct & lactpct, K=2)
   - Klik på de grønne knapper til højre for vejledning:
     - 📄 **Datasæt** - Information om datasættet
     - 📊 **Analyse** - Scroll til analyse resultater
     - ❓ **Hvad gør jeg?** - Bruger vejledning

## 🎯 Features

### Datasæt
- **5 numeriske features:**
  - `my` - Mælkeydelse (kg/malkning)
  - `fatpct` - Fedtprocent i mælken (%)
  - `protpct` - Proteinprocent i mælken (%)
  - `lactpct` - Laktoseprocent i mælken (%)
  - `scc` - Somatisk celletal (1000 celler/mL)

- **Racer:** RDM, Jersey, Holstein

### Funktionalitet
- ✅ Interaktiv feature-udvælgelse (2-5 features)
- ✅ K-værdi valg (2-6 klynger)
- ✅ Real-time clustering visualisering med Plotly
- ✅ Detaljeret klynge statistik inkl. race-fordeling
- ✅ Silhouette score evaluering
- ✅ Automatisk skalering af data med StandardScaler
- ✅ Performance optimering for store datasæt (>50,000 rækker)

### Visualisering
- Interactive scatter plots med Plotly
- Klynge centroids markeret med stjerner
- Hover-over detaljer for hvert datapunkt
- Multidimensionel clustering (visualiserer 2D, beregner i N-D)

## 🛠️ Teknologi Stack

- **Backend:** Flask 3.0.0
- **Data Processing:** pandas, NumPy
- **Machine Learning:** scikit-learn (K-means, StandardScaler)
- **Visualization:** Plotly 5.18.0
- **Document Processing:** PyPDF2, python-docx

## 📊 Hvordan K-means Virker

1. **Vælg features** - Mindst 2 numeriske variable
2. **Vælg K** - Antal klynger (2-6)
3. **Algoritmen:**
   - Standardiserer data (mean=0, std=1)
   - Initialiserer K tilfældige centroids
   - Iterativt:
     - Tildeler hvert punkt til nærmeste centroid
     - Genberegner centroids som gennemsnit af tildelte punkter
     - Gentager indtil konvergens
4. **Evaluering** - Silhouette score (nærmere 1.0 = bedre adskillelse)

## 📖 Eksempel Anvendelse

### Basic Usage:
```python
# Start app og åbn http://localhost:5001
# Standard: fatpct + lactpct, K=2 (automatisk)
```

### Prøv forskellige kombinationer:
- **2 features:** Simpel 2D visualisering
- **3+ features:** Multidimensionel clustering (2D projektion)
- **Forskellige K-værdier:** Find optimal klynge antal via Silhouette score

## 🔍 Tips til Analyse

- **Start simpelt:** Brug 2 features først for at forstå mønstrene
- **Sammenlign K-værdier:** Prøv K=2,3,4 og sammenlign Silhouette scores
- **Feature kombinationer:** Test forskellige feature kombinationer
- **Race-fordeling:** Tjek om klynger korrelerer med kvægracer
- **Silhouette interpretation:**
  - **0.7-1.0:** Stærk klynge struktur
  - **0.5-0.7:** Moderate klynger
  - **0.2-0.5:** Svag struktur
  - **<0.2:** Ingen klar klynge struktur

## 📝 Development Notes

### Performance Optimering
- Datasets >50,000 rækker: Sampling strategi for hurtigere clustering
- Datasets >10,000 rækker: Visualisering med sample på 8,000 punkter
- Lloyd algoritme for store datasæt, Elkan for mindre

### Data Håndtering
- Automatisk konvertering til numeriske værdier
- Missing values erstattes med feature mean
- Standard skalering før clustering

## 🤝 Bidrag

Dette projekt er udviklet til undervisningsbrug på KVUC. Feedback og forslag er velkomne!

## 📧 Kontakt

For spørgsmål eller support, kontakt repository maintainer.

## 📜 License

Educational use. Se specifik licensinformation for detaljer.

---

*Udviklet med Flask og scikit-learn til interaktiv machine learning undervisning.*
