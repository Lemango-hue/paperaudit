# paperaudit — a paper reviewer that shows its work

**Every finding points to a sentence of the paper or a cell of its data. Nothing is cited that the system did not read.**

Code: https://github.com/Lemango-hue/paperaudit

## What it does

`python review.py <collection>` reads every paper folder of a collection (PDF, data tables, supplements, code,
README) and writes one review dossier per paper plus a collection summary:

* **A status for every main claim**, in a table at the top, in the rubric's three labels: VERIFIED,
  CONTRADICTED or CANNOT BE ASSESSED, with the basis it rests on (independent passages, a data cell, statistics
  recomputed, the authors' code output, a figure read from the image). A claim backed only in part is CANNOT BE
  ASSESSED and says what part was verified; **every claim left CANNOT BE ASSESSED says exactly why** — the data it
  rests on and where they are (dbGaP, controlled access), what the supplied tables lack, the script that could not
  reproduce it and why, or that it is the authors' interpretation.
* **A first screen** with the recommendation, the counts, the citation check and the three things that matter most;
  in the HTML every citation opens the PDF page with the cited words marked, or the data cell marked.
* **Summary** of what the paper claims (≤150 words).
* **Expert assessment** by Claude Opus 5.5: does the conclusion follow, major and minor concerns, strengths — each
  point quoting the sentence of the paper it rests on.
* **Main claims**, numbered, each with the page / section / sentence where the paper states it.
* **Evidence check**: each claim's label (*Verified / Contradicted / Cannot be assessed*), with verbatim quotes
  (each one checked to be literally in the cited sentence) and the data cells that hold the claim's numbers.
* **Data and code check**: numbers reproduced from the data, consistency checks that passed or failed, analyses
  redone by model-written code (run in a sandbox), and **the authors' own R and Python scripts, run**, with what they
  printed kept as citable evidence and, for what could not run, the reason (the package, the missing file, the error).
* **Code against the methods**: where the authors' code does what the paper says and where it does something else
  ("isotropic Gaussian → independent normals with different means"), each point quoting the paper sentence and the
  code line, both found again in their files.
* **Reporting gaps**: documented problems (data that contradict the text, published corrections, overstated
  wording) kept apart from missing information (data not shared, files that could not be opened, claims with no
  evidence).
* **Questions for the authors** and a **recommendation** with a confidence level.
* **Collection summary**: **where to look first** (the papers in order, each with its one reason and citation),
  studies that share data or authors, findings of different papers on the same gene or cohort compared for
  conflicts, and the further evidence each paper needs.

## How it works

1. **Reading.** PyMuPDF with fonts and positions → sentences with stable ids (`p4.s12`), sections, tables cell by
   cell, captions, references. Science/Nature/PNAS layouts (abstract set apart by font, no section headings) are
   handled.
2. **Claims.** A model lists the paper's own findings with the ids of the sentences that state them; background,
   common knowledge, recommendations and sentences cut by a page break are not findings. Every assertive sentence of
   the abstract and conclusion is audited even if the model skipped it.
3. **Evidence.** BM25 + number matching + section prior, following "Table 2 / Fig. 3" to captions and table rows. The
   judge's quotes are kept only if they are literally in the cited sentence. When Haiku finds a claim backed only in
   part or not at all, Sonnet 5.5 judges it again from the same passages and must name the missing part; every
   "contradicted" still goes to Opus before it counts. Up to 8 figures a paper are read from the page image.
4. **Data.** CSV / XLSX / XLS become located facts (cells, category counts, sums, means, fractions such as
   37/105) and model-free checks (fraction vs. percentage, estimate inside its CI, frequencies adding up to 1).
   A number is *reproduced* only if the row and column that hold it are named in the claim; it is *contradicted*
   when another number of the same sentence anchors the data row and the named column holds a different value.
   What the authors' code already printed is read the same way: a notebook's stored outputs, an R / Stata log, a
   saved console session. A claim's number on the printed line that names it is cited to the file, cell and line
   (`make_figures.ipynb [cell 37 output], row 1`) and re-read like a data cell; printed output can back a number,
   never accuse one. The authors' R and Python scripts are run in a scratch copy (time limits; the CRAN packages they
   load installed once into paperaudit's own library; a hard-coded `setwd()` made harmless; a file they read fetched
   from the repository the paper cites when the folder lacks it), and what they print is read the same way. Fetched
   code is never run; MATLAB and Stata are read, not run.
5. **Redoing the analysis.** For numbers no cell holds, the model writes a few lines of Python over the tables;
   the code passes an AST whitelist and runs in a separate process with a time limit; the result is compared with
   the number the model says it reproduces.
