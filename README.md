# paperaudit — a reviewer that shows its work

AI Robotix Hackathon 2026 · *Build an AI system that reviews scientific papers and traces every finding back to its evidence.*

**Video (3:03):** https://youtu.be/fSwqLKiml1g · **Install and run in 60 s:** https://youtu.be/__eTl93EyYQ · **Use the app, no terminal (1:01):** https://youtu.be/kt1QvDdG2Nw · **Kaggle writeup:** https://www.kaggle.com/competitions/ai-robotix-hackathon/writeups/paperaudit-a-paper-reviewer-that-shows-its-eviden

`paperaudit` reads each paper of a collection together with its data, supplements and code, checks the main
claims against that evidence, **recomputes numbers from the data**, and writes one review dossier per paper plus a
collection summary. Every finding carries the exact place it comes from: paper, page, section, sentence id,
table or figure — or data file, sheet, row and column — or code file and line. A quote that is not literally in the
paper is never shown, and a number is never called "reproduced" unless the cell that holds it is named.

```
collection/                                  out/
  01_paper/  paper.pdf                         01_paper/dossier.md   (+ dossier.json)
             data/*.csv|xlsx|xls     ──►       02_paper/dossier.md
             supplements/*.pdf                 ...
             code/*.py|R  README.md            collection_summary.md (+ .json)
  02_paper/ ...                                run_details.json      (models, time, tokens, cost)
```

