# SHAREME.md: wrapped-2026

Companion for conscious adoption. SHAREME spec v0.1.

## 1. What this is

A year-in-review skill for a personal assistant folder (a "miniMe", from the AI, MAX course). The assistant counts what happened in 2026 from the folder's files, asks the owner four questions, writes short texts in its own voice and builds a full-screen animated HTML page. The page ends with three things to share: a PNG card in post format (1080x1350, for LinkedIn and Instagram), a story-format summary image (1080x1920) and a vertical video of the page. Italian only. Meant to live for one season: it is published in December 2026 and retired at the end of the year.

## 2. What I can do

- **Count a year from files.** `conta.py` counts rules, words in the facts folder, closed to-dos, skills, agents, HTML artifacts and git commits. Example: `/wrapped-2026` from the assistant folder prints a short table with number and source for each.
- **Count sessions, with consent.** With `--fuori` it reads Claude Code and Codex session logs and the LAV archive, and keeps only timestamps: sessions, active days, streak, favourite hour and weekday.- **Tell it in first person.** The assistant writes `voce.json`: labels for four rules, the oddest rule, a keyword cloud, the word of the year, a short letter and a New Year wish.
- **Build the page, the card and the video.** `conta.py --monta` produces `index.html`. The last scene offers three formats: "Il post" (the 1080x1350 PNG card), "La storia" (a 1080x1920 summary with the top five skills, the top five keywords and the main numbers) and "Il video" (a 720x1280 recording of the page through the browser's own tab capture). Each one can be downloaded or handed to the system share sheet.
- **Stay honest about missing data.** A number that cannot be counted is `null` and its scene disappears. When Claude Code has already deleted old logs, the page says so instead of presenting a partial count as the whole year, and suggests keeping logs for 180 days or trying LAV.
- **Keep some scenes private.** Scenes marked "(P) Privata" stay in the page but are left out of the video, the card and the summary. By default: the oldest open task, the advice and the letter.

## 3. What I do NOT do

- Does not estimate hours saved, money or productivity.
- Does not send anything anywhere on its own. The Share button opens the system share sheet (Instagram, LinkedIn, WhatsApp or AirDrop, depending on the device) and nothing leaves until the owner picks an app.
- Does not show the Share button in Firefox, which cannot hand a file to the share sheet: there the files are only downloaded.
- Does not quote conversations. Session logs are read only to count user messages and their timestamps.
- Does not install Python, browsers or packages. Without Python the assistant counts by hand and writes `numeri.json` itself.
- Does not record video in Safari or Firefox: they cannot capture a single tab, so the button is hidden there and only the card and the summary are offered.

## 4. What I do behind the scenes

- **Network calls**: none. The page contains two outbound links, opened only if clicked: `academy.aimax.it` with `utm_*` parameters, and the LAV repository on GitHub (shown only when logs were deleted and LAV is not installed).
- **Files read**: the assistant folder, its contents and the modification dates of its files (the dates light up the days grid), skipping `Radioattivo/`, `Radioactive/`, hidden folders and the usual dependency folders. With consent: `~/.claude/projects/**/*.jsonl` (or `$CLAUDE_CONFIG_DIR`), `~/.codex/sessions` and `~/.codex/archived_sessions` (or `$CODEX_HOME`), `~/.claude/settings.json` and the LAV database at `~/.local/share/local-agent-viewer/local_agent_viewer.db`, opened read-only.
- **File system writes**: `Progetti/wrapped_2026/numeri.json`, `voce.json` and `index.html` inside the assistant folder. The folder is created if missing. If the owner says yes, one key (`cleanupPeriodDays: 180`) is added to `~/.claude/settings.json`.
- **External tools**: `git` (`rev-parse`, `log`, `ls-tree`, `show`, `blame`), only when the assistant folder is itself a git repository.
- **Browser features**: `getDisplayMedia` for tab capture, `MediaRecorder`, Web Audio for the small sound effects, and a file download for the card, the summary and the video, and the Web Share API (`navigator.share` with files) for the Share button.
- **MCP servers**: none.
- **Persistent state**: only the three output files.

## 5. What is author-specific

| What | Where | Why | How to change |
|---|---|---|---|
| Folder names of the course setup | `conta.py`: `SALTA`, `NOMI_SAPERE`, `NOMI_LISTE` | Match the AI, MAX Setup Generator (`Radioattivo`, `Knowledge`, `todo.md`) | Marked `TODO_ADAPT`. Add your own names, or pass `--sapere` and `--liste` |
| Output folder `Progetti/wrapped_2026/` | `SKILL.md`, step 1 | Course convention for projects | Marked `TODO_ADAPT`. Change the path in step 1 |
| Setup prompt sentence | `conta.py`, "regole nuove" | Recognises the course setup prompt to count rules added since birth | Marked `TODO_ADAPT`. Put a sentence from your own setup prompt |
| Words that make a heading "about rules" | `conta.py`: `TITOLO_REGOLE` | Italian and English headings, used only when there is no rules folder | Marked `TODO_ADAPT` |
| The "comune" scene and the card footer | `pagina.html`: `SITO`, `LINK` | The course's own promotion, approved by the course owner | Marked `TODO_ADAPT`. Change site, link and the sentence "Siamo nati tutti dallo stesso metodo" |
| LAV archive path | `conta.py`: `DB` | Default location of Local Agent Viewer | Marked `TODO_ADAPT` |
| Log retention advice | `pagina.html`, "giorni" scene; `SKILL.md`, step 2 | Suggests 180 days and links to LAV, a tool by the course owner | Marked `TODO_ADAPT`. Change the threshold or the link |
| Year | `conta.py`: `ANNO`; skill and plugin name | One plugin per year | Marked `TODO_ADAPT`. Copy the plugin as `wrapped-2027` |
| Italian language and the word "miniMe" | `SKILL.md`, `pagina.html` | Written for Italian course participants | Translate the texts in both files |

Find every marker with `grep -rn "TODO_ADAPT:" .`

## 6. What you might do with it

- **A team year-in-review**: run it on a shared assistant folder and keep only the scenes that make sense for a team.
- **A course recap**: point `--sapere` at a notes folder and use the page as the closing slide of a workshop.
- **A different season**: the page is data-driven. Change `ANNO` and the texts and it becomes a semester or a project retrospective.
- **A teaching aid on consent**: the skill asks before reading logs and before touching a settings file, which makes it a concrete example of where an assistant should stop and ask.

## 7. Onboarding questions

- Does your assistant folder follow the course structure? If not, where are your rules, your facts and your to-do list?
- Do you use Claude Code, Codex, LAV, or none of them? Are you comfortable with the assistant reading session logs, only to count them?
- Is your folder a git repository? Without git, dates come from files and logs only.
- Which browser will you use for the video? Chrome or Edge is needed for it.
- Is the "comune" scene, which links to the AI, MAX Academy, right for your audience?

## 8. Technical prerequisites

- **Claude Code** with plugin support. The skill finds its files through `${CLAUDE_SKILL_DIR}`, tested on Claude Code 2.1.352.
- **Python 3.9 or newer**, standard library only (`sqlite3` for LAV). On Windows, `python3`, `python` or `py` all work.
- **git**: optional.
- **Browser**: any modern browser for the page. Chrome or Edge on desktop for the video.
- **Accounts and tokens**: none.

## 9. Cyber and security warnings

- **Session logs contain your conversations.** With consent, `conta.py` reads every Claude Code and Codex log file line by line. It keeps only timestamps of user messages for sessions opened in the assistant folder. Nothing else leaves the script, but the files are read in full.
- **`numeri.json` is private.** It contains rule texts, skill and artifact names, and the folders where LAV saw sessions. `--monta` strips those fields from `index.html`. Do not share the `wrapped_2026` folder.
- **The page is private.** It quotes one of your rules, your keywords and a personal letter. Share the card, the summary or the video, not the page. The summary lists the first five skill names and keywords the assistant wrote: read them before posting.
- **Check the video before sending it.** It skips the scenes marked "(P) Privata". It hides the name of the most used skill unless you set `lavSkill`. Everything else on the page is in it.
- **Tab capture**: when the browser asks, share only this tab. If you pick a screen or a window, the page stops and says why.
- **Settings change**: the only write outside the output folder is `cleanupPeriodDays` in `~/.claude/settings.json`, after an explicit yes. Keeping logs for 180 days also means keeping six months of conversations on disk.

## 10. How to adapt

1. Read sections 4 and 5.
2. Run `/wrapped-2026` once as it is, from your assistant folder. Look at the "fonte" column of the first table: it tells you which counts found nothing.
3. For each empty count, either pass `--sapere` and `--liste`, or edit `NOMI_SAPERE` and `NOMI_LISTE`.
4. `grep -rn "TODO_ADAPT:" .` and work through each marker. The ones that matter most are the "comune" scene and the output folder.
5. Rebuild with `conta.py --monta` and page through every scene with the right arrow key before sharing anything.

## 11. License and disclaimer

MIT. See the repository `LICENSE`. Keep the copyright notice (`Copyright (c) 2026 Max Turazzini`) in copies and derivatives.

Provided as is, without warranty of any kind. The counts come from heuristics on file names and formats, and can be wrong for folders that do not follow the course structure.

Issues and questions: https://github.com/maxturazzini/aimax-marketplace/issues

---

### Provenance

A prompt by Max for the AI, MAX community, with additions by Isa (wishes, letter, collectible numbering, word of the year) and fixes from field tests on macOS and simulated Windows, packaged as a plugin by Ale.

### Changelog

- v1.0.0: first release as a plugin. Files resolved from the skill folder, Windows output encoding, rules counted only under rule headings, Obsidian vaults and custom to-do lists, oldest trace kept next to the confirmed birth date, honest day grid when logs were deleted (with a 180-day suggestion and a LAV link), scenes marked "(P) Privata" left out of video and card, the oldest open task as its own private scene, LAV skill name filter, tab-only video recording, continuous audio track in Chrome's mp4 recordings, day grid lit by file modification dates, story-format summary image, post and story formats with a Share button.
