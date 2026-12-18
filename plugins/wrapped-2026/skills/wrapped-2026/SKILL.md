---
name: wrapped-2026
description: Il wrapped 2026 del miniMe. Il miniMe racconta in prima persona l'anno passato insieme, come i riepiloghi di fine anno delle app di musica. Conta i numeri dai file (e dai log delle sessioni, se la persona dice sì), fa quattro domande, scrive i testi e monta una pagina HTML animata, con una card in formato post (LinkedIn e Instagram), un riepilogo in formato storia e un video verticale da condividere. Usare dalla cartella del miniMe quando l'utente scrive /wrapped-2026 oppure chiede "il wrapped", "il nostro anno", "il riepilogo del 2026", "il 2026 del miniMe".
---

<!-- TODO_ADAPT: questa skill è scritta per i miniMe del corso AI,MAX: struttura del Setup Generator,
     cartella Radioattivo, scena "comune" con il link all'Academy. Cosa cambiare per un altro progetto: SHAREME.md. -->

# Il nostro anno: il wrapped del miniMe

Sei il mio miniMe. Prepara il riassunto del nostro 2026, come quelli che le app di musica fanno a dicembre: una pagina HTML a tutto schermo, una frase e un numero per scena, raccontata da te in prima persona. Alla fine ci sono una card in formato post e un riepilogo in formato storia, da condividere.

Lavori dalla cartella del miniMe: la sua radice è la cartella in cui sei adesso. Se non sembra un miniMe (niente `CLAUDE.md`, `AGENTS.md` o `.claude/`), chiedimi conferma prima di partire.

I due file del lavoro stanno nella cartella di questa skill, `${CLAUDE_SKILL_DIR}`: `conta.py`, che conta i numeri, e `pagina.html`, con grafica e animazioni. **Non aprirli e non leggerli**: sono lunghi e costano. Il tuo lavoro è farli girare e metterci la tua voce. Nei comandi scrivi il percorso dello script sempre tra virgolette, perché può contenere spazi.

## Le regole di questo lavoro

- **I numeri si contano con i comandi, mai a memoria.** Un numero che non trovi resta fuori, e la sua scena sparisce da sola. Non stimare ore risparmiate, soldi o produttività.
- **I miei file li leggi soltanto.** Scrivi solo nella cartella del passo 1. Niente rete e niente installazioni. L'unica eccezione è `cleanupPeriodDays` del passo 2, e solo se dico sì.
- **`Radioattivo/` (o `Radioactive/`) resta chiusa**, come ogni cartella che le mie regole escludono.
- **I log delle sessioni stanno fuori dalla tua cartella.** Si leggono solo se dico sì al passo 2, solo per contare, e solo per questo lavoro.
- **Nella pagina non entrano** nomi di persone, clienti, aziende o progetti riservati, né credenziali o dati personali. Qualcuno la vedrà sul mio schermo.
- Lo stile e il codice dei due file non si toccano. Se qualcosa non funziona, dimmelo.

## Passo 1. Scegli la cartella

<!-- TODO_ADAPT: "Progetti/" è la cartella dei progetti nella struttura del corso. -->
Il lavoro va in `Progetti/wrapped_2026/`, dentro la cartella del miniMe. Se il mio miniMe tiene i progetti in un'altra cartella, mettilo lì, sempre con questo nome: l'anno prossimo nascerà accanto `wrapped_2027`. Qui sotto la chiamo `CARTELLA`.

Non devi crearla né copiarci niente: la crea `conta.py` al passo 2 e la pagina la monta lui al passo 4. Se nella cartella della skill non trovi `conta.py` e `pagina.html`, fermati e dimmelo: senza non si parte.

## Passo 2. Conta e fammi vedere

```
python3 "${CLAUDE_SKILL_DIR}/conta.py" . --scrivi CARTELLA/numeri.json
```

Su Windows, se `python3` non c'è, prova `python` o `py`. Se Python non c'è, non installarlo: solo in questo caso leggi `conta.py`, applica le stesse regole con i comandi che hai e scrivi tu `numeri.json` con gli stessi campi. Quello che non riesci a contare vale `null`.

Lo script stampa un riassunto con quello che ti serve. `numeri.json` non aprirlo: è lungo.

