# Structure

| Folder | Holds |
| --- | --- |
| `constitution/` | the Constitution of 2025 (one file per article, `preambule.md`) |
| `textes-constitutionnels/charte-de-la-transition/` | the Charte de la Transition of 2021 |
| `constitutions-anterieures/constitution-<année>/` | earlier constitutions, when a copy with a text layer and a printed date is found |
| `codes/<code>/` | each code in one folder: `codes/code-civil/`, `codes/code-du-travail/`, `codes/code-penal/` (1998), ... A code with more than 990 articles is split into `<livre>/` folders (Code civil) or `articles-0001-0500/`, ... |
| `lois/<année>/<numéro>-<objet>/` | lois, by year of their date, then the digits of their number and the subject |
| `ordonnances/<année>/...` | ordonnances |
| `decrets/<année>/...` | décrets |
| `arretes/<année>/...` | arrêtés |

In every act folder: `README.md` (title, source, date and its basis, text layer, number of articles), `visas.md`
(enacting formula and visas), `art-NNN.md` (one per article; decimal numbers as `art-110-1.md` for Article 110.1),
`signatures.md` (place, date and signatories). Names are in French, as the texts are.

At most 1,000 entries per folder. `corpus.json` lists every act added by the build with its source, date and text layer.