| Required for the hackathon | Where |
|---|---|
| Code and setup instructions | this README: [Check it in 90 seconds](#check-it-in-90-seconds), [Run](#run-one-command) |
| Project document: how the system works | [WRITEUP.md](WRITEUP.md) and [How it works](#how-it-works) |
| One documented failure | [One documented failure](#one-documented-failure) |
| Run details: models, time and cost per paper | [Run details](#run-details), and `run_details.json` of every run |
| Credits for reused code, models and data | [Credits](#credits) |
| Example output on the starter collection | [`examples/starter_collection_claude/`](examples/starter_collection_claude/) |
| Example output on 10 new papers from 10 fields, with R / Python / MATLAB / Stata code | [`examples/ten_new_papers_claude/`](examples/ten_new_papers_claude/) |

## App (no terminal needed)

Download the repository (**Code → Download ZIP** on GitHub, then unzip) and double-click **`start.bat`** on Windows or
**`start.command`** on macOS. The first time it installs itself (about a minute; it needs Python 3.10+), then a page
opens in your browser. Drop a paper (a PDF, or its folder with the data), choose the **free check** (rules only, no
key) or the **deeper check with Claude** (about $0.30 a paper; paste an Anthropic API key), and press **Check**. Each
paper gets one plain answer and two parts (do the numbers add up; how was the study done), what matters most in plain
English or Spanish, and every claim with its reason; **Where it says it** opens the real PDF page with the sentence or
table row highlighted. Past checks stay in **Previous checks**; the technical dossier and a zip of all files are one
click away. Video: https://youtu.be/kt1QvDdG2Nw. It is the same `review.py`, run on your computer (`app.py`, Python
standard library only, bound to 127.0.0.1); the key stays in memory and is never written to disk.

Prefer the terminal? Everything the app does is also two commands: see **Install** and **Run** below.

## Install (one command)

You need **git** and **Python 3.10+** (results were measured with 3.12). The setup script makes its own `.venv`,
installs everything in `requirements.txt` and runs the self-test; it is safe to run again.

```bash
git clone -c core.longpaths=true https://github.com/Lemango-hue/paperaudit && cd paperaudit
bash setup.sh                                         # macOS / Linux
powershell -ExecutionPolicy Bypass -File setup.ps1    # Windows
```

It ends with `SELFTEST PASS` and the two commands to use next. Claude is used when `ANTHROPIC_API_KEY` is set
(nothing else to configure); without it, reviews run with rules only, at no cost. Watch it done in one minute:
https://youtu.be/__eTl93EyYQ

## Check it in 90 seconds

No API key, no GPU, no model: three commands on the hackathon's starter collection (download it from the
competition into `kaggle_data/AI_Robotix_Hackathon_Papers`; it is not redistributed here).

```bash
git clone -c core.longpaths=true https://github.com/Lemango-hue/paperaudit && cd paperaudit
pip install -r requirements.txt
python review.py kaggle_data/AI_Robotix_Hackathon_Papers --out out/ --llm none
#   done in ~1.5 min -> out/ (5 dossiers, collection_summary.md, run_details.json); cost $0
python out/03_Strittmatter_1993_APOE_Alzheimers/reproduction/reproduce_02.py
#   Z implied by the two estimates: 5.07   ...   Z reported in the paper: 2.44
python verify_citations.py out/ kaggle_data/AI_Robotix_Hackathon_Papers
#   TOTAL: 361 of 361 citations confirmed
```

The first gives every claim of every paper a status with the evidence it rests on. The second is the error the
review found in a 1993 abstract: 0.50 ± 0.06 vs 0.16 ± 0.03 cannot give Z = 2.44 — they give 5.07, and the ± values
are exactly the binomial standard errors of 60 and 182 chromosomes, so the stated difference holds and the paper
understates it. The third re-opens every quote and data cell of the dossiers in the source files, without the
pipeline that wrote them, and lists any it cannot confirm.

## Run (one command)

```bash
pip install -r requirements.txt
python review.py <collection_dir> --out out/                 # auto: Claude if ANTHROPIC_API_KEY is set, else a local
                                                             # Ollama model if installed, else rules
python review.py <collection_dir> --out out/ --llm anthropic # Claude: Haiku 5.5 does the work, Sonnet 5.5 second opinion, Opus 5.5 referees
python review.py <collection_dir> --out out/ --llm ollama    # a local model through Ollama (no API cost)
python review.py <collection_dir> --out out/ --llm none      # rules only: no model, under a minute for 5 papers
python review.py <collection_dir> --out out/ --no-fetch      # never download what a paper cites (offline runs)
python review.py --selftest                                  # builds a 2-paper collection, reviews it, checks the output
python verify_citations.py out/ <collection_dir>             # re-opens every citation of finished dossiers
```

**API key and model.** The key is read from the environment variable `ANTHROPIC_API_KEY`, never from a file;
three Claude models share the work: **Claude Haiku 5.5** (`claude-haiku-5-5`) does every step; **Claude Sonnet
5.5** (`claude-sonnet-5-5`) gives a second opinion on every claim Haiku finds backed only in part or not at all, and
compares the authors' code with the methods; **Claude Opus 5.5** (`claude-opus-5-5`) is the referee — it checks every
claim marked CONTRADICTED and reads the figures — and writes the expert assessment (Sonnet if Opus declines a paper).
Nothing else needs configuring. `--model` changes the main model; `PAPERAUDIT_REFEREE` the referee and
`PAPERAUDIT_SECOND` the second opinion (`none` to switch either off). Why: Haiku alone caught as many planted errors as Opus alone but made a few false
accusations; with Opus checking only those, there were none, at about 1/19 of the cost of Opus alone (see Results).

`<collection_dir>` holds one folder per paper (the layout of the hackathon's starter collection); a folder of bare
PDFs, a single paper's folder, or a collection wrapped in an extra folder also work, and `data/`, `supplements/`,
`out/` and the like are never taken for papers. Every folder that holds a paper file gets a dossier. `python -m
pytest -q` runs the 146 tests, including the whole Claude path end to end with a stand-in client (refusals, a prompt
too long, a 400 on an unsupported setting, the circuit breaker), so it runs without an API key.

**It cannot fail to deliver.** The first pass is always rule-based: a complete set of valid dossiers and the
collection summary exist within a minute or two. Only then does the model pass replace each dossier in turn. If the
model is missing or does not answer (no package, bad key, no server: one tiny preflight request tells), the run goes
on with rules and says so in `run_details.json`; after three consecutive model failures the model is switched off
for the rest of the run; `--time-budget <minutes>` caps the model pass, and papers it does not reach keep their
rule-based dossier. Every file is written atomically, and a paper that cannot be read still gets a dossier saying
why — and a paper whose text cannot be read (a scan with no text layer) is marked *not reviewable*, never
*Accept*. Each dossier states whether its verdicts came from the model or from rules.

## How it should be used

paperaudit is an assistant for a human reviewer, not a judge. It finds where to look and shows the proof, so a person can confirm each finding in seconds. Any verdict that matters, such as an error or a "Verified" claim someone will act on, should be confirmed by that person first. For the same reason, a claim whose own check says its wording overstates the evidence is never labeled Verified.

## How it works

```
paper.pdf ─► ingest ─► claims ─► retrieve ─► judge ─► ground ─┐
data/     ─► tables ─► facts + consistency checks ────────────┼─► per-claim verdict ─► dossier
             (redo the analysis: model-written code, sandboxed)│
supplements, README, code ─► corrections, availability, runs ─┘            collection summary
```

**1. Reading the paper (`ingest.py`).** PyMuPDF text with fonts and positions: two-column reading order, running
headers removed, tables cell by cell, captions kept whole, references parsed and linked to citation markers.
Every sentence gets a stable id (`p4.s12` = page 4, sentence 12) and a section. Journals that set the abstract
apart by font instead of a heading (Science, Nature, PNAS) are handled: the abstract is found under the author
list, and prose with no heading after it is the paper's body.

**2. Claims (`claims.py`).** The model lists the paper's own findings with the ids of the sentences that state them;
aims, background and common knowledge ("it is well known that…"), recommendations ("… are recommended"), method
descriptions with no outcome, funding lines, future work and sentences cut by a page break are dropped. Every
assertive sentence of the abstract and conclusion is audited even if the model skipped it (coverage guarantee):
those are the headline claims.

**3. Evidence in the paper (`retrieve.py`, `verify.py`).** BM25 + number matching + a section prior pick candidate
passages, following "Table 2"/"Fig. 3" references to the captions and table rows. The judge (model, or rules
without one) gives a verdict and quotes; a model-free **grounding step keeps only quotes that are literally in the
cited sentence** and downgrades a "supported" verdict that loses all its quotes. Overstatement checks flag causal
wording on observational designs and absolute wording ("proves", "always"). **A second opinion:** when the main model
(Claude Haiku 5.5) finds a claim backed only in part, or not at all, while passages were found, a stronger model
(Claude Sonnet 5.5) judges it again from the same passages, told what the first one said; "in part" must then name
the part that is missing. Any "contradicted", the first model's or the second's, still goes to the referee (Opus 5.5)
before it counts. A table row of the paper counts as evidence when its label names what the claim names and its
cells hold the claim's figures ("Female | All: 58.0 | 48.8" for "58.0% vs. 48.8%"), and a qualitative result ("unpaid
workers were more often women") is backed by the measured result next to it in the results ("58.0% vs. 48.8%").

**4. Data (`data.py`).** CSV, XLSX and XLS are read without pandas (csv, openpyxl, xlrd). Each table becomes
*facts* with their location: cells, row counts, per-category counts ("812 rows with Tumor type = Normal"), column
sums, means and medians, fractions written as `37/105`. Model-free consistency checks: a `37/105` next to its
percentage column, an estimate inside its own confidence interval, frequencies that add up to 1, a frequency that
must come from a whole number of chromosomes. Then, for each claim:
* **reproduced** — a number of the claim equals a fact whose row label *and* column name appear in the claim
  (a 70 in an unrelated column is not evidence);
* **contradicted** — another number of the same sentence is anchored in a data row, and in that row the column the
  sentence names holds a different value ("0.591 with the score" vs. the cell 0.581) → *CONTRADICTED*;
* **orphan figure** — a decimal or percentage that appears nowhere else in the paper, its supplements or its data
  → *Cannot be assessed* (an invented result has no evidence behind it).

**5. Redoing the analysis (`analysis.py`).** For claims whose numbers are not in any cell, the model sees the
table catalogue (file, sheet, columns, first rows) and writes a few lines of Python that compute the quantity. The
code passes an AST whitelist (no imports beyond math/statistics/collections/itertools/re, no file, system or
network access), runs in a separate process with a time limit, and its result is compared with the claim rounded
the way the paper writes it: *reproduced*, *differs* (reported as missing information and a question for the authors, never as a problem of the paper) or *not
computable* (said so, never guessed).

**6. Statistics redone without a model (`stats.py`), each with a script you can run.** From the paper's own text:
a test statistic against its P value; two estimates with their standard errors against the Z the paper reports;
an estimate inside its confidence interval (and, for ratios, near the interval's log mid-point); "k of n (x%)".
From the data, by column shape: cases out of at-risk per ordered group → incidence with Wilson intervals,
chi-square and the Cochran-Armitage trend test; frequency × denominator for two groups → counts and a 2×2
chi-square per category. Every recomputation is written to `out/<paper>/reproduction/reproduce_NN.py`, a
standard-library script that prints the numbers again. On the starter collection this reproduces Meigs' trend
(P < 0.001 → z = 4.48, P = 7.5 × 10⁻⁶) and Meigs' two means ± SD (P < 0.001 → Welch t = 3.37, P = 0.00086), and it
flags that Strittmatter's abstract reports **Z = 2.44 for 0.50 ± 0.06 vs 0.16 ± 0.03, which imply Z ≈ 5.1**
(`reproduce_02.py`). Each mismatch says whether it changes the conclusion ("the recomputed Z is larger than
reported: the paper understates its significance; the stated difference holds"). A test the paper ran with a model
the text does not give (alleles of related people, adjusted regressions) is called a *rough check* that points
the same way as the published result or not — never "reproduced". Two more checks: "a majority" said of a share
of 50 % or less (Parsons: "a majority of tumors (64%, 68%, and 50%)"), and a table cell "n (%)" whose percentage
does not fit the denominator its column shares (Meigs, Table 2: "17 (80.0)", where 17 is 0.8 % of 2120). Across 57
papers the text checks raised no other inconsistency.

**7. Figures given to the wrong group (`data.find_swaps`).** When a sentence gives group A the value the data hold
for group B and vice versa ("survival was 1.1 years for mutant and 3.8 for wild type" against a table that says the
opposite), both cells are cited and the claim is *CONTRADICTED*. Groups are read from the clause that holds each
figure, or from the order of "…, respectively".

**8. Method concerns (`methods.py`)**, anchored on the paper's own words and listed as questions, never as verdicts:
groups compared at different ages with no age matching or adjustment named anywhere (CancerSEEK: patients' median
age 64, controls' 55), many P values with no correction for multiple testing, thousands of cells from few
individuals with no individual-level model.

**9. The authors' code, run and read (`runcode.py`, `codecheck.py`).** The R and Python scripts the folder was
given are **run**, each in a scratch copy of the folder with a time limit (90 s a script, 4 min a paper); what a
script prints is kept beside the dossier (`out/<paper>/ran/<script>.Rout`) and read as evidence. Before running, the
CRAN packages the scripts load (`library(x)`, `x::f`) are installed once from the official CRAN mirror into
paperaudit's own library (`~/.cache/paperaudit/Rlib`, the user's R is not touched; `PAPERAUDIT_R_INSTALL=0` turns
this off). The authors' `setwd("C:/Users/them/…")`, `install.packages()` and `rm(list = ls())` are made harmless, a
file a script reads is found wherever the folder holds it, and when a script reads a file the folder lacks, the
repository the paper cites is fetched for it (9b). Scripts written to run one after another in one session (the first
makes the objects the next uses) are run together in that order. What could not run says why: the package it needs,
the file it reads and the folder lacks, the error it stopped on. Code fetched from the internet is read, never run;
MATLAB, Stata and SAS are read (their runtimes are not free software). With R not installed, R scripts are read.

What the authors' code printed is evidence: the run outputs above, the outputs stored in a Jupyter notebook (cell by
cell), an R / Stata / SAS log (`.log`, `.out`, `.Rout`, `.lst`) and a saved console session in a `.txt`. Each printed
line that holds a number becomes a row (its words as the label, each number as printed), so a claim's number found on
the line that names it is cited to the file and line — `make_figures.ipynb [cell 37 output], row 1 (Overall median
homophily)` — and re-read from the file by `citecheck` like any data cell. A printed line must name the quantity with
the claim's own words, and printed output never anchors a contradiction: it can back a number, not accuse one.

**Code against the methods.** A model (Claude Sonnet 5.5) reads the methods and results sentences, numbered, and the
code, lines numbered, and lists where they agree and where they differ: the test or model, covariates, exclusions,
thresholds, transformations, sample sizes, iterations. Each difference names the two things ("isotropic Gaussian →
independent normals with different means") and quotes one paper sentence and one code line; both quotes are found
again in their files before the point is kept, and `citecheck` re-opens them (in the HTML dossier a code citation opens
the lines around it). A difference is a question for the authors, never a verdict on a claim: supplied code may be a
later or partial version of what was run.

**9b. What the paper cites but its folder lacks (`fetch.py`).** Judging papers may come without their data. Before
the review, each paper is scanned for the repositories *it* names — in its own text or its folder's README, never in
its reference list: Zenodo, Figshare, Dryad, OSF, Harvard Dataverse and Hugging Face dataset DOIs or links, GEO and
ArrayExpress accessions, its own supplementary-file DOIs (PLOS `….s001`), direct links to data or code files, and
GitHub or GitLab links whose sentence says they hold the authors' code ("the source code is available at…", not
"using the X package"). What it cites but cannot be fetched is listed with the reason, without any request: SRA/ENA
raw reads, dbGaP, EGA and Synapse controlled access, PRIDE raw spectra, Mendeley Data, trial registrations (NCT, ISRCTN) and
"data available on request" — so a claim left CANNOT BE ASSESSED shows on the page why the data is out of reach. Data is fetched only when the folder has no data tables,
code only when it has no code. Only tables, text, code and PDF supplements are kept (40 MB a file, 80 MB and 150 s
a paper; images, raw archives and restricted records are listed as not fetched). The files go to `fetched/` in a
scratch copy of the folder, are read like supplied files, and are copied beside the dossier
(`out/<paper>/fetched/`, with `SOURCES.md`: the URL of each file and the sentence of the paper that cites it), so
every citation into them can be opened. Fetched code is read, never run. Nothing else is searched for — no reviews,
comments or corrections of the paper (rules 5(a)(ii) and 5(b)). `--no-fetch` or `PAPERAUDIT_FETCH=0` turns it off.
Measured: on the starter collection it fetches the CancerSEEK authors' repository (40 files: their R scripts and
protein workbooks) named in that folder's README; on 6 papers supplied as bare PDFs it fetched a GitHub repository
(22 code files) and a PLOS data workbook, and reported a restricted Zenodo record, a 475 MB archive and a GEO raw
TAR as not fetched, in 34 s.

**10. Dossier.** A status table first: every main claim is **VERIFIED**, **CONTRADICTED** or **CANNOT BE
ASSESSED** (the rubric's three labels), with the basis it rests on (independent passages, a data cell, statistics
recomputed, related verified claims, text only). A claim the evidence backs only in part is CANNOT BE ASSESSED as a
whole, and its line says what part was verified. A claim is VERIFIED only by evidence other than the
sentence that states it: the abstract repeated in the results, a neighbouring claim or one shared number with no
shared subject do not count. **Every claim left CANNOT BE ASSESSED says exactly why**, in the paper's terms: the
data its figures come from and where they are ("in dbGaP, controlled access: needs an approved data-access request";
"not supplied: the individual-level HESA survey data cannot be shared"), what the supplied tables lack ("the only
table has no BMI or obesity variable"), the script that could not reproduce it and why ("reads figure_1_data.csv,
which the folder does not contain"), the part no passage shows, or that it is the authors' interpretation, which no
result or table of the paper tests. Then: summary (≤150 words) · key findings of the review · numbered main claims with
where each is stated · evidence check (each claim's label with its quotes, data cells and issues) · data and code check (verified / failed / statistics redone / could not be run) · reporting
gaps (**documented problems** kept apart from **missing information** and **method concerns**: published
corrections that touch a result, unreadable files, data the README says is not included) · questions for the
authors · recommendation (*Accept / Minor / Major revision / Reject*) with a confidence level that measures how much
of the review rests on a quote or a data cell. Claims the tool could not check lower that confidence; they never
make the decision worse — a limit of the check is not a fault of the paper. What the model writes is checked
before it reaches the dossier: an issue or question that calls a figure missing when the paper states it
elsewhere, that is about the passages the tool retrieved rather than the paper, about a text-extraction variant,
about rounding, or about a correction the supplied PDF already shows, is dropped; a model recomputation that
misses is reported as the tool's miss, not as an error of the paper.

**11. Every citation re-opened (`citecheck.py`).** Before a dossier is written, each quote is looked up again in the
PDF page it cites (Unicode- and spacing-insensitive; a quote on the neighbouring page gets its page number
corrected), each table row cell by cell, each data cell read again from its file, each sum and count recomputed.
The dossier ends with "N of M citations confirmed" and lists any that could not be. Nothing is silently dropped.
On the starter collection every citation is confirmed: 361 of 361 with rules only, 405 of 405 with Claude (a table
row is checked cell by cell; a sentence whose column a figure's labels break is found piece by piece; a sentence that
starts at the foot of a page and ends at the top of the next is found across the break). The pieces of a broken
sentence must sit where a break puts them — the rest right after the beginning, or at the top of the next page when
the beginning closes its page — so two real fragments from far apart can never pass for one quote.

A claim whose data back only part of its figures ("73 fields" in the data, the "20.3 %" median only in its own
sentence) is never VERIFIED: it is CANNOT BE ASSESSED, *verified in part*, and the dossier says which figure was
backed and which was not.

**12. Collection summary (`collection.py`).** It opens with **where to look first**: the papers in the order a reader should open them, each with the one reason and its citation — a claim the paper's own evidence contradicts, a conclusion the expert finds follows only in part (its first major concern), the authors' code doing something other than the paper says, or how much was verified. Then the studies that share data — cohorts, dbGaP / Synapse / GEO accessions
and identical files, read from the papers *and* from each folder's README and documentation — with the rule that
findings resting on the same data are not independent confirmations; shared research groups; every pair of
findings from different papers on the same gene or cohort, compared for conflicts (by the model, or by opposite
directions on shared outcome words without one); and what further evidence each paper needs.

**13. Figures read from the image (`figures.py`).** With Claude, the page that holds a figure is rendered and shown
to the model with the figure's caption and the claims that rest on it; for each claim the dossier gets a *figure
check* — shows it / reads differently / does not show it — with the values read off the plot and a citation to the
page and panel ("[… · p. 3 · Figure 2B (read from the image)]"). What is read off a plot is approximate, so a reading
that differs is shown but never makes a claim CONTRADICTED on its own; a claim that only its own sentence states is
VERIFIED by its figure only when every number the claim gives is among the values read.

**13b. Every part, checked against the whole paper (`fullpaper.py`).** The verdict step sees a few retrieved
passages per claim, which leaves a claim shown pages later as "cannot be assessed" and lets a claim of several parts
pass as VERIFIED when one part is shown. Here the second-opinion model (Sonnet 5.5) reads the whole paper with its
sentence ids and splits each claim into its parts. A claim is VERIFIED only when every part is shown by another
sentence of the results or methods, a table row, a figure caption or the data; a restatement in the abstract,
introduction or discussion never counts, and a part with figures needs a sentence that holds them. Otherwise it is
verified in part and the dossier names the missing part. A part only a figure shows is then read from the figure's
image (a number counts only if it is printed there). Claims it judges are never made CONTRADICTED here.
`PAPERAUDIT_FULLPAPER=0` turns it off.

**14. The expert assessment (`senior.py`).** The checks above say what the evidence backs; a senior referee also
judges the science. The strongest model of the run (Claude Opus 5.5) reads the whole paper with every sentence
numbered, plus the results of the checks, and writes an overall assessment, whether the conclusions follow from the
evidence (yes / only in part / no), the major and minor concerns (design, confounders, controls, selection, sample
size, analyses that do not fit the data, conclusions or causal language beyond what was shown) and the strengths.
It is held to the system's rule: every point must quote words copied from one numbered sentence, and before it
reaches the dossier the quote must be found in that sentence, every number of the point must be in the paper or in
the check results, and a point about the tool instead of the paper is dropped. It never changes a status, and
`citecheck` re-opens its quotes like any other. `PAPERAUDIT_SENIOR=0` turns it off.

**15. The evidence one click away (`evidence.py`, `dossier.html`).** In the HTML dossier every citation is a link:
a sentence or quote opens the PDF page with its words marked in yellow; a data cell opens the rows around it read
again from the file, the cell marked; a column sum or a row count opens the column and the counted rows. The first
screen is the recommendation, the status counts, the citation check and the three things that matter most; the long
sections are folded.

## Results

Blind expert audit of the verdicts on 15 real papers (`bench/fullpaper`): separate Claude Opus 5.5 judges read each
paper in full and checked every VERIFIED claim, not knowing which version of the tool produced it. Before the
part-by-part check, 25 of 59 VERIFIED claims were backed in every part (the rest only in part, none wrong); with it,
49 of 57 (86 %), still none wrong (`bench/fullpaper/v4`). A second blind judging, with the figures read, gave 57 of 60 (95 %), none wrong (`bench/fullpaper/verdicts`);
judges differ, so read it as 86 to 95 %.

Blind test on 8 papers the tool had never seen (`bench/general`: epidemiology, two clinical studies, a review, a
qualitative study, astrophysics software, machine learning, a retracted paper): of the claims marked VERIFIED, 37 of
49 (76 %) were backed in every part and the rest in part, none wrong; both CONTRADICTED were real errors (the abstract
says 43 patients of one kind, the results and the table 45). A paper marked RETRACTED on its first page is now
recommended for rejection.

Planted-error tests (the errors are inserted at random, seeded; the answer key is scored automatically).

| test | detection | false alarms |
|---|---|---|
| hackathon starter papers + their data, **Claude Haiku 5.5 + Opus 5.5 referee** (default), 8 seeds × 5 papers | **98 %** (128 of 130: invented finding 40/40, overclaim 40/40, number the data contradict 9/9, figures swapped 1/1, changed number 38/40 — the two are one P value, 0.014 → 0.021, which the statistics check flags as a minor mismatch rather than a contradiction) | **0** of 460 clean claims marked CONTRADICTED |
| same, with the expert assessment on (v18), 2 seeds × 5 papers | **100 %** (33 of 33); the expert's concerns point by themselves at 17 of the 33 planted sentences | **0** of 115 |
| same, with every v20 change on (second opinion, code run, claims filter), 2 seeds × 5 papers | **100 %** (33 of 33: invented finding 10/10, overclaim 10/10, changed number 10/10, number the data contradict 2/2, figures swapped 1/1) | **0** of 114 |
| **10 new papers, 10 fields, real folders** (PLOS; 4 with the authors' R / Python / MATLAB / Stata code and data, 2 with data only, 2 PDF-only that cite Zenodo / Dryad, 2 far from biomedicine: fluid dynamics, landscape ecology), no planted errors | every CONTRADICTED checked by hand against the PDF: **all are real inconsistencies of the papers** ("none had it under control" vs "44.7 % had it under control"; logistic vs modified Poisson regression; 4.28 vs 4.27 log cfu/g); 813 of 813 citations confirmed; the authors' R scripts run (packages installed from CRAN, a cited 27 MB Zenodo archive fetched for the files they read); the code-vs-methods check finds, among others, a permutation test that shuffles the whole SNP table where the paper says female SNPs (Arner, `MAFtSDSPermutation.R` line 31) and a one-tailed P where the paper says two-tailed (Arner, `iHSAnalysis.R` line 54) | 0 found false on review |
| same papers, Claude Opus 5.5 alone, 4 seeds | 98–100 % depending on the run (65/65, 64/65) | 0 of 224 |
| same papers, Claude Haiku 5.5 alone, 4 seeds | 100 % | 5 of 232 (2 %) |
| 28 new random open-access papers (PLOS + arXiv, all fields, seed 2027), Haiku + Opus referee | **100 %** (number 16/16, invented 28/28, overclaim 24/24) | see note |
| 18 held-out open-access papers, blind, Haiku + Opus referee / Opus alone | 98 % / 100 % · 97–99 % of verdicts traced to a verbatim quote | see note |
| hackathon starter papers, rules only (no model), 12 seeds × 5 papers | 93 % | 0 of 706 |
| 18 held-out papers, blind, local 35B model / rules only | 100 % / 93 % | 5 % / 14 % |

The held-out papers were never looked at while tuning: only their totals are read (`bench/BITACORA.md` logs every
run, `bench/HACK_BITACORA.md` the starter-paper runs with their cost, `bench/VERSIONES.md` what changed between
versions). Note: on the open-access sets "false alarms" counts clean summary claims the text check could not back
(8 % with Opus); in the dossier these are CANNOT BE ASSESSED, not CONTRADICTED — the starter-paper rows count
CONTRADICTED alone.

## Run details

Measured on the 5-paper starter collection (`run_details.json` is written by every run):

| backend | model | time for the collection | model calls / tokens | cost (measured) |
|---|---|---|---|---|
| `--llm anthropic` (default when `ANTHROPIC_API_KEY` is set) | Claude Haiku 5.5 for every step, Sonnet 5.5 as second opinion and for code-vs-methods, Opus 5.5 as referee and expert | **5.8 min (347 s)**: 34 s fetching what the papers cite + 66 s rule pass + 247 s model pass, 3 papers at a time · ≈ 70 s per paper | 137 Haiku calls (445 k input · 77 k output tokens) + 33 Sonnet calls (147 k · 15 k) + 8 Opus calls (135 k · 14 k) | **$1.41** (≈ $0.28 per paper) |
| same, on 10 new papers from 10 fields (`examples/ten_new_papers_claude/`) | same | **11.7 min (702 s)**: 57 s fetching + **241 s running the authors' R and Python scripts** + 63 s rules + 340 s model · ≈ 70 s per paper | 225 Haiku calls (684 k · 137 k) + 87 Sonnet calls (538 k · 42 k) + 28 Opus calls (246 k · 36 k) | **$3.39** (≈ $0.34 per paper) |
| `--llm anthropic --model claude-opus-5-5` | Claude Opus 5.5 for every step | 8.6–9.4 min (one paper at a time) | 139 calls · 423 k input · 61 k output tokens | $2.92 (≈ $0.58 per paper) |
| `--llm none` | none (rules) | 46–68 s (Windows 11, Python 3.12, 12 CPU threads) | — | $0 |
| `--llm ollama` | a local model through Ollama (`PAPERAUDIT_MODEL`) | 16–21 min with a 35B model on this PC | — | $0 |

Costs are the API's own usage counts times $4/$20 (Opus 5.5) and $0.10/$0.50 (Haiku 5.5) per million input/output
tokens; every run writes them to `run_details.json`, with the calls and tokens of each step (`usage_by_step`) and of
the referee (`referee_usage`). Figures are read from page images only with Claude.
Software: Python 3.12, PyMuPDF, openpyxl, xlrd, requests, NumPy, SciPy, anthropic (see `requirements.txt`); optional: R 4.x (`Rscript` on PATH, or `PAPERAUDIT_RSCRIPT`) to run the authors' R scripts (tested with R 4.6.2). No GPU is needed
for `--llm none` or `--llm anthropic`. Network access is used only for the model API and for fetching what a paper
cites (public repository APIs: Zenodo, Figshare, Dryad, OSF, Harvard Dataverse, GitHub, GitLab, Hugging Face, NCBI GEO,
EBI ArrayExpress/BioStudies, doi.org).

## Credits

* **Models:** Claude Haiku 5.5, Claude Sonnet 5.5 and Claude Opus 5.5 (Anthropic API, official `anthropic` Python SDK); optional local
  models through Ollama or Hugging Face transformers (not used in the measured runs).
* **Libraries:** PyMuPDF (PDF text, positions and page images), openpyxl and xlrd (spreadsheets), requests (HTTP),
  NumPy and SciPy (statistics), pytest; optionally R and the CRAN packages a paper's own scripts load. All code in `paperaudit/` was written for this project; no third-party reviewing code is reused.
* **Data:** the hackathon's starter collection (five papers and their supplied data). The extra test papers in
  `bench/` were open-access articles from PLOS and arXiv (listed in `papers3/manifest.json`); the planted errors in
  them are ours. Fetched resources belong to their authors and repositories, under their own licences.

## One documented failure

**A recomputation that "found" an error the paper does not have.** On the starter collection, Cohen et al.
(CancerSEEK) state that the test was applied to *1005 patients* with non-metastatic cancer. Asked to redo that
number from the authors' workbook, the model wrote code that counted the distinct patients of Table S4, got
**1820**, and the first version of the system reported "recomputed 1820, the paper reports 1005" as a documented
problem.

*Why it happened.* Table S4 has 1820 rows: the 1005 cancer patients, the 812 healthy controls (`Tumor type =
Normal`) and 3 rows with no tumor type. The code never filtered out the controls. The comparison step then
matched the result against the closest number of the claim instead of the number the code was meant to reproduce.

*What changed.* The model must now name the exact number of the claim its code reproduces, and the result is
compared with that number only. A value more than 50 % away from it is reported as *the recomputation failed*
(a wrong computation is far more likely than a paper off by a factor of two), never as a problem of the paper.
The design rule behind it: a model-written recomputation can raise a question for the authors, but it never
changes a verdict on its own; a claim becomes CONTRADICTED only on evidence that can be pointed at — a quoted
passage of the paper, or a named data cell (file, row, column).

## Layout

| file | role |
|---|---|
| `review.py` | one command: collection → dossiers + collection summary + run details (`--selftest` checks itself) |
| `verify_citations.py` | re-opens every citation of finished dossiers in the source files |
| `paperaudit/ingest.py` | PDF → sentences, sections, tables, captions, references |
| `paperaudit/claims.py` | claim extraction (model, or cue-word rules) with the coverage guarantee |
| `paperaudit/retrieve.py` / `verify.py` | evidence retrieval, judge, quote grounding, overstatement checks |
| `paperaudit/data.py` | data tables → located facts, consistency checks, reproduced / contradicted / swapped numbers |
| `paperaudit/stats.py` | statistics redone without a model, with a stand-alone script for each |
| `paperaudit/analysis.py` | model-written recomputation, AST-checked and sandboxed |
| `paperaudit/methods.py` | method concerns anchored on the paper's own numbers |
| `paperaudit/citecheck.py` | citation re-check against the PDF pages and data files |
| `paperaudit/dossier.py` / `collection.py` / `html.py` | one dossier per paper, the collection summary, HTML |
| `paperaudit/llm.py` | Claude (official SDK), Ollama, OpenAI-compatible, local transformers; preflight and fallback |
| `bench/` | planted-error benchmarks and their logs (`BITACORA.md`, `HACK_BITACORA.md`, `VERSIONES.md`) |
| `paperaudit/fetch.py` | fetches the public data, code and supplements a paper cites when its folder lacks them |
| `examples/` | dossiers of the starter collection with Claude (`starter_collection_claude/`, Haiku 5.5 + Opus 5.5 referee) and rules only, and of 10 new papers with code (`ten_new_papers_claude/`) |
