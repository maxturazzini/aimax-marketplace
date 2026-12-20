"""Conta i numeri del wrapped. Legge soltanto: scrive il risultato a video, in JSON.
Uso: python3 conta.py <cartella del miniMe> [--anno 2026] [--fuori] [--nascita AAAA-MM-GG]
                      [--sapere CARTELLA]... [--liste FILE]... --scrivi numeri.json
     (a video stampa solo un riassunto: il file completo non serve leggerlo)
     python3 conta.py --monta <cartella del wrapped>
--fuori legge anche i log delle sessioni e LAV, che stanno fuori dalla cartella.
--sapere e --liste dicono dove stanno i fatti e le cose da fare, se non hanno i nomi soliti.
--monta crea index.html da pagina.html (che sta accanto a questo file) con dentro numeri.json e voce.json."""
import collections, datetime as dt, json, os, re, subprocess, sys

# Su Windows, fino a Python 3.14, l'output in pipe e' cp1252: la print finale si romperebbe su emoji e frecce
for _f in (sys.stdout, sys.stderr):
    try:
        _f.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

args = sys.argv[1:]
QUI = os.path.dirname(os.path.abspath(__file__))
if "--monta" in args:
    d = args[args.index("--monta") + 1]

    def apri(f):
        with open(os.path.join(d, f), encoding="utf-8-sig") as h:
            return h.read()

    dati = json.loads(apri("numeri.json"))
    dati["voce"] = json.loads(apri("voce.json"))
    for k in ("regole_testi", "fonti", "cartella", "nascita_traccia"):  # percorsi e nomi interni restano fuori
        dati.pop(k, None)
    for k in ("mestieri", "artifact"):
        (dati.get(k) or {}).pop("nomi", None)
    testo = json.dumps(dati).replace("<", "\\u003c")
    # La pagina parte sempre dal modello pulito accanto allo script; se non c'e', da index.html gia' nella cartella
    modello = os.path.join(QUI, "pagina.html")
    with open(modello if os.path.isfile(modello) else os.path.join(d, "index.html"), encoding="utf-8") as h:
        vuota = h.read()
    pagina = re.sub(r'(<script type="application/json" id="dati">).*?(</script>)',
                    lambda m: m.group(1) + "\n" + testo + "\n" + m.group(2), vuota, count=1, flags=re.S)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    print("Pagina montata:", os.path.join(d, "index.html"))
    sys.exit()
FUORI = "--fuori" in args
ANNO = int(args[args.index("--anno") + 1]) if "--anno" in args else 2026  # TODO_ADAPT: l'anno del wrapped
ROOT = os.path.realpath(args[0] if args and not args[0].startswith("--") else ".")
HOME = os.path.expanduser("~")
OGGI = dt.date.today()
CAPODANNO = dt.date(ANNO, 1, 1)
# TODO_ADAPT: cartelle mai lette. "Radioattivo"/"Radioactive" e' la cartella off-limits del Setup Generator del corso AI,MAX
SALTA = {"radioattivo", "radioactive", "node_modules", "venv", "vendor", "target", "__pycache__", "old"}
DATA = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
PUNTO = re.compile(r"^(?:[-*]|\d+[.)])\s+(.+)")


def valori(opzione):
    return [args[i + 1] for i, a in enumerate(args[:-1]) if a == opzione]


def leggi(p):
    try:
        if os.path.getsize(p) > 3000000:
            return ""
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def cammina(base, prof=99):
    base = os.path.join(ROOT, base)
    for d, sub, files in os.walk(base):
        livello = len(os.path.relpath(d, base).split(os.sep))
        sub[:] = sorted(s for s in sub if s.lower() not in SALTA and not s.startswith(".")
                        and not os.path.islink(os.path.join(d, s)) and livello < prof)
        for f in sorted(files):
            if not f.startswith("."):
                yield os.path.join(d, f)