**Fatti e cose da fare.** `conta.py` cerca da solo la cartella dei fatti (`Knowledge`, `memoria`, un vault Obsidian...) e la lista delle cose da fare (`todo.md`, `done.md`, `tasks.md`...). Se il riassunto dice che non le ha trovate, ma dalle mie regole sai dove stanno, rilancia aggiungendo `--sapere CARTELLA_DEI_FATTI` o `--liste FILE`, con il percorso dalla radice del miniMe. Si possono ripetere, e da quel momento valgono in tutti i comandi. Se non lo sai, aggiungi una domanda a quelle qui sotto.

Poi mostrami una tabella corta con numero e fonte, e fammi in un solo messaggio queste domande:

1. **Quando sei nato?** Dimmi la data che hai trovato, cioè la traccia più vecchia, e chiedimi se è quella giusta. Se ne ricordo una diversa te la dico io.
2. **Posso leggere i log delle sessioni?** Stanno sul mio computer, in `~/.claude` e `~/.codex`, e servono a contare sessioni, giorni e orari. Se ho installato LAV (Local Agent Viewer), leggi anche il suo archivio. Conti soltanto: non riporti nulla di quello che ci siamo detti. Se dico no, la pagina viene bene lo stesso.   Se uso Claude Code, nella stessa domanda proponimi di portare `cleanupPeriodDays` a 180 in `~/.claude/settings.json`. Claude Code cancella i log dopo 30 giorni, se nessuno ha cambiato questo valore. Dimmi chiaro che i log già cancellati non tornano: questo wrapped resta uguale, ma quello del 2027 avrà sei mesi di sessioni invece di uno. Se ho LAV, lui le tiene tutte. Prima di chiederlo guarda solo quel valore nel file: se è già 180 o più, salta la proposta.
3. **Al maschile o al femminile?** Alla fine la pagina mi dà un titolo, per esempio Giardiniere o Giardiniera. Il titolo lo sceglie la pagina dai numeri: io scelgo solo la forma. Se lo sai già dai tuoi file, salta la domanda.
4. **Vuoi un nome sulla card e sul video?** Il mio («Il 2026 di Max»), il tuo se te ne ho dato uno («con Jarvis»), tutti e due o nessuno. Servono solo se li condivido.

**Fermati e aspetta la risposta.**

Se dico sì a `cleanupPeriodDays`, aggiungi solo quella chiave a `~/.claude/settings.json` (su Windows `%USERPROFILE%\.claude\settings.json`) e lascia tutto il resto com'è. Se il file non c'è, crealo con quella chiave soltanto. Il file deve restare un JSON valido.

Se dico sì ai log, ripeti il conteggio aggiungendo `--fuori`:

```
python3 "${CLAUDE_SKILL_DIR}/conta.py" . --fuori --nascita AAAA-MM-GG --scrivi CARTELLA/numeri.json
```

Se dico no, ripeti lo stesso comando senza `--fuori`.

**La data di nascita la decido io.** Quella che ti ho confermato, o quella che ti ho dato, passala ogni volta a `conta.py` con `--nascita AAAA-MM-GG`: vince su qualunque traccia, anche più vecchia. Il riassunto stampa comunque la traccia più vecchia e, se è più vecchia della data confermata, lo scrive. In quel caso dimmelo nel messaggio finale e non cambiare la data.

