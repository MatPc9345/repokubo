# SXMe Helper – integrazione con Stream4Me

## 1. Panoramica

SXMe Helper è un addon complementare a Stream4Me (S4Me) per Kodi.

Non è un addon di streaming autonomo: aggiunge funzionalità che Stream4Me non gestisce direttamente, soprattutto cronologia avanzata, liste personalizzate, ripresa della visione e passaggio automatico all'episodio successivo.

Si integra direttamente con i dati interni di S4Me, senza limitarsi a richiamarne il menu o utilizzare i suoi collegamenti.

## 2. Funzionalità principali

| Funzione | Descrizione |
|---|---|
| Continua a guardare | Elenca film e serie interrotti, mostrando l'avanzamento |
| Serie già viste | Raccoglie le serie e gli episodi visualizzati |
| Film visti | Mantiene un elenco dei film riprodotti |
| Watchlist | Permette di salvare film e serie da guardare |
| Collezioni | Crea liste personalizzate di contenuti |
| Elementi nascosti | Nasconde elementi da Continua a guardare senza cancellarli da S4Me |
| Prossimo episodio | Propone e avvia automaticamente l'episodio successivo |
| Widget | Espone percorsi stabili da utilizzare nelle skin Kodi |
| Import/export | Salva e ripristina watchlist e collezioni tramite JSON |

Le liste e le informazioni gestite da SXMe Helper vengono conservate in un database SQLite proprio, separato da quello di Stream4Me.

## 3. Integrazione con Stream4Me

SXMe Helper utilizza diversi meccanismi per comunicare con Stream4Me.

### 3.1 Accesso diretto al database S4Me

Il modulo:

`resources/lib/s4me.py`

individua automaticamente il database:

```text
special://profile/addon_data/plugin.video.s4me/db.sqlite
```

Legge le seguenti tabelle:

- `viewed`: cronologia e posizioni di visione.
- `tmdb_cache`: cache dei metadati TMDB.
- `tmdb_elenchi`: tabella prevista tra quelle leggibili.
- `player`: tabella prevista tra quelle leggibili.

L'accesso SQLite viene aperto esplicitamente in modalità di sola lettura (`mode=ro`).

Questo significa che SXMe Helper non modifica direttamente il database di Stream4Me.

### 3.2 Utilizzo della cache TMDB di S4Me

Il modulo `s4me_cache.py` analizza le risposte già memorizzate da S4Me.

Può recuperare:

- Schede dei film.
- Schede delle serie.
- Stagioni.
- Episodi.
- Risultati delle ricerche.

In questo modo può recuperare titoli, trame, locandine e informazioni sugli episodi senza dover effettuare autonomamente nuove ricerche.

### 3.3 Richiamo diretto delle funzioni di S4Me

Il modulo `resolve.py` genera indirizzi come:

```text
plugin://plugin.video.s4me/
```

Prepara anche i parametri necessari per richiedere a S4Me:

- Apertura di una serie sulle stagioni.
- Riproduzione di un film.
- Riproduzione di un episodio.

I parametri vengono codificati in Base64 e passati al plugin S4Me.

L'integrazione utilizza quindi le route interne del plugin anziché implementare un sistema di riproduzione indipendente.

### 3.4 Integrazione con il menu contestuale di Kodi

Questa configurazione permette di visualizzare il menu contestuale di SXMe Helper sugli elementi provenienti da Stream4Me.

È quindi possibile aggiungere un film o una serie alla watchlist direttamente da S4Me.

## 4. Gestione automatica dell'episodio successivo

Una delle funzionalità più interessanti è il passaggio automatico all'episodio successivo.

Il funzionamento è il seguente:

1. SXMe Helper intercetta l'avvio della riproduzione.
2. Identifica la serie, la stagione e l'episodio.
3. Cerca nella cache TMDB di S4Me l'episodio successivo.
4. Negli ultimi secondi mostra un riquadro con il conto alla rovescia.
5. Se l'utente non annulla, interrompe il player corrente.
6. Richiama Stream4Me per riprodurre l'episodio successivo.

SXMe Helper non utilizza un proprio sistema di streaming: delega la riproduzione a S4Me.

È prevista anche una protezione per evitare che il riquadro di SXMe Helper si sovrapponga a quello eventualmente già visualizzato da S4Me.

## 5. Cosa NON fa SXMe Helper

È importante distinguere le responsabilità.

SXMe Helper:

- Non sostituisce Stream4Me.
- Non effettua scraping dei siti.
- Non gestisce i server di streaming.
- Non salva la posizione di riproduzione nel database S4Me.
- Non modifica le impostazioni di S4Me.
- Non richiede che i contenuti siano inseriti nella libreria video di Kodi.

## 6. Limiti tecnici e dipendenze

### 6.1 Dipendenza dalla struttura interna di S4Me

SXMe Helper dipende dalla struttura del database di Stream4Me.

Eventuali modifiche a:

- Percorso del database.
- Nomi delle tabelle.
- Struttura dei campi.
- Formato della cache TMDB.

Potrebbero compromettere alcune funzionalità.

### 6.2 Dipendenza dai metadati TMDB

Le funzionalità dei widget e la ricostruzione degli episodi richiedono identificativi TMDB validi.

### 6.3 Assenza di un'API ufficiale dedicata

L'integrazione avviene attraverso:

- Accesso diretto al database.
- Lettura della cache.
- Richiamo delle route interne del plugin.
- Intercettazione degli eventi di Kodi.

Non viene utilizzata un'API dedicata sviluppata appositamente per la comunicazione tra i due addon.

### 6.4 Indipendenza parziale

SXMe Helper dispone di un database proprio, ma dipende da S4Me per il recupero delle informazioni e per la riproduzione dei contenuti.

## 7. Architettura generale

L'architettura può essere rappresentata nel seguente modo:

```text
+--------------------------------------+
|             STREAM4ME                |
|                                      |
|  Ricerca                             |
|  Streaming                           |
|  Player                              |
|  Cronologia                          |
|  Cache TMDB                          |
+--------------------------------------+
                  |
                  |
       Database in sola lettura
       Richiamo delle route plugin
       Eventi di riproduzione Kodi
                  |
                  |
+--------------------------------------+
|            SXME HELPER               |
|                                      |
|  Watchlist                           |
|  Collezioni                          |
|  Widget                              |
|  Cronologia avanzata                 |
|  Gestione prossimo episodio          |
|  Database SQLite indipendente        |
+--------------------------------------+
                  |
                  |
+--------------------------------------+
|             KODI / SKIN              |
|                                      |
|  Menu contestuali                    |
|  Widget                              |
|  Liste                               |
|  Interfaccia di riproduzione         |
+--------------------------------------+
```

## 8. Valutazione tecnica

SXMe Helper è sostanzialmente un'estensione esterna di Stream4Me.

La sua architettura separa le responsabilità:

- Stream4Me si occupa della ricerca, dello streaming e della riproduzione.
- SXMe Helper si occupa della gestione avanzata dei contenuti, delle liste e delle funzionalità aggiuntive.
- Kodi gestisce l'interfaccia, gli eventi e l'interazione con le skin.

### Vantaggi dell'architettura

- Non modifica direttamente il database di S4Me.
- Mantiene i propri dati in un database indipendente.
- Riutilizza la cache TMDB già disponibile.
- Riutilizza il sistema di riproduzione di S4Me.
- Può essere utilizzato attraverso widget e menu contestuali.
- Separa le funzionalità aggiuntive dal codice principale di Stream4Me.

## 9. Conclusione

SXMe Helper non è semplicemente un addon che aggiunge qualche voce al menu di Kodi.

È un companion addon di Stream4Me, dotato di un proprio database e di un'integrazione diretta con le strutture interne di S4Me.

La scelta di mantenere separati i due addon offre diversi vantaggi:

- Stream4Me può continuare a occuparsi esclusivamente delle proprie funzionalità principali.
- SXMe Helper può evolversi indipendentemente.
- Le funzionalità aggiuntive possono essere sviluppate senza modificare continuamente il codice originale di S4Me.


# Installazione

1. Copia la cartella `script.sxme.helper` in `addons/` del profilo Kodi (oppure installa lo zip).
2. Riavvia Kodi.
3. Apri **SXMe Helper** dal menu programmi o aggiungilo alla home.
4. Verifica **Impostazioni → Integrazione → Stato**.

Il servizio parte all'avvio e indicizza i metadati disponibili; non esegue polling della posizione.

## Impostazioni

Kodi mostra la descrizione di ogni voce in fondo alla finestra delle impostazioni.

**Liste**

1. **Elementi per pagina** (5–50): quanti elementi mostra ogni pagina; gli altri si raggiungono con **Pagina successiva**.
2. **Includi film**: mostra i film in Continua a guardare insieme alle serie.
3. **Raggruppa per serie**: una sola riga per serie in Continua a guardare e in Serie già viste.
4. **Ordinamento**: attività recente o titolo, per tutte le liste; con il titolo le collezioni ignorano l'ordine manuale.
5. **Avanzamento nella lista**: tempo visto, tempo rimanente, percentuale o niente accanto al titolo.

**Riproduzione**

1. **Prossimo episodio**: a fine puntata avvia la successiva della stessa serie, senza aggiungerla alla libreria di Kodi.
2. **Secondi prima della fine** (10–120): quando compare il conto alla rovescia; la puntata in corso si ferma lì e parte la successiva.

**Dati e sincronizzazione**

1. **Sincronizza da S4Me**: rilegge subito cronologia e cache TMDB e aggiorna il database locale.
2. **Manutenzione**: conteggi, elementi non più in cronologia, aggiornamento dei metadati.
3. **Ripristina elementi nascosti**: rimette tutto in Continua a guardare.
4. **Esporta liste**: tutto, sola watchlist, una collezione o tutte.
5. **Importa liste**: unisci o sostituisci, senza perdere le altre collezioni.
6. **Stato**: versione, schema del database, percorso e versione di S4Me, ultimo errore.

**Guida**

1. **Route per i widget**: le route stabili da copiare nei widget, comprese quelle delle singole collezioni.
2. **Come usare i widget**: cosa mostrano i widget, eleggibilità TMDB e ruolo di S4Me.
3. **Ripresa e cronologia**: dove stanno posizione e ripresa, aggiornamento delle liste, elementi nascosti.
4. **Watchlist e collezioni**: menu contestuale, episodio salvato come serie, export e import JSON.

**Debug**

1. **Log di debug**: scrive in kodi.log i dettagli di route, liste, riproduzione, database e sincronizzazione nel formato `sxme[modulo.funzione:riga]: messaggio`.


## Widget

Le route stabili sono descritte in [WIDGETS.md](WIDGETS.md). Un widget deve puntare alla route dell'helper, non a un dominio o a un URL S4Me salvato in precedenza.

## Menu contestuale

Su un elemento S4Me è disponibile **SXMe Helper** con:

- Aggiungi alla watchlist
- Aggiungi a una collezione

Su un episodio con serie nota si aggiunge la serie, non la singola puntata.

Gli elementi senza TMDB vengono salvati localmente ma non sono eleggibili per i widget.



# Licenza

GPL-3.0-or-later. SXMe Helper è un progetto indipendente di Quadro, non affiliato a Stream4Me, al team S4Me o a Kodi/XBMC Foundation.