def git(*a):
    try:
        r = subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def date_in(t):
    out = []
    for a, m, g in DATA.findall(t):
        try:
            out.append(dt.date(int(a), int(m), int(g)))
        except ValueError:
            pass
    return out


def testa(t):
    return t[3:].split("\n---", 1)[0] if t.startswith("---") else ""


def corpo(t):
    t = t[3:].split("\n---", 1)[-1] if t.startswith("---") else t
    return re.sub(r"```.*?```", "", t, flags=re.S)


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


radice = [x for x in sorted(os.listdir(ROOT)) if x.lower() not in SALTA]
out = {"anno": ANNO, "oggi": str(OGGI), "cartella": os.path.basename(ROOT), "fonti": {}}
fonti = out["fonti"]
tracce = set()

# Git vale solo se il repository e' la cartella del miniMe
cima = git("rev-parse", "--show-toplevel").strip()
HA_GIT = bool(cima) and os.path.normcase(os.path.realpath(cima)) == os.path.normcase(ROOT)
commit = [x.split(" ", 1) for x in git("log", "--format=%as %H").splitlines()] if HA_GIT else []

# 1. Regole: ogni punto elenco di primo livello nei file di regole
cartelle_regole = [c for c in (".miniMe/rules", ".claude/rules") if os.path.isdir(os.path.join(ROOT, c))]
file_regole = [os.path.join(ROOT, c, f) for c in cartelle_regole
               for f in sorted(os.listdir(os.path.join(ROOT, c))) if f.endswith(".md")]
istruzioni = [os.path.join(ROOT, f) for f in ("CLAUDE.md", "AGENTS.md", ".claude/CLAUDE.md")
              if os.path.isfile(os.path.join(ROOT, f))]
DA_ISTRUZIONI = not file_regole
if DA_ISTRUZIONI:
    file_regole = istruzioni
# Senza cartella di regole si legge il file di istruzioni, dove non ogni punto elenco e' una regola: la mappa delle
# cartelle e gli elenchi di file non contano. Valgono i punti fuori da ogni titolo o sotto un titolo da regole,
# purche' non comincino con un percorso, un nome di file o un link.
# TODO_ADAPT: le parole che rendono un titolo "da regole"
TITOLO_REGOLE = re.compile(r"regol|rule|come lavor|lavorare con|working with|stile|style|ton[oe]\b|voce|voice|"
                           r"lingua|language|sempre|always|\bmai\b|never|divie|vieta|preferenz|prefer|comportament|"
                           r"behavio|dove mettere|convenzion|convention|guideline|principi|principle|abitudin|habit", re.I)
MAPPA = re.compile(r"^(?:`|\[[^\]]*\]\(|\*\*`|[\w.~-]+[/\\]\S)")
norma = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
punti = {}
for p in file_regole:
    titoli = []
    for riga in corpo(leggi(p)).splitlines():
        t = re.match(r"^(#{1,6})\s+(.*)", riga)
        if t:
            titoli = [x for x in titoli if x[0] < len(t.group(1))] + [(len(t.group(1)), t.group(2))]
            continue
        m = PUNTO.match(riga)
        if not m or len(m.group(1)) <= 12:
            continue
        if DA_ISTRUZIONI:
            sotto = [x[1] for x in titoli if x[0] > 1] or [x[1] for x in titoli]
            if MAPPA.match(m.group(1)) or (sotto and not any(TITOLO_REGOLE.search(x) for x in sotto)):
                continue
        punti.setdefault(norma(m.group(1)), [m.group(1).strip(), rel(p)])
# Com'era alla nascita: il prompt di setup rimasto in cartella, oppure il primo commit
nascita_testo = ""
for x in radice:
    if x.lower().endswith((".md", ".txt")):
        t = leggi(os.path.join(ROOT, x))
        # TODO_ADAPT: la frase che riconosce il prompt di setup del corso, per contare le regole nuove
        if "Configura il miniMe in questa cartella" in t and "# CONTA: " not in t:
            nascita_testo, fonti["regole_nuove"] = t, "confronto con " + x
