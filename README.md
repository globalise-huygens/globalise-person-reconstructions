# GLOBALISE Persons: Conversion and Linking Scripts

This repository contains a **selection** of the code used to build the *Persons* dataset of the Dutch East India Company (VOC) archives: the scripts that convert source datasets into our data model, and the scripts that create links between those datasets.

> **Please note:** this repository is **not comprehensive** and does **not** contain a full pipeline to recreate the dataset. Many additional steps (manual work, enrichment, checking, and decisions about the sources) were taken besides these scripts. Those steps are described in the dataset documentation on Dataverse: [https://doi.org/10.34894/IVLA0S](https://doi.org/10.34894/IVLA0S).

## About the dataset

The Persons dataset describes people who appear in the archive of the VOC, so that researchers can identify them, link them to other datasets and place them in context. Besides Company employees, it includes people who lived under Company control or dealt with it, such as rulers, enslaved people, free burghers, ship captains and traders.

- **729,246** reconstructed persons, each with a unique URI.
- A URI stands for the *hypothesis* that a set of observations refers to the same individual.
- 98.9% of persons come from a single source; 1.1% combine observations from two or more datasets.
- Links between datasets are hypotheses: two observations under one URI may be different people, and one person may appear under several URIs.
- Coverage is uneven. Enslaved people, women and people of lower status are often absent or recorded without a name.

For the full description, limitations per source, and the data itself, see [https://doi.org/10.34894/IVLA0S](https://doi.org/10.34894/IVLA0S).

### Source datasets

| Dataset | Who is included | Main limitations |
|---|---|---|
| VOC Opvarenden (Enriched Workforce) | Company employees on muster records, 1633–1794, including soldiers and sailors | Only Company employees; some records lack names or dates; some observations lack a source link |
| Namebooks of the Dutch East India Company (1730–1794) | Higher-ranking VOC employees from six printed personnel lists (1730, 1738, 1751, 1760, 1779, 1794) | Only higher ranks and only men; no employees in Batavia; the printed lists contain errors |
| Non-Western people in the General Missive footnotes | Non-European individuals described in the editorial footnotes of the *Generale Missiven* | Mainly rulers and officeholders; depends on the editors' choices |
| Japanese Individuals relevant to the VOC Archives | Japanese people of the Tokugawa period, from interpreters at Deshima to shoguns | Biographies are fragmentary |
| People in the TEPC Inventories (1673–1844) | Deceased people, their partners and the people they enslaved, in estate inventories of the Orphan Chamber at the Cape of Good Hope | Enslaved people are often grouped and unnamed; some volumes are missing |
| Ministers in Ambon, Ternate & Banda (1605–1791) | VOC ministers (*predikanten*) in the Moluccas | Structured with the help of an AI tool, then checked by hand |
| VOC Census Records of Cochin (1700–1775) | Heads of household in ten census years | Only heads of household; a selection of the records |
| VOC Census Records of Banda (1683–1742) | People in four census years | A selection of the records; transcription errors may remain |
| Early Modern Polities (1600–1815) | Rulers of Asian, African and European polities | Rulers only; regnal and posthumous names not always marked |
| European Trading Company Personnel | Individuals added from literature and primary sources to fill gaps | |
| Mozambique Slave Traders (1750–1897) | People active in the slave trade at the Mozambique ports | Based on one compiled list (Capela); partially covers the 19th century |
| Vrijburgers Kaap de Goede Hoop 1716 | Civil and military VOC servants and their spouses at the Cape | One year; spouse relations and deaths are interpretations |
| Monsoon Traders | Captains and owners of non-European ships calling at Makassar | Only captains and owners; selection of years |

Occupations, ranks, statuses and forms of address are modelled as concepts in a separate thesaurus.

## Repository structure

```
.
├── dataset conversion/      # One folder per source dataset: conversion into our model
├── dataset links/           # Scripts that link persons across datasets
├── supplemental files/      # Additional scripts for cleaning, alterations, updates of Persistent Identifiers etc.
├── globalise_persons.py     # A shared person model using dataclasses.
└── globalise_refs.py        # References made to the PoolParty instance that predates the [GLOBALISE Thesaurus](https://doi.org/10.34894/55LFNA)
```

### `dataset conversion/`

Contains the scripts that convert each source dataset into the Persons data model. Each subfolder corresponds to one source:

| Folder | Source dataset |
|---|---|
| `voc_opvarenden` | VOC Opvarenden (Enriched Workforce) |
| `naamboekjes` | Namebooks of the VOC (1730–1794) |
| `non_western_fn_gm` | Non-Western people in the General Missive footnotes |
| `japanese_persons` | Japanese Individuals relevant to the VOC Archives |
| `TEPC` | People in the TEPC Inventories (1673–1844) |
| `voc_testamenten` | VOC wills (testamenten) |
| `cochin_census` | VOC Census Records of Cochin |
| `banda huisrollen` | VOC Census Records of Banda (*huisrollen*) |
| `polities` | Early Modern Polities |
| `monsoon_traders` | Monsoon Traders |
| `vrijburgers_kaap_goede_hoop_1716` | Vrijburgers Kaap de Goede Hoop 1716 |
| `company employees` | European Trading Company Personnel |


### `dataset links/`

Contains the scripts that create links between persons in different datasets (see the note on hypotheses above). Folders named `*_internal` link observations *within* a single dataset; folders named `x_to_y` link persons *between* two datasets.

| Folder | Purpose |
|---|---|
| `cochin_census_internal` | Links within the Cochin census |
| `naamboekjes_internal` | Links within the Namebooks |
| `nb_to_cochin` | Namebooks → Cochin census |
| `nb_to_tepc` | Namebooks → TEPC inventories |
| `nb_to_vocop` | Namebooks → VOC Opvarenden |
| `tepc_to_vocop` | TEPC inventories → VOC Opvarenden |
| `voc_testamenten_to_all` | VOC wills → all other datasets |

## Usage

The input data for each script is **not** included in this repository. See the Dataverse documentation for where to obtain the source datasets.

## Citation

If you use the **dataset**, please cite the Dataverse deposit:
 
> Pepping, Kay; Kuruppath, Manjusha; Nijman, Brecht, 2026, "GLOBALISE - Person Reconstructions Dataset", https://doi.org/10.34894/IVLA0S, DataverseNL, Version 1.
 
If you use the **code** in this repository, please cite it as software (GitHub also generates a citation from the `CITATION.cff` file in this repo, via the "Cite this repository" button):
 
> Pepping, Kay. (2026). *globalise-person-reconstructions* (Version 1) [Computer software]. GitHub. https://github.com/globalise-huygens/globalise-person-reconstructions

## License

The **code** in this repository is released under the [MIT License](LICENSE).
 
The **dataset** is not covered by this license. It is published on Dataverse under its own terms: see [https://doi.org/10.34894/IVLA0S](https://doi.org/10.34894/IVLA0S) for the data license.

## Contact
This repository is maintained by the Huygens Institute Data Department.