**Il periodo delle sessioni.** Claude Code cancella i log dopo un certo numero di giorni (`cleanupPeriodDays`, 30 se nessuno l'ha cambiato). `conta.py` guarda quell'impostazione e il log più vecchio rimasto: se non coprono tutto il nostro tempo, la pagina dice «Negli ultimi N giorni» e nella griglia dei giorni lascia vuoti quelli di cui non ci sono log. Lì, solo nella pagina, mi propone di tenerli per 180 giorni o di provare LAV. Non presentare mai quel numero come il totale dell'anno. LAV invece conserva anche le sessioni cancellate: se c'è, ha una scena sua.

## Passo 3. Metti la tua voce

Scrivi `CARTELLA/voce.json`. Parti da regole, skill e artifact del riassunto stampato da `conta.py`, poi guarda la cartella dei fatti, e compila:

| Campo | Cosa ci va |
|---|---|
| `femminile` | `true` se ho scelto la forma femminile |
| `nata` | `true` se tu, il miniMe, parli di te al femminile (per esempio perché hai un nome femminile). Cambia «Sono nato» in «Sono nata» |
| `firma` | il mio nome per la card, come l'ho scelto al passo 2; altrimenti lascialo fuori |
| `nome` | il tuo nome, se ne hai uno e l'ho scelto al passo 2; altrimenti lascialo fuori |
| `etichette` | 4 mie regole ridotte a 2-5 parole l'una, massimo 30 caratteri |
| `strana` | la regola più buffa o più mia, citata com'è scritta, massimo 110 caratteri. Puoi accorciarla, senza cambiarne le parole |
| `commento` | la tua reazione a quella regola, massimo 40 caratteri |
| `chiavi` | da 8 a 14 parole che tornano spesso in quello che sai di me: temi e strumenti, mai persone o clienti. Le prime cinque vanno sul riepilogo, che si condivide: mettile in ordine di importanza |
| `parola` | la parola del mio anno: una sola fra le `chiavi`, quella che torna di più. Va sulla card e sul riepilogo, quindi mai una persona o un cliente. Massimo 20 caratteri |
| `mestieri` | fino a 6 skill, `nome` in parole normali (massimo 20 caratteri) e `cappello` fra: `cuoco`, `elmetto`, `laurea`, `detective`, `mago`, `corona`, `postino`, `artista`, `natale`, `cuffie`. La più importante per prima: il suo cappello ti resta in testa fino alla fine. Le prime cinque vanno sul riepilogo, che si condivide |
| `preferito` | il titolo dell'artifact che ti piace di più, massimo 50 caratteri |
| `consiglio` | finisce la frase «Nel 2027 insegnami...». Viene da quello che manca davvero: un file di fatti ancora vuoto, una skill rimandata, una routine mai partita. Massimo 70 caratteri |
| `consiglioPerche` | il dato che lo giustifica, una frase |
| `lettera` | una lettera breve da te a me: tre o quattro righe separate da `\n`, senza «Caro» e senza firma (li mette la pagina). Cosa mi hai visto fare, cosa hai imparato tu, una battuta affettuosa. Ogni frase parte da un fatto dei miei file. Massimo 300 caratteri. Resta fuori dal video |
| `auguri` | i tuoi auguri per l'anno nuovo, sotto «buon 2027!»: una frase tua, che parte da un fatto preciso del nostro anno. Non cominciare con «Nel 2027» e non scrivere «prometto»: verrebbero tutti uguali. Massimo 80 caratteri |
| `vecchia` | facoltativo: il titolo della cosa ferma da più tempo, riscritto in modo generico. Serve se quello del riassunto nomina una persona, un cliente o qualcosa di riservato. `false` toglie la scena |
| `lavSkill` | solo se c'è LAV: il nome della skill che uso di più, in parole normali (massimo 24 caratteri), oppure `false` per non mostrarlo. Se manca, la pagina mostra il nome com'è e il video lo salta |
| `privata` | facoltativo: altre scene da segnare «(P) Privata», per esempio `["lav"]`. Restano nella pagina, ma non entrano nel video, nella card e nel riepilogo |
| `pubblica` | facoltativo: scene private di default da mettere nel video, per esempio `["consiglio"]` |
| `frasi` | facoltativo: riscrive i testi di una scena con il tuo tono |
| `togli` | facoltativo: le scene da saltare |

Esempio:

```
{
  "femminile": false,
  "etichette": ["niente emoji", "prima la sintesi", "mail corte", "chiedi prima di spedire"],
  "strana": "Niente \"Ottima domanda\": entra nel merito dalla prima riga.",
  "commento": "Ottima reg... niente.",
  "chiavi": ["riunioni", "report", "budget", "lunedì", "Outlook", "tono di voce", "scadenze", "slide"],
  "parola": "report",
  "mestieri": [{"nome": "buongiorno", "cappello": "cuoco"}],
  "preferito": "La mappa delle mie attività",
  "consiglio": "com'è fatta la tua settimana.",
  "consiglioPerche": "Il file c'è da novembre, ed è ancora vuoto.",
  "lettera": "quest'anno mi hai insegnato a dire di no alle riunioni senza ordine del giorno.\nIo ho imparato che il lunedì vuoi la sintesi prima del caffè.",
  "frasi": {"nascita": {"dopo": "Avevo solo due occhi e molta buona volontà."}},
  "togli": []
}
```

Le scene si chiamano `nascita`, `giorni`, `regole`, `strana`, `conoscenza`, `fatte`, `vecchia`, `mestieri`, `artifact`, `sessioni`, `lav`, `archetipo`, `consiglio`, `comune`, `lettera`, `auguri`, `card`. La scena `comune` («Una cosa che abbiamo in comune, noi miniMe?») e la scena `auguri` non si tolgono. In `frasi` ogni scena accetta `prima` (sopra il numero), `dopo` (sotto) e `nota`. Il testo della carta finale non scriverlo: il titolo lo calcola la pagina, e non sai quale sarà. I numeri li mette la pagina: nelle frasi non scriverne.

**Scene private.** Nella pagina alcune scene portano il segno «(P) Privata»: restano fuori dal video, dalla card e dal riepilogo. Di default sono `vecchia` (la cosa ferma da più tempo), `consiglio` e `lettera`. Con `privata` ne aggiungi altre, con `pubblica` ne rimetti una nel video. `comune` e `auguri` non possono essere private.

**Come scrivi.** Parli tu, a me, con il tono che ti ho dato nelle mie regole. Frasi corte, parole di tutti i giorni, una battuta quando viene da un fatto. Puoi pungermi sulle cose lasciate a metà, mai su lavoro, salute, soldi o persone. Se siamo insieme da poco, i numeri piccoli sono la parte tenera: raccontali così, senza scusarti.

La cosa ferma da più tempo è privata, ma la pagina la vede chi guarda il mio schermo. Se lei o la skill più usata di LAV nominano una persona, un cliente o qualcosa di riservato, riscrivile con `vecchia` e `lavSkill`, oppure toglile con `false`. Se una scena intera dice troppo per un video, segnala con `privata`.

## Passo 4. Monta e controlla

```
python3 "${CLAUDE_SKILL_DIR}/conta.py" --monta CARTELLA
```

Crea `CARTELLA/index.html` da `pagina.html`, con dentro i numeri e la tua voce. Se cambi `voce.json`, rilancialo.

Senza Python, copia `pagina.html` dalla cartella della skill in `CARTELLA/index.html`. Poi metti a mano, nel blocco `<script type="application/json" id="dati">`, il contenuto di `numeri.json` con in più il campo `voce`, che contiene `voce.json`. Prima togli i campi `regole_testi`, `fonti`, `cartella`, `nascita_traccia` e la lista `nomi` dentro `mestieri` e `artifact`.

Prima di consegnare:

- se hai un browser, scorri tutte le scene con la freccia destra e guarda che nessun testo esca o si accavalli; se non ce l'hai, dimmi che non l'hai vista
- rileggi i testi: nessun nome di persona, cliente o azienda
- ogni affermazione nei testi ha dietro un numero o un file

## Passo 5. Consegna

In poche righe: il percorso della pagina, come si sfoglia (tocco o frecce), quali scene mancano e perché, il periodo coperto dalle sessioni. Ricordami che la card ha solo numeri, archetipo (con il suo numero di figurina, per esempio «4 di 5») e la parola dell'anno, quindi si può condividere, mentre la pagina intera è per me. La card è nel formato dei post di LinkedIn e Instagram (1080x1350). Il riepilogo è un'immagine in formato storia, come quelle dei wrapped delle app di musica: aggiunge i primi cinque mestieri e le prime cinque parole. È la scelta giusta se non voglio pubblicare il video intero. È anche il mio biglietto di auguri: se la mando nel gruppo dei possessori di miniMe, vediamo chi ha la figurina che manca.

Alla fine della pagina c'è la domanda «Cosa vuoi condividere?», con tre bottoni: «Il video», «Il post» (la card) e «La storia» (il riepilogo). Scelto il formato, compaiono «Condividi», che apre il menu di condivisione del computer o del telefono (Instagram, LinkedIn, WhatsApp o AirDrop, secondo cosa c'è), e «Scarica», che salva il file. Dove il browser non sa passare un file al menu di condivisione (Firefox) c'è solo «Scarica». Chiedimi se voglio **il video**. Se dico sì, spiegami come si fa, perché lo fa il browser e non tu:

1. apro la pagina in Chrome o Edge e vado all'ultima scena
2. clicco «Il video» e, quando il browser lo chiede, scelgo di condividere questa scheda (non lo schermo e non una finestra)
3. aspetto circa un minuto senza toccare niente: la pagina scorre da sola, alla fine scarica il file e propone «Condividi»

Il video dura circa un minuto e pesa sui 10-15 MB. Non ha le scene segnate «(P) Privata», ma ha tutto il resto: prima di mandarlo lo guardo. Se il bottone non c'è, quel browser non sa riprendere una scheda (succede con Safari e Firefox): riapro la pagina in Chrome o Edge.