if not nascita_testo and commit:
    primo = commit[-1][1]
    for f in git("ls-tree", "-r", "--name-only", primo).splitlines():
        if f.endswith(".md") and ("rules/" in f or f.split("/")[-1] in ("CLAUDE.md", "AGENTS.md")):
            nascita_testo += "\n" + git("show", primo + ":" + f)
    if nascita_testo:
        fonti["regole_nuove"] = "confronto con il primo commit"
nuove = None
if nascita_testo:
    base = norma(nascita_testo)
    nuove = [v for k, v in punti.items() if k not in base and "da completare con" not in k]
out["regole"] = {"totale": len(punti), "file": len(file_regole),
                 "nuove": len(nuove) if nuove is not None else None}
out["regole_testi"] = [v[0][:160] for v in (nuove if nuove else list(punti.values()))][:80]
fonti["regole"] = ", ".join(cartelle_regole) or "punti sotto i titoli da regole dei file di istruzioni in radice"

# 2. Conoscenza: file e parole nella cartella dei fatti
# TODO_ADAPT: i nomi che puo' avere la cartella dei fatti. Un vault Obsidian (cartella con .obsidian) vale sempre
NOMI_SAPERE = ("knowledge", "conoscenza", "conoscenze", "memoria", "memory", "fatti", "notes", "note", "appunti",
               "wiki", "vault", "obsidian", "obsidian vault", "second brain", "secondo cervello")
if valori("--sapere"):
    sapere = [x for x in valori("--sapere") if os.path.isdir(os.path.join(ROOT, x))]
else:
    sapere = [x for x in radice if os.path.isdir(os.path.join(ROOT, x))
              and (x.lower() in NOMI_SAPERE or os.path.isdir(os.path.join(ROOT, x, ".obsidian")))]
nf = np = 0
for c in sapere:
    for p in cammina(c):
        if p.lower().endswith((".md", ".txt")) and os.path.basename(p) not in ("AGENTS.md", "CLAUDE.md"):
            t = leggi(p)
            nf += 1
            np += len(re.findall(r"\w+", corpo(t)))
            tracce.update(date_in(testa(t)))
out["conoscenza"] = {"file": nf, "parole": np}
fonti["conoscenza"] = ", ".join(sapere) or "nessuna cartella dei fatti trovata: se c'e', indicala con --sapere"

# 3. Cose fatte e cose aperte
chiuse = aperte = 0
vecchia = None
liste = []
# TODO_ADAPT: i nomi dei file con le cose da fare, cercati in radice, nella cartella dei fatti e in quella dei progetti
NOMI_LISTE = ("todo.md", "to-do.md", "done.md", "tasks.md", "task.md", "da-fare.md", "dafare.md", "cose-da-fare.md",
              "fatto.md")
FINITE = ("done.md", "fatto.md")
if valori("--liste"):
    liste = [os.path.join(ROOT, x) for x in valori("--liste") if os.path.isfile(os.path.join(ROOT, x))]
else:
    for c in [""] + sapere + [x for x in radice if x.lower() in ("projects", "progetti")]:
        for f in (sorted(os.listdir(os.path.join(ROOT, c))) if c else radice):
            if f.lower() in NOMI_LISTE:
                liste.append(os.path.join(ROOT, c, f))
