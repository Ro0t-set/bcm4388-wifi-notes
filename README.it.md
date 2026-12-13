# Appunti sul Wi-Fi BCM4388

[English](README.md) · [Articolo completo in italiano](https://tommasopatriti.me/research/bcm4388/it/) · [English article](https://tommasopatriti.me/research/bcm4388/en/)

Cazzeggiando con **Astra 6.3 Alto** mi sono chiesto se il Wi-Fi del mio MacBook Air M4 potesse funzionare da ricevitore SDR. Io ho posto la domanda e il vincolo di lasciare intatti driver e firmware. L’IA ha eseguito gran parte dell’analisi con Ghidra, scritto gli script, confrontato le immagini, cercato le fonti e redatto i testi. Uso il nome con cui ho identificato la sessione.

**Risultato** — Abbiamo trovato un controllo binario compatibile con un’elaborazione per pacchetto. Non siamo riusciti a ottenere campioni I/Q o CSI reali.

## Da dove partire

Con Python 3.9 o successivo, senza dipendenze esterne e su qualsiasi sistema

```sh
python3 mask.py
python3 -m unittest -v
```

Per provare una maschera diversa senza toccare la radio, usa per esempio `python3 mask.py 15`. Il programma calcola quattro bit. Le etichette in MHz sono un’ipotesi.

Se hai le immagini installate su macOS

```sh
python3 inventory.py
python3 inventory.py --configs
python3 check.py
```

Per una raccolta in un’altra cartella passa `--root` a inventory.py indicando la directory che contiene le cartelle C-4388. Per un file singolo usa `python3 check.py /percorso/immagine.trx`. Il controllo specifico si ferma se l’hash è sconosciuto. Il file predefinito è guam.trx anche su Mac che usano un’altra immagine.

Confronta [i sette hash](data/images.csv) e [i conteggi delle configurazioni](data/configs.csv). Un nome file uguale in B0 e C0 non rende identiche le due immagini. Le 255 configurazioni risolte hanno solo 64 contenuti distinti. Nel C2 manca il corpo della funzione che ci permetterebbe di verificare la corrispondenza tra indici e larghezze.

Su macOS con Swift puoi eseguire `swiftc Radio.swift -o /tmp/bcm4388-radio && /tmp/bcm4388-radio 3`. Legge i dati della connessione pubblicati da CoreWLAN, senza scansioni o stampe di identificativi.

Le [note metodologiche](METHODS.md) spiegano il controllo Ghidra e i suoi limiti. Per [segnalare una correzione](https://github.com/Ro0t-set/bcm4388-wifi-notes/issues) bastano modello, build, hash, osservazione attesa e osservazione reale. Evita binari, decompilati integrali, log e identificativi di rete.
