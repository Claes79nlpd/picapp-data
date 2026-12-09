# picapp-data

Öppen platsdata för PICapp: mataffärer, apotek, skolor, förskolor, sjukhus, vårdcentraler, äldreboenden, polis, brand, ambulans, krogar, arenor, hotell, parkeringshus, laddstationer och helikopterplattor i Sverige.

- Källa: © OpenStreetMap-bidragsgivare, licens ODbL. Utdrag från Geofabrik.
- Uppdateras automatiskt den 2:a varje månad (GitHub Actions). Kan köras manuellt under Actions → "Uppdatera platsdata" → Run workflow.
- Format: `data/<kategori>.json` = `{"u": datum, "r": [[lat, lon, namn, öppettider, adress, ref, operatör], ...]}`

Repot innehåller ingen information från appen eller från polisarbete – bara öppen kartdata.