for p in liste:
    anno_tit, righe = None, leggi(p).splitlines()
    quando = {}
    if HA_GIT and os.path.basename(p).lower() not in FINITE:
        ultimo = None
        for r in git("blame", "--line-porcelain", "--", rel(p)).splitlines():
            m = re.match(r"^[0-9a-f]{40} \d+ (\d+)", r)
            if m:
                ultimo = int(m.group(1))
            elif r.startswith("author-time ") and ultimo:
                quando[ultimo] = dt.date.fromtimestamp(int(r.split()[1]))
    for i, r in enumerate(righe):
        if r.startswith("#"):
            m = re.search(r"\b(20\d\d)\b", r)
            anno_tit = int(m.group(1)) if m else anno_tit
        m = re.match(r"^- \[([ xX])\]\s+(.*)", r)
        if not m:
            continue
        blocco = [r]
        for s in righe[i + 1:]:
            if s.startswith(("- [", "#")):
                break
            blocco.append(s)
        dd = date_in("\n".join(blocco))
        if m.group(1) != " ":
            a = anno_tit or (max(dd).year if dd else ANNO)
            chiuse += a == ANNO
        else:
            aperte += 1
            visto = quando.get(i + 1)
            if visto and (vecchia is None or visto < vecchia[1]):
                tit = re.search(r"\*\*(.+?)\*\*", m.group(2))
                vecchia = [(tit.group(1) if tit else m.group(2))[:90], visto]
out["fatte"] = {"chiuse": chiuse, "aperte": aperte,
                "vecchia": {"titolo": vecchia[0], "giorni": (OGGI - vecchia[1]).days} if vecchia else None}
fonti["fatte"] = ", ".join(rel(p) for p in liste) or "nessuna lista trovata: se c'e', indicala con --liste"

# 4. Mestieri: skill e agenti del miniMe
skill, agenti = {}, {}
for c in (".claude/skills", ".agents/skills", ".codex/skills"):
    d = os.path.join(ROOT, c)
    for s in (sorted(os.listdir(d)) if os.path.isdir(d) else []):
        if os.path.isfile(os.path.join(d, s, "SKILL.md")):
            skill[s] = 1
for c in (".claude/agents", ".codex/agents", ".agents/agents"):
    d = os.path.join(ROOT, c)
    for s in (sorted(os.listdir(d)) if os.path.isdir(d) else []):
        if s.endswith((".md", ".toml")) and s not in ("AGENTS.md", "CLAUDE.md", "README.md"):
            agenti[s.rsplit(".", 1)[0]] = 1
out["mestieri"] = {"skill": len(skill), "nomi": list(skill)[:60], "agenti": len(agenti)}
fonti["mestieri"] = "cartelle skills e agents del miniMe"

# 5. Artifact: pagine HTML dell'anno nelle cartelle "artifacts"
art = []
for d, sub, files in os.walk(ROOT):
    liv = 0 if d == ROOT else len(os.path.relpath(d, ROOT).split(os.sep))
    sub[:] = [s for s in sub if s.lower() not in SALTA and not s.startswith(".")
              and not os.path.islink(os.path.join(d, s)) and liv < 3]
    if os.path.basename(d).lower() != "artifacts":
        continue
    for x in sorted(os.listdir(d)):
        p = os.path.join(d, x)
        if "wrapped" in x.lower() or not (x.lower().endswith(".html") or os.path.isfile(os.path.join(p, "index.html"))):
            continue
        dd = date_in(x)
        g = dd[0] if dd else dt.date.fromtimestamp(os.path.getmtime(p))
        if g.year == ANNO:
            art.append(x)
            tracce.add(g)
    sub[:] = []
out["artifact"] = {"numero": len(art), "nomi": art[-40:]}
fonti["artifact"] = "pagine HTML nelle cartelle artifacts"

# 6. Sessioni: solo quelle aperte in questa cartella, con almeno un messaggio scritto da una persona
def dentro(cwd):
    if not cwd:
        return False
    c, r = os.path.normcase(os.path.realpath(cwd)), os.path.normcase(ROOT)
    if c == r or c.startswith(r + os.sep):
        return True
    # La cartella puo' essere stata spostata: stesso nome, in un posto che non esiste piu'
    pezzi = cwd.replace("\\", "/").split("/")
    nome = os.path.basename(ROOT)
    return nome in pezzi and not os.path.exists("/".join(pezzi[:pezzi.index(nome) + 1]))


