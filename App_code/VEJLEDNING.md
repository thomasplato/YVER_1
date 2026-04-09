# Vejledning til K-means Clustering Analyse af Mælkedata

## Hvad kan du lære med denne app?

Denne interaktive app hjælper dig med at forstå, hvordan **K-means clustering algoritmen** kan bruges til at opdage skjulte mønstre i mælkeproduktionsdata fra danske køer. Du kan udforske sammenhænge mellem forskellige egenskaber som mælkeydelse, fedtprocent, proteinprocent og somatiske celler.

## Sådan bruger du appen

### Trin 1: Vælg Features (Egenskaber)
Start med at vælge **mindst 2 features** fra listen:
- **Mælkeydelse**: Hvor meget mælk koen producerer per malkning
- **Fedtprocent**: Fedtindholdet i mælken 
- **Proteinprocent**: Proteinindholdet i mælken
- **Laktoseprocent**: Laktoseindholdet i mælken
- **Somatisk celletal**: Indikator for mælkekvalitet og koens sundhed

**Tip**: Start med 2 features (f.eks. mælkeydelse og fedtprocent) for at forstå grundlæggende sammenhænge, og tilføj derefter flere features for at se mere nuancerede mønstre.

### Trin 2: Vælg Antal Klynger (K)
Bestem hvor mange grupper algoritmen skal opdele dine data i (2-6 klynger). Start ofte med 3-4 klynger for at få et godt overblik.

### Trin 3: Udfør Clustering
Klik på **"Udfør Clustering"** og vent mens algoritmen analyserer dine data.

### Trin 4: Analyser Resultaterne
Efter clustering kan du:

1. **Se plottet**: Hver farve repræsenterer en klynge. Stjernerne viser klyngernes centre.

2. **Læs Klynge Statistik**: Scroll ned for at se:
   - Hvor mange køer der er i hver klynge
   - Fordelingen af koracer (RDM, Jersey, Holstein) i hver klynge
   - **Silhouette Score**: Et mål for hvor godt adskilte klyngerne er (tættere på 1.0 = bedre adskillelse)

## Hvad skal du lede efter?

- **Racemønstre**: Har forskellige koracer tendens til at gruppere sammen?
- **Produktionsgrupper**: Kan du identificere høj-, mellem- og lavproducerende køer?
- **Kvalitetsklynger**: Hvordan hænger mælkekvalitet sammen med produktion?
- **Sammenhænge**: Hvordan påvirker flere features klyngernes sammensætning?

## Eksperimenter at prøve

1. **Race-analyse**: Brug mælkeydelse + fedtprocent for at se race-specifikke mønstre
2. **Kvalitetsvurdering**: Inkluder somatisk celletal for at identificere sundhedsgrupper  
3. **Multidimensionel analyse**: Vælg 4-5 features og sammenlign med 2-feature resultater
4. **K-optimering**: Prøv forskellige K-værdier og observer Silhouette Score

K-means clustering er et kraftfuldt værktøj til at opdage naturlige grupperinger i komplekse datasæt som landbrugsdata.