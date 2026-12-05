# KUBO - Kodi Add-on Repository

Repository di addon per Kodi gestita da MatPc9345.

## Struttura (tree)

```text
repokubo/
├── .github/                          # (opzionale) CI / GitHub Pages
├── .gitignore                        # esclude repository.kubo.zip
├── .nojekyll                         # disabilita Jekyll su GitHub Pages
├── addons.xml                       # catalogo addons (serve a Kodi)
├── addons.xml.md5                   # checksum del catalogo
├── index.html                       # index della root (vista browser / Kodi)
├── build_indexes.py                 # genera gli index.html (opzionale)
├── repository.kubo/                 # cartella del repository add-on
│   ├── addon.xml
│   └── index.html
├── repository.kubo-0.1.0.zip       # installazione repository (da mantenere uno solo)
└── service.addon.example/           # (da creare) prima cartella di addon
     ├── service.addon.example-0.1.0.zip
     └── ...
```

Il percorso che Kodi deve usare come sorgente è:

`https://matpc9345.github.io/repokubo/`

In particolare Kodi scarica:
- `addons.xml` (catalogo)
- `addons.xml.md5` (checksum)
- e, per ogni addon, `<id>/<id>-<version>.zip` dentro `datadir`

## GitHub Pages

Il sito è pubblicato su `https://matpc9345.github.io/repokubo/`.
Per funzionare deve esistere un `index.html` a livello di root della branch pubblicata.
GitHub Pages serve i file già commitati; non serve build né action se la repo è già pubblicata.

## Aggiungere un addon

1. Crea la cartella `<addon.id>/` alla radice.
2. Ci metti il sorgente dell'addon (con il suo `addon.xml`).
3. Compatti in `<addon.id>-<version>.zip` dentro quella stessa cartella.
4. Aggiorna `addons.xml` (e `addons.xml.md5`).
5. Pusha: GitHub Pages ri pubblica.

## Installazione in Kodi

- Usa File manager → `https://matpc9345.github.io/repokubo/`
- Oppure installa prima il repo zip (se disponibile) e después configura la sorgente repository.

## Note

- La repository ha un solo file zip di installazione: `repository.kubo-0.1.0.zip`.
- `repository.kubo.zip` è stato rimosso perché duplicato.