def ora(ts):
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()


def umano(t):
    t = re.sub(r"<(\w[\w-]*)[^>]*>.*?</\1>", "", t, flags=re.S).strip()
    return bool(t) and not t.startswith(("<", "# AGENTS.md", "Caveat:", "[Request interrupted"))


def testo(c):
    if isinstance(c, str):
        return c
    return "\n".join(b.get("text", "") for b in c or [] if b.get("type") in ("text", "input_text"))


def claude():
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(HOME, ".claude"), "projects")
    for d in (sorted(os.listdir(base)) if os.path.isdir(base) else []):
        d = os.path.join(base, d)
        for f in (os.listdir(d) if os.path.isdir(d) else []):
            if not f.endswith(".jsonl"):
                continue
            mm, buona = [], True
            with open(os.path.join(d, f), encoding="utf-8", errors="replace") as h:
                for l in h:
                    if '"type":"user"' not in l and '"type": "user"' not in l:
                        continue
                    try:
                        r = json.loads(l)
                    except ValueError:
                        continue
                    if r.get("type") != "user" or r.get("isSidechain") or r.get("isMeta"):
                        continue
                    if not dentro(r.get("cwd")) or str(r.get("entrypoint") or "").startswith("sdk-"):
                        buona = False
                        break
                    o = r.get("origin")
                    if isinstance(o, dict) and o.get("kind") not in (None, "human"):
                        continue
                    if umano(testo((r.get("message") or {}).get("content"))) and r.get("timestamp"):
                        mm.append(ora(r["timestamp"]))
            if buona and mm:
                yield "Claude Code", mm


def codex():
    base = os.path.join(os.environ.get("CODEX_HOME") or os.path.join(HOME, ".codex"))
    for c in ("sessions", "archived_sessions"):
        for d, _, files in os.walk(os.path.join(base, c)):
            for f in files:
                if not f.endswith(".jsonl"):
                    continue
                mm, buona, vecchio = [], False, None
                with open(os.path.join(d, f), encoding="utf-8", errors="replace") as h:
                    for l in h:
                        try:
                            r = json.loads(l)
                        except ValueError:
                            continue
                        p = r.get("payload") or {}
                        if not p:  # formato del 2025: niente payload, la cartella sta nel primo messaggio
                            if "type" not in r and r.get("timestamp"):
                                vecchio = ora(r["timestamp"][:19] + "+00:00")
                            elif vecchio and r.get("role") == "user":
                                t = testo(r.get("content"))
                                m = re.search(r"(?:<cwd>|Current working directory: *)([^<\n]+)", t)
                                if m:
                                    buona = dentro(m.group(1).strip())
                                if buona and umano(t):
                                    mm.append(vecchio)
                        elif r.get("type") == "session_meta":
                            buona = dentro(p.get("cwd")) and not isinstance(p.get("source"), dict) \
                                and p.get("source") != "exec"
                            if not buona:
                                break
                        elif buona and p.get("type") == "message" and p.get("role") == "user" \
                                and umano(testo(p.get("content"))) and r.get("timestamp"):
                            mm.append(ora(r["timestamp"]))
                if buona and mm:
                    yield "Codex", mm


tutte = list(claude()) + list(codex()) if FUORI else []
DB = os.path.join(HOME, ".local", "share", "local-agent-viewer", "local_agent_viewer.db")  # TODO_ADAPT: archivio di LAV
lav = None
if FUORI and os.path.isfile(DB):
    try:
        import pathlib, sqlite3
        for modo in ("?mode=ro", "?mode=ro&immutable=1"):  # il secondo serve dentro le sandbox
            try:
                lav = sqlite3.connect(pathlib.Path(DB).as_uri() + modo, uri=True, timeout=20)
                lav.execute("SELECT 1 FROM interactions LIMIT 1").fetchone()
                break
            except sqlite3.OperationalError:
                if "immutable" in modo:
                    raise
        nome = os.path.basename(ROOT)
        # Le versioni di LAV non hanno tutte le stesse colonne: i filtri usano solo quelle che ci sono
        col = lambda t: {r[1] for r in lav.execute("PRAGMA table_info(%s)" % t)}
        ci, cs = col("interactions"), col("session_sources")
        filtri = [f for f, c in (("ifnull(i.parent_session_id,'')=''", "parent_session_id" in ci),
                                 ("ifnull(i.agent_id,'')=''", "agent_id" in ci),
                                 ("ifnull(ss.entrypoint,'') NOT LIKE 'sdk-%'", "entrypoint" in cs),
                                 ("instr(ifnull(ss.meta_json,''),'\"guardian\"')=0", "meta_json" in cs)) if c]
        lav.execute("""CREATE TEMP TABLE s AS SELECT i.session_id sid, i.project_id pid, i.timestamp ts, i.model model, i.cwd cwd
            FROM interactions i LEFT JOIN session_sources ss ON ss.session_id=i.session_id AND ss.project_id=i.project_id
            WHERE """ + "".join(f + " AND " for f in filtri) + """(replace(i.cwd,'\\','/') LIKE ? OR replace(i.cwd,'\\','/') LIKE ?)""",
                    ("%/" + nome, "%/" + nome + "/%"))
    except Exception as e:
        lav, fonti["lav"] = None, "LAV trovato ma non leggibile: " + str(e)[:120]


# 7. Nascita: la traccia piu' vecchia fra commit, date nelle regole, sessioni e LAV; altrimenti la cartella
prime = []
for p in file_regole + istruzioni:
    m = re.search(r"^date:\s*(\S+)", testa(leggi(p)), re.M)
    prime += date_in(m.group(1)) if m else []
    tracce.update(date_in(testa(leggi(p))))
if commit:
    prime.append(date_in(commit[-1][0])[0])
candidati = [(d, "primo commit o prima data nelle regole") for d in prime if d <= OGGI]
if tutte:
    candidati.append((min(min(m) for _, m in tutte).date(), "prima sessione nei log"))
if lav:
    x = lav.execute("SELECT min(substr(ts,1,10)) FROM s").fetchone()[0]
    candidati += [(d, "prima sessione in LAV") for d in date_in(x or "")]
s = os.stat(ROOT)
cartella = dt.date.fromtimestamp(getattr(s, "st_birthtime", s.st_ctime))
if not candidati or cartella < min(candidati)[0]:
    candidati.append((cartella, "data di creazione della cartella"))
if candidati:
    nascita, fonti["nascita"] = min(candidati)
else:
    s = os.stat(ROOT)
    nascita = dt.date.fromtimestamp(getattr(s, "st_birthtime", s.st_ctime))
    fonti["nascita"] = "data della cartella, da confermare"
traccia = {"data": str(nascita), "fonte": fonti["nascita"]}  # la traccia piu' vecchia resta, anche se la data la decide la persona
if "--nascita" in args:  # la data confermata dalla persona vince su tutte le tracce
    nascita, fonti["nascita"] = dt.date.fromisoformat(args[args.index("--nascita") + 1]), "data confermata"
out["nascita"] = str(nascita)
out["nascita_traccia"] = traccia
inizio = max(nascita, CAPODANNO)
del_anno = [date_in(c[0])[0] for c in commit]
tracce.update(del_anno)
out["commit"] = sum(d.year == ANNO for d in del_anno)