6. **Judgment under uncertainty.** A figure that appears nowhere else in the paper, its supplements or its data
   makes a claim *Cannot be assessed*; claims that rest on cited prior work are *Cannot be assessed*; data the
   manifest marks as extracted from the paper itself are reported as a transcription check, not as independent
   evidence. A claim is VERIFIED only by evidence other than its own sentence (not the abstract repeated in the
   results, not a neighbouring claim, not one shared number about something else). What the tool could not check
   lowers the confidence and never worsens the recommendation; an unreadable paper is *not reviewable*, never
   *Accept*.
   The model's own words are checked too: an issue or a question for the authors is dropped when it says a figure
   or word is missing and the paper states it elsewhere, when it is about what the retrieved passages lack rather
   than the paper, about a text-extraction variant, about rounding (4.1 % as "4 %"), or calls a P "overstated"
   that the recomputation shows understated. A model recomputation that misses is the tool's miss, never
   presented as an error of the paper. A published correction whose new value the supplied PDF already shows is
   context, not a problem; one that changes a supplementary table marks the claims that rest on it.
7. **Statistics redone without a model, with a script for each.** Test statistic vs P, the Z two estimates imply,
   estimate inside its CI, k of n vs %, "a majority" said of 50 % or less, a table cell "n (%)" whose percentage
   does not fit its column, Cochran-Armitage trend and 2×2 chi-square from the data tables. Each
   recomputation is saved as `reproduction/reproduce_NN.py` next to the dossier, and says whether a mismatch
   changes the conclusion. A test whose model the paper does not give (related people, adjustment) is a *rough
   check*, never "reproduced".
8. **Figures swapped between groups** are caught against the data, citing both cells.
9. **Method concerns** anchored on the paper's own numbers (groups of different ages with no adjustment, many P
   values without correction, cells analysed as independent observations), as questions, never as verdicts.
9b. **What the paper cites but its folder lacks is fetched.** Judging papers may come without their data, so each
    paper is scanned for the repositories it names itself (text or README, never its reference list): Zenodo,
    Figshare, Dryad, OSF, Harvard Dataverse, Hugging Face, GEO and ArrayExpress accessions, its own
    supplementary-file DOIs, direct file links, and GitHub/GitLab links whose sentence says they hold the authors'
    code. Cited but unreachable sources (SRA raw reads, dbGaP/EGA/Synapse controlled access, PRIDE, trial registrations,
    "available on request") are listed with the reason, so a CANNOT BE ASSESSED says why. Data is fetched only if the folder has no data tables, code only if
    it has no code; only tables, text, code and PDF supplements are kept, within 40 MB a file and 80 MB / 150 s a
    paper. Files land in `fetched/` beside the dossier with `SOURCES.md` (URL and citing sentence), so citations
    into them open. Fetched code is read, never run; no reviews, comments or corrections are ever searched for.
    On the starter collection it fetches the CancerSEEK authors' repository (40 files) named in its README.
10. **Every citation re-opened** in the PDF or data file before the dossier is written ("N of M confirmed"), and
    `verify_citations.py` lets anyone repeat that check.
11. **An expert assessment held to the same rule.** Claude Opus 5.5 reads the whole paper (sentences numbered)
    and the check results, and writes what a senior referee would: overall assessment, whether the conclusions
    follow, major and minor concerns, strengths. Each point must quote one numbered sentence; the quote is found
    again in that sentence, every number must exist in the paper or the checks, or the point is dropped. It never
    changes a status.
12. **The evidence one click away.** In `dossier.html` every citation opens the PDF page with the cited words
    marked in yellow, or the data rows with the cited cell marked. The first screen holds the recommendation, the
    counts, the citation check and the three things that matter most.
13. **It cannot fail to deliver**: a rule-based pass writes every dossier first; the model pass then replaces them
    one by one, falls back to rules if the model does not answer, and respects a time budget.

## Results

Planted-error tests, errors inserted at random and scored automatically (details and every run in the repository):

* The default pairs two Claude models: **Haiku 5.5 does every step, Opus 5.5 referees** — it checks each claim Haiku
  would mark CONTRADICTED and reads the figures. On the starter collection and its data, 8 random seeds: **98 %** of
  130 planted errors caught (the two left are one P value changed from 0.014 to 0.021, flagged as a minor
  statistics mismatch), **0** of 460 clean claims marked CONTRADICTED.
* The same with Opus alone: 98–100 % and no false alarm, at 19 times the cost; Haiku alone: 100 % but 2 % false
  alarms. The referee keeps Haiku's price and removes its false accusations.
