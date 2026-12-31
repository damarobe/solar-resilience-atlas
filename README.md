# Solar Resilience Atlas

Interactive companion to *Climate-Resilient Solar Energy Systems: A Review of Climate Risks, Modelling Approaches, and Adaptation Strategies*.

Open [docs/index.html](docs/index.html) locally after extracting the archive. No server, package installation or external JavaScript is needed. DOI links require internet access.

## Publish on GitHub Pages

1. Create an empty repository such as **solar-resilience-atlas**. Copy the extracted contents to its root, including the hidden **.github** directory.
2. In **Settings → Pages → Build and deployment**, choose **GitHub Actions**.
3. Push to **main**. If the files are already on GitHub, use **Actions → Test and publish atlas → Run workflow** on main. The deployment job provides the published URL.

For a new empty remote under damarobe, run from the extracted directory in Windows Command Prompt after creating the repository.

~~~bat
git init -b main
git add .
git commit -m "Publish Solar Resilience Atlas"
git remote add origin https://github.com/damarobe/solar-resilience-atlas.git
git push -u origin main
~~~

If you choose branch publishing instead, remove the workflow and publish main /docs. The entire site is prebuilt.

## Reading the evidence

- The study library includes all 227 article records. Only 43 have exact citation matches. The 184 additional records provide bibliographic context. Screening totals remain unspecified.
- Each of 389 citation groups contributes one count per distinct pair of matched papers. There are 131 weighted undirected edges. A pair does not imply a direct citation, agreement or comparable outcome.
- The 167 topics include risk pathways, methods, system architectures, indicators and interventions. Compare displays rows from four review tables side by side. The review section provides 43 tables and a selection of passages from 98 headings.
- See [Sources](docs/about.html) for four unmatched keys and the treatment of incomplete data. Findings on cited study pages paraphrase the supplied abstracts. Topic matches are text associations. The bibliography export excludes full abstracts and Scopus tracking fields.
- Original source inputs were cas-sc-template.tex and cas-refs (3).bib. The package uses curated data instead of bundling the original manuscript and abstract database. Confirm publication rights for manuscript content before public release. No license is assigned by this package.

## Maintenance

Edit data.json, then run the following from the repository root with Python 3.10+.

~~~sh
python build.py
python test.py
node --check docs/app.js
python -m http.server 8000 --directory docs
~~~

Open http://localhost:8000. The optional JavaScript syntax check uses Node.js. The Python scripts use the standard library. The source assets are docs/app.js, style.css, field.svg and sun.svg. Keep these assets in place. The build overwrites generated HTML, search data and exports. Remove obsolete HTML if you rename topics. Update the baseline checks when intentionally extending coverage.

Data fields include records keyed by BibTeX ID, sections with original line numbers, citation triples (section index, line, key list), tables with a header at row zero, and topics with table/row pairs and matched terms. Risk links use row numbers in table 39. Preserve order when editing indexed objects. The first 11 topics follow that risk matrix. Review counts in narrative copy after changing the corpus.

## Exports

[Study metadata](docs/studies.csv) · [Weighted edges](docs/edges.csv) · [BibTeX](docs/references.bib)

For scholarly use, cite the underlying papers and the review once author and publication details are available.