out["sessioni"] = None
if FUORI:
    retention, impostato = 30, False
    for p in (os.path.join(HOME, ".claude", "settings.json"), os.path.join(ROOT, ".claude", "settings.json"),
              os.path.join(ROOT, ".claude", "settings.local.json")):
        try:
            x = json.loads(leggi(p) or "{}").get("cleanupPeriodDays")
            if x is not None:
                retention, impostato = int(x), True
        except (ValueError, AttributeError, TypeError):
            pass
    usa_claude = any(s[0] == "Claude Code" for s in tutte)
    if tutte:
        prima = min(min(m) for _, m in tutte).date()
        completo = prima <= inizio + dt.timedelta(days=3)
        if completo:
            da = inizio
        else:
            gg = (OGGI - prima).days
            da = max(inizio, OGGI - dt.timedelta(days=min(gg, retention) if usa_claude else gg))
        coppie = [(s, [x for x in m if x.date() >= da and x.year == ANNO]) for s, m in tutte]
        coppie = [x for x in coppie if x[1]]
        msg = [m for _, m in coppie]
        piatti = [x for m in msg for x in m]
        giorni = sorted({x.date() for x in piatti})
        serie = corrente = 0
        for i, g in enumerate(giorni):
            corrente = corrente + 1 if i and (g - giorni[i - 1]).days == 1 else 1
            serie = max(serie, corrente)
        ore = [0] * 24
        for x in piatti:
            ore[x.hour] += 1
        sett = collections.Counter(x.weekday() for x in piatti)
        tracce.update(giorni)
        if piatti:
            out["sessioni"] = {
                "numero": len(msg), "messaggi": len(piatti), "giorni": (OGGI - da).days, "dal": str(da),
                "completo": completo, "giorniAttivi": len(giorni), "serie": serie, "ore": ore,
                "oraPunta": ore.index(max(ore)),
                "giornoPunta": ["luned\u00ec", "marted\u00ec", "mercoled\u00ec", "gioved\u00ec",
                                "venerd\u00ec", "sabato", "domenica"][sett.most_common(1)[0][0]],
                "strumenti": dict(collections.Counter(s for s, _ in coppie))}
    out["retention"] = {"claude_code_giorni": retention if usa_claude else None, "impostato": impostato}
    fonti["sessioni"] = "log locali di Claude Code e Codex"

# 8. LAV, se c'e': il suo archivio tiene anche le sessioni che gli strumenti hanno gia' cancellato
out["lav"] = None
if lav:
    try:
        c = lav
        c.execute("DELETE FROM s WHERE ts < ? OR ts >= ?", (str(inizio), str(ANNO + 1)))
        uno = lambda q: c.execute(q).fetchone()
        for (g,) in c.execute("SELECT DISTINCT substr(ts,1,10) FROM s").fetchall():
            tracce.update(date_in(g))
        n, dal = uno("SELECT count(DISTINCT sid), min(substr(ts,1,10)) FROM s")
        if n:
            tok = uno("SELECT sum(t.output_tokens) FROM s JOIN token_usage t ON t.session_id=s.sid AND t.project_id=s.pid")[0]
            sk = uno("""SELECT k.skill_name, count(*) FROM s JOIN skill_invocations k ON k.session_id=s.sid
                AND k.project_id=s.pid GROUP BY 1 ORDER BY 2 DESC LIMIT 1""")
            sub = uno("SELECT count(*) FROM s JOIN subagent_invocations a ON a.session_id=s.sid AND a.project_id=s.pid")[0]
            mod = uno("SELECT model, count(*) FROM s WHERE ifnull(model,'')!='' GROUP BY 1 ORDER BY 2 DESC LIMIT 1")
            pico = uno("SELECT substr(ts,1,10), count(DISTINCT sid) FROM s GROUP BY 1 ORDER BY 2 DESC LIMIT 1")
            out["lav"] = {"sessioni": n, "dal": dal, "token": tok or 0, "aiutanti": sub,
                          "skill": {"nome": sk[0], "volte": sk[1]} if sk else None,
                          "modello": mod[0] if mod else None,
                          "record": {"giorno": pico[0], "sessioni": pico[1]}}
            posti = [x[0] for x in c.execute("SELECT cwd FROM s GROUP BY 1 ORDER BY count(*) DESC LIMIT 5")]
            fonti["lav"] = "archivio locale di LAV, cartelle chiamate " + nome + ": " + ", ".join(posti)
    except Exception as e:
        fonti["lav"] = "LAV trovato ma non leggibile: " + str(e)[:120]