* 28 new random open-access papers from all fields (PLOS + arXiv), never seen before: 100 % caught.
* 18 held-out papers, blind: 98 % (Haiku + Opus referee), 100 % (Opus alone, and a local 35B model), 93 % rules only.
* Every citation re-opened in the source files before the dossier is written: all confirmed on the starter
  collection (362 of 362 with rules, 405 of 405 with Claude, the expert assessment's quotes included).
* **10 new papers from 10 fields, as real folders** (4 with the authors' R / Python / MATLAB / Stata code and data, 2 PDF-only
  citing Zenodo / Dryad, 2 far from biomedicine): 813 of 813 citations confirmed, and every CONTRADICTED checked by hand —
  all are real inconsistencies of the papers (e.g. "none had it under control" in the results vs "44.7 % had it under
  control" in the discussion; logistic regression in the abstract vs modified Poisson in the methods). The authors' R
  scripts were run; the code-vs-methods check found a permutation test that shuffles the whole SNP table where the paper
  says female SNPs, and a one-tailed P where the paper says two-tailed. $3.39, 702 s (241 s of it running the authors' code).
* Planted-error test with every change on (2 seeds × 5 papers): 100 % caught (33 of 33), 0 of 114 clean claims accused.
* Statistics redone without a model, each with a script: it finds that Strittmatter et al. (1993) report Z = 2.44
  where their own estimates (0.50 ± 0.06 vs 0.16 ± 0.03) imply Z ≈ 5.1 — the ± values are the binomial standard
  errors of 60 and 182 chromosomes, so the difference holds and the paper understates it.
* The expert assessment, run on the planted-error test (2 seeds × 5 papers): its concerns point by themselves at
  17 of the 33 planted sentences, while detection stays at 100 % with 0 false alarms; across the runs every one of
  its quotes was found again in the paper (none dropped).
* 146 tests (the Claude path also end to end with a stand-in client, fetching offline), plus the real runs above.

## Run details

* Models: Claude through the Anthropic API (`--llm anthropic`, Haiku 5.5 with Opus 5.5 as referee by default, `--model` to change),
  a local model through Ollama (`--llm ollama`, tested with a 35B model), or no model (`--llm none`).
* Starter collection (5 papers), default (Haiku 5.5 + Opus 5.5 referee and expert), measured: **347 s** (34 s
  fetching what the papers cite, 66 s rule pass, 247 s model pass with 3 papers at a time), 137 Haiku calls, 33 Sonnet
  calls and 8 Opus calls, **$1.41 in all**; the expert assessment, the second opinion and the code check each switch off (`PAPERAUDIT_SENIOR=0`, `PAPERAUDIT_SECOND=none`, `PAPERAUDIT_CODECHECK=0`) for a cheaper run (≈ $0.03 a paper with all three off). Opus alone for
  every step: 523–561 s and $2.92. Rules only: 46–68 s, $0 (Windows 11, Python 3.12, 12 CPU threads).
* **Per paper**: ≈ 70 s of wall-clock time (3 papers at a time) and ≈ $0.28–0.34 by default (≈ $0.03 with the expert, the second opinion and the code check off); ≈ $0.58 with Opus alone; ≈ 10 s and $0 with rules only.
  Key: `ANTHROPIC_API_KEY`, read from the environment. External services: the Anthropic API, and the public
  repository APIs used to fetch what a paper cites (Zenodo, Figshare, Dryad, OSF, Harvard Dataverse, GitHub,
  GitLab, Hugging Face, NCBI GEO, EBI ArrayExpress, doi.org).

## Credits

Models: Claude Haiku 5.5, Claude Sonnet 5.5 and Claude Opus 5.5 (Anthropic API, `anthropic` SDK). Libraries: PyMuPDF, openpyxl, xlrd,
requests, NumPy, pytest. Data: the hackathon's starter collection; extra test papers were open-access PLOS and
arXiv articles (planted errors are ours). All code of `paperaudit/` was written for this project. Fetched
resources belong to their authors and repositories.

## One documented failure

The first runs with Claude missed changed numbers that rules alone caught. When the model merged two abstract
sentences into one claim, it dropped "during 28 years of follow-up", so a planted "42 years" was never checked; it
also noticed some mismatches ("the abstract gives 6.95%, the table 11.58%") but wrote them as a remark and kept the
claim *supported*. Now a sentence counts as covered only if the model's claims keep every figure it gives
(otherwise it is audited as written), the data check runs on the paper's own sentence, and a different value for
the same quantity is a contradiction. Opus alone went from 96 % to 100 % on the planted errors, with no false alarm.

An earlier one:

A model-written recomputation counted all 1820 rows of CancerSEEK's Table S4 (1005 patients, 812 healthy controls,
3 unlabeled rows) and "found" 1820 where the paper says 1005. The comparison step was matching against the closest
number of the claim. Now the model must name the number it reproduces, far-off results count as a failed
recomputation, and a recomputation alone never changes a verdict.
