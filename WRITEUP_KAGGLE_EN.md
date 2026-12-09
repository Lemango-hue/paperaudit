TITLE:
paperaudit: a paper reviewer that shows its evidence

SUBTITLE:
Every finding points to a sentence, a data cell or a code line, and is found again in that file before the review is written.

PROJECT LINKS:

- GitHub: https://github.com/Lemango-hue/paperaudit
- Video: https://youtu.be/fSwqLKiml1g
- Install and run in 60 s: https://youtu.be/__eTl93EyYQ
- Use the app, no terminal (1:01): https://youtu.be/vUmAmYq0uBk

──────────────── BODY (paste from here) ────────────────

## What it does

`python review.py <collection>` reads every paper folder (PDF, data tables, supplements, code, README) and writes one review dossier per paper plus a collection summary. Each dossier has the sections the challenge asks for: a summary of 150 words or less, the numbered main claims, an evidence check per claim, a data and code check, reporting gaps, questions for the authors, and a recommendation with a confidence level. In the HTML version every citation is one click away: it opens the PDF page with the cited words highlighted, or the data row with the cited cell marked, or the code file at the cited line.

Every claim gets one of the three labels, always with the evidence it rests on:

- **Verified**: independent evidence backs it (another passage, a data cell, a recomputed statistic, the authors' code output, a figure read from the image).
- **Contradicted**: the evidence says otherwise, and a second model confirms it.
- **Cannot be assessed**: always with the reason and what part was checked. For example: the data are in dbGaP under controlled access, the supplied table lacks that column, the script did not run because a file is missing, or it is the authors' interpretation.

The rule that drives the design is that **nothing is cited that the system did not read**. Before the dossier is written, the program looks up every citation again in its source (the sentence on that PDF page, the cell in that row and column, the line in that code file) and drops any it cannot find. `verify_citations.py` lets anyone repeat that check without the pipeline.

## How it should be used

paperaudit is an assistant for a human reviewer, not a judge. It finds where to look and shows the proof, so a person can confirm each finding in seconds. Any verdict that matters, such as an error or a "Verified" claim someone will act on, should be confirmed by that person first. For the same reason, a claim whose own check says its wording overstates the evidence is never labeled Verified.

## How it works

1. **Reading.** PyMuPDF with fonts and positions gives sentences with stable ids (`p4.s12`), sections, tables cell by cell, captions and references.
2. **Claims.** A model lists the paper's own findings with the ids of the sentences that state them. Background, recommendations and sentences cut by a page break are left out. Every assertive sentence of the abstract and conclusion is audited even if the model skipped it.
3. **Evidence.** BM25, number matching and a section prior, following "Table 2" or "Fig. 3" to the caption and its rows. A quote is kept only if it is literally in the cited sentence.
4. **Data.** CSV, XLSX and XLS become located facts: cells, counts, sums, means and fractions such as 37/105. A number counts as *reproduced* only when the row and column that hold it are named.
5. **Statistics without a model.** It recomputes P against its test statistic, the Z that two estimates imply, whether an estimate falls inside its confidence interval, k of n against the percentage, the Cochran-Armitage trend test and the 2×2 chi-square. Each recomputation is saved as `reproduction/reproduce_NN.py` so it can be run again.
6. **The authors' code, run.** Their R and Python scripts run in a scratch copy with a time limit. CRAN packages are installed once, a hard-coded `setwd()` is made harmless, and a missing input file is fetched from the repository the paper cites. What the scripts print becomes citable evidence, and so do the outputs already stored in notebooks and logs. What cannot run is explained: the package, the missing file or the error.
7. **Code against the methods.** A model compares what the methods section says with what the code does. Each difference quotes the paper sentence and the code line, and both are found again in their files.
8. **What the paper cites but does not include is fetched**: Zenodo, Figshare, Dryad, OSF, Dataverse, GEO, ArrayExpress and GitHub, but only repositories the paper itself names. What cannot be fetched (dbGaP, EGA, "available on request") is listed with the reason.
9. **Every part, checked against the whole paper.** Sonnet 5.5 reads the whole paper with its sentence ids and splits each claim into its parts ("4.2% lower earnings" and "mostly women"). A claim is Verified only when every part is shown by another sentence of the results or methods, a table row, a figure caption or the data. A restatement in the abstract, introduction or discussion never counts, and a part with figures needs a sentence that holds them. A part only a figure shows is read from the figure's image; a number counts only if it is printed there. Otherwise the claim is verified in part and the dossier names the missing part. Every sentence it cites is checked like any other citation.
10. **An expert assessment held to the same rule.** Claude Opus 5.5 reads the whole paper and writes a senior referee's assessment. Every point must quote a numbered sentence, and a point without a quote is dropped.
11. **It always delivers.** A rule-based pass writes every dossier first, and the model pass replaces them one by one. If a model does not answer, the rule-based version stays.

## Design choices

- **Three models, each where it pays off.** Haiku 5.5 does every step. Sonnet 5.5 gives a second opinion when Haiku sees partial or no support. Opus 5.5 referees every "Contradicted" before it counts.
  - Haiku alone: catches 100% of the errors but falsely accuses 2% of clean claims.
  - Opus alone: no false accusations, but 19 times the cost.
  - Opus as referee: Haiku's price without its false accusations.
- **"Cannot be assessed" rather than a guess.** A claim is Verified only by evidence other than its own sentence: the abstract repeated in the results does not count, nor does a shared number about something else. Of 220 claims in 15 real papers, 79 were verified, 4 contradicted (all four are real errors in the papers) and 137 could not be assessed, each with its reason.
- **What the tool could not check** lowers the confidence, but never worsens the recommendation.

## Results

- **Blind expert audit of the verdicts on 15 real papers:** separate Claude Opus 5.5 judges read each paper in full and checked every Verified claim without knowing which version of the tool produced it.
  - Before the part-by-part check, 25 of 59 Verified claims were backed in every part; the rest only in part, none wrong.
  - With it, 49 of 57 (86%), still none wrong. A second blind judging, with the figures read, gave 57 of 60 (95%), none wrong: judges differ, so read it as 86 to 95%.
- **Blind test on 8 papers the tool had never seen** (an epidemiology case-control study, two clinical studies, a review, a qualitative policy study, an astrophysics software paper, a machine-learning paper and a retracted paper):
  - of the claims marked Verified, 37 of 49 (76%) were backed in every part and the rest in part; none wrong. On unseen papers this is the honest figure.
  - both claims marked Contradicted were real errors: the abstract says 43 patients of one kind, the results and the table say 45.
  - the retracted paper was not flagged at first; now a paper marked RETRACTED on its first page is recommended for rejection, and the dossier says why.
- **Randomly planted errors**, scored automatically:
  - with every check on: 33 of 33 caught (100%), and 0 of 114 clean claims accused;
  - 8 seeds on the starter collection: 98% of 130 errors caught, and 0 of 460 clean claims accused;
  - 28 new papers from PLOS and arXiv: 100%.
- **Citations:**
  - 405 of 405 confirmed on the starter collection;
  - 813 of 813 on 10 new papers from 10 different fields, among them economics, marine ecology, genomics and fluid mechanics.
- **Real findings in those 10 papers:**
  - "none had it under control" in the results, against "44.7% had it under control" in the discussion;
  - logistic regression in the abstract, against modified Poisson in the methods;
  - a permutation test whose code shuffles the whole SNP table where the paper says only female SNPs;
  - a one-tailed P where the paper says two-tailed.
- **Statistics:** Strittmatter et al. (1993) report Z = 2.44, but their own estimates (0.50 ± 0.06 against 0.16 ± 0.03) give Z ≈ 5.1. The difference holds, but the paper understates it.
- **Tests:** 146 automated tests, plus a self-test that runs without an API key.

## Run details

- **Models:** Claude Haiku 5.5 (`claude-haiku-5-5`), Claude Sonnet 5.5 (`claude-sonnet-5-5`) and Claude Opus 5.5 (`claude-opus-5-5`), through the Anthropic API (official `anthropic` Python SDK). The key is read from the environment variable `ANTHROPIC_API_KEY`; nothing else needs configuring.
- **External services:** the Anthropic API, and the public repository APIs used to fetch the data each paper cites.
- **Per paper:** about 70 s and $0.28–0.34.
- **Starter collection (5 papers):** 347 s and $1.41 in total.
- **Without a model:** `--llm none` reviews with rules only, in about a minute and a half, at $0 and without an API key.
- **Requirements:** Python 3.12; R is optional and only needed to run the authors' scripts.
- **App, no terminal:** double-click `start.bat` (Windows) or `start.command` (macOS). It installs on first run and opens a local page: paste a key (optional), drop papers, press Review, open each dossier or download all.

## Credits

- **Models:** Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5 (Anthropic). No other model was used in the reported runs.
- **Libraries:** PyMuPDF, openpyxl, xlrd, requests, NumPy, SciPy, the `anthropic` SDK and pytest; optionally R and the CRAN packages a paper's own scripts load.
- **Code:** everything in `paperaudit/` was written for this project; no third-party reviewing code is reused.
- **Data:** the hackathon's starter collection, open-access papers from PLOS and arXiv for testing (the planted errors are ours), and the public datasets and code that each paper itself cites, which belong to their authors.

## One documented failure

A recomputation written by the model counted all 1820 rows of CancerSEEK's Table S4 (1005 patients, 812 healthy controls and 3 unlabeled rows) and "found" 1820 where the paper says 1005. The fault was in the comparison step, which matched the result against the closest number in the claim, and so turned a bad recomputation into an alleged error of the paper.

The fix:

- the model must name the number it reproduces;
- a far-off result counts as a failed recomputation;
- a recomputation on its own never changes a verdict.

Since then, a failed recomputation is counted as the tool's miss, never as an error of the paper.