# 9. Date dei file: i giorni in cui nel miniMe e' cambiato qualcosa. Senza git e con i log gia' cancellati
# sono l'unica traccia dei mesi vecchi; con OneDrive e simili contano anche le modifiche fatte da altri computer
da_file = set()
for d, sub, files in os.walk(ROOT):
    sub[:] = [s for s in sub if s.lower() not in SALTA and not s.startswith(".") and "wrapped" not in s.lower()
              and not os.path.islink(os.path.join(d, s))]
    for x in files:
        if not x.startswith("."):
            try:
                da_file.add(dt.date.fromtimestamp(os.path.getmtime(os.path.join(d, x))))
            except (OSError, ValueError, OverflowError):
                pass
tracce.update(da_file)
out["tracce"] = sorted(str(d) for d in tracce if inizio <= d <= OGGI)
n_file = sum(inizio <= d <= OGGI for d in da_file)
fonti["tracce"] = "date di file, commit e sessioni"
if "--scrivi" in args:
    dest = os.path.abspath(args[args.index("--scrivi") + 1])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    S, L = out["sessioni"], out["lav"]
    vecchia_ = "; traccia piu' vecchia: %s (%s%s)" % (traccia["data"], traccia["fonte"], ", PIU' VECCHIA della data confermata"
                                                     if traccia["data"] < out["nascita"] else "") if "--nascita" in args else ""
    righe = ["nascita: %s (%s)%s" % (out["nascita"], fonti["nascita"], vecchia_),
             "regole: %s, nuove %s (%s)" % (out["regole"]["totale"], out["regole"]["nuove"], fonti["regole"]),
             "conoscenza: %s parole in %s file (%s)" % (out["conoscenza"]["parole"], out["conoscenza"]["file"], fonti["conoscenza"]),
             "fatte: %s chiuse, %s aperte (%s)" % (out["fatte"]["chiuse"], out["fatte"]["aperte"], fonti["fatte"]),
             "cosa ferma da piu' tempo: %s" % json.dumps(out["fatte"]["vecchia"], ensure_ascii=False),
             "skill: %s, agenti: %s" % (out["mestieri"]["skill"], out["mestieri"]["agenti"]),
             "artifact: %s" % out["artifact"]["numero"], "commit: %s" % out["commit"],
             "giorni con tracce: %s (%s con qualche file cambiato)" % (len(out["tracce"]), n_file)]
    if FUORI:
        righe.append("sessioni: " + ("nessuna" if not S else "%s dal %s (%s), periodo completo: %s" % (
            S["numero"], S["dal"], ", ".join("%s %s" % x for x in S["strumenti"].items()), S["completo"])))
        righe.append("log di Claude Code tenuti per %s giorni (%s)" % (retention, "cleanupPeriodDays impostato" if impostato
                                                                       else "cleanupPeriodDays non impostato, vale 30"))
        righe.append("LAV: " + (fonti.get("lav", "non trovato") if not L else "%s sessioni dal %s%s" % (
            L["sessioni"], L["dal"], "; skill piu' usata: %s (%s volte)" % (L["skill"]["nome"], L["skill"]["volte"]) if L["skill"] else "")))
    righe += ["", "Per la voce, regole:"] + ["- " + x[:120] for x in out["regole_testi"][:30]]
    righe += ["Skill: " + ", ".join(out["mestieri"]["nomi"][:25]), "Artifact: " + ", ".join(out["artifact"]["nomi"][-15:])]
    print("\n".join(righe))
else:
    print(json.dumps(out, indent=1))
