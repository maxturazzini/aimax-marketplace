# wrapped-2026

**Il 2026 raccontato dal tuo miniMe.** Come i riepiloghi di fine anno delle app di musica: il miniMe conta i numeri del vostro anno insieme, ti fa quattro domande e li racconta in prima persona in una pagina animata. Alla fine ci sono una card in formato post, un riepilogo in formato storia e un video verticale da condividere.

È per chi ha un miniMe del corso AI, MAX. Resta disponibile fino a fine 2026: l'anno prossimo arriva `wrapped-2027`.

## Installa

```bash
claude plugin marketplace add maxturazzini/aimax-marketplace
claude plugin install wrapped-2026@aimax-marketplace
```

## Usa

Apri Claude Code nella cartella del tuo miniMe e scrivi:

```
/wrapped-2026
```

Il miniMe:

1. conta i numeri dai file (regole, fatti, cose fatte, skill, artifact, commit);
2. ti mostra cosa ha trovato e ti fa quattro domande: quando è nato, se può leggere i log delle sessioni, maschile o femminile, che nomi mettere sulla card;
3. scrive i testi con la sua voce;
4. monta la pagina in `Progetti/wrapped_2026/index.html`.

La pagina si sfoglia con le frecce o col tocco. È per te: contiene dettagli che non si condividono. La card ha solo numeri, archetipo, numero della figurina e parola dell'anno, quindi si può mandare a chi vuoi. È nel formato dei post di LinkedIn e Instagram (1080x1350). Il riepilogo è un'immagine in formato storia (1080x1920) con i primi cinque mestieri, le prime cinque parole e i numeri grandi: è per chi non vuole pubblicare il video intero.

In fondo alla pagina scegli il formato: «Il video», «Il post» (la card) o «La storia» (il riepilogo). «Condividi» apre il menu di condivisione del computer o del telefono: sul telefono porta dritto a Instagram, LinkedIn o WhatsApp, sul Mac per esempio ad AirDrop verso l'iPhone. «Scarica» salva il file. Non parte niente da solo: sei tu a scegliere dove mandarlo. Firefox non sa passare un file al menu di condivisione, quindi lì c'è solo «Scarica».

## Il video

Lo fa il browser, non il miniMe:

1. apri la pagina in Chrome o Edge e vai all'ultima scena;
2. clicca «Il video» e, quando il browser lo chiede, condividi **questa scheda** (non lo schermo, non una finestra);
3. aspetta circa un minuto senza toccare niente: alla fine si scarica il video e compare «Condividi».

Le scene segnate «(P) Privata» (di default la cosa ferma da più tempo, il consiglio e la lettera) restano fuori dal video, dalla card e dal riepilogo.

Safari e Firefox non sanno riprendere una scheda: lì il bottone non c'è e restano «Il post» e «La storia».

## Cosa legge e cosa scrive

- Legge i file della cartella del miniMe. `Radioattivo/` e `Radioactive/` restano chiuse.
- I log delle sessioni (`~/.claude`, `~/.codex`) e l'archivio di LAV li legge solo se dici sì, e solo per contare.
- Scrive solo in `Progetti/wrapped_2026/`. L'unica eccezione è `cleanupPeriodDays` in `~/.claude/settings.json`, se accetti di tenere i log per 180 giorni invece di 30.
- Niente rete e niente installazioni. Serve Python 3, anche il 3.9 va bene; se manca, il miniMe conta a mano.
- Funziona anche su Windows: se `python3` non c'è, il miniMe prova `python` o `py`.

## Adottala con consapevolezza

Prima di installarla leggi [`SHAREME.md`](skills/wrapped-2026/SHAREME.md): cinque minuti. Ogni punto legato al corso AI, MAX è segnato nel codice:

```bash
grep -rn "TODO_ADAPT:" .
```

## Crediti

Idea e prima versione di Max. Auguri, lettera, figurine e parola dell'anno sono di Isa. Plugin di Ale.

## Licenza

MIT. Vedi il [`LICENSE`](../../LICENSE) del repo.
