
# ResistomeLens

### Making antimicrobial-resistance discoveries more reproducible, interpretable and evidence-driven.

<p align="center">
  <strong>An open-source bioinformatics research initiative</strong>
</p>

**ResistomeLens** aims to develop an evidence-auditing framework for evaluating antimicrobial-resistance (AMR) detections in environmental metagenomic datasets.

Rather than simply identifying resistance genes, the project investigates a deeper question:

**How reliable are the computational findings, why do different bioinformatics tools disagree, and how can we communicate uncertainty without overstating biological conclusions?**

---

## 1. The research problem

Environmental metagenomics allows researchers to investigate microbial communities and antimicrobial-resistance determinants directly from environmental samples.

However, interpreting these findings presents several challenges:

- Different annotation systems can identify different resistance determinants.
- Reference database versions and detection thresholds can influence results.
- Sequencing depth and read quality can affect detection stability.
- A detected resistance-associated sequence does not necessarily establish gene expression, phenotypic resistance or horizontal gene transfer.
- Genomic context and potential host associations require additional supporting evidence.

A list of detected genes is therefore not necessarily a complete or reproducible scientific interpretation.

ResistomeLens aims to investigate these limitations systematically.

## 2. Our central research question

*How robust are antimicrobial-resistance gene detections across different annotation approaches and controlled changes in sequencing conditions, and can a reproducible evidence framework make their uncertainty more transparent?*

### Research objectives

1. Investigate agreement and disagreement between established AMR annotation tools.
2. Measure how sequencing depth and read-quality changes affect detection stability.
3. Track software versions, reference databases and analysis parameters.
4. Evaluate available genomic-context evidence without confusing co-occurrence with physical genetic linkage.
5. Develop transparent, evidence-based reporting of detection confidence and limitations.
6. Establish reproducible benchmarking procedures using simulated and publicly available datasets.

## 3. What we intend to build

The proposed ResistomeLens framework will have five major components.

**A. Cross-tool comparison**

Compare outputs from established AMR annotation systems, retaining their original gene identifiers and recording differences rather than forcing artificial agreement.

**B. Robustness and sensitivity analysis**

Investigate how findings change under controlled read downsampling, quality-filtering conditions and other predefined analytical perturbations.

**C. Evidence provenance**

Record the exact software versions, reference database versions, input files, parameters and supporting sequence evidence behind every reported detection.

**D. Genomic-context assessment**

Investigate contig-level evidence and associations with mobile genetic elements where appropriate data are available. Distinguish physical linkage evidence from weaker associations.

**E. Evidence-oriented reporting**

Generate structured reports that communicate:
- Detected resistance determinants.
- Cross-tool agreement and disagreement.
- Sequence coverage and identity evidence.
- Sensitivity to analytical conditions.
- Available genomic-context evidence.
- Limitations and unresolved uncertainty.

The objective is not to invent another universal AMR risk score. It is to make the evidence behind computational findings easier to inspect, reproduce and challenge.

## 4. Initial research dataset

The first proposed case study is:

**NCBI BioProject: PRJNA1214531**

[Wastewater Surveillance of Antimicrobial Resistance in Pune, India](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1214531)

This publicly accessible project contains 190 SRA sequencing experiments associated with wastewater samples collected between December 2022 and December 2023.

It provides an opportunity to investigate environmental AMR signals using real-world metagenomic sequencing data.

The initial analysis will focus on a manageable, documented subset of samples before considering expansion.

## 5. Existing tools and scientific foundations

ResistomeLens is intended to complement established bioinformatics infrastructure rather than replace it.

| Resource | Intended role |
|---|---|
| [CARD](https://card.mcmaster.ca/) | Curated antimicrobial-resistance reference database |
| [RGI](https://github.com/arpcard/rgi) | Resistance Gene Identifier |
| [AMRFinderPlus](https://github.com/ncbi/amr) | NCBI antimicrobial-resistance gene identification |
| [MetaRanker](https://doi.org/10.1128/aem.02422-25) | Related work integrating resistome abundance and genetic co-occurrence |

An important distinction is that these systems have different analytical capabilities and input requirements. Their outputs must be compared carefully, with methodological differences explicitly documented.

Our proposed contribution is the reproducibility, robustness and evidence-auditing layer around these analyses.

## 6. Development roadmap

| Phase | Objective |
|---|---|
| 01 | Literature review and research specification |
| 02 | Dataset selection and metadata validation |
| 03 | Initial AMR annotation workflows |
| 04 | Cross-tool concordance analysis |
| 05 | Sequencing-depth and quality sensitivity experiments |
| 06 | Evidence reporting and reproducibility framework |
| 07 | Independent validation and documentation |
| 08 | Public release and community contributions |

Each phase will be documented with reproducible methods and verifiable results.

## 7. Scientific integrity

ResistomeLens will follow several principles:

- No fabricated biological findings or benchmark results.
- No arbitrary confidence scores presented as validated probabilities.
- Clear distinction between gene detection, gene expression and phenotypic resistance.
- Explicit documentation of database and software versions.
- Reproducible analytical workflows.
- Transparent limitations and uncertainty.
- Appropriate attribution to original databases, tools and research publications.

This project is a computational research initiative, not a clinical diagnostic or treatment tool.

## 8. Current project status

**Stage:** Initial research specification and repository setup.

The research question, proposed scope and initial public dataset have been identified. Implementation, benchmarking and validation remain to be completed.

The first milestone is to establish a reproducible pilot workflow and demonstrate how independent AMR annotation approaches behave on a documented subset of environmental metagenomic data.

## 9. Long-term vision

The long-term vision is to make AMR metagenomic interpretation more transparent and reproducible.

We want researchers to be able to move beyond asking:

*"Which resistance genes did the software detect?"*

Towards asking:

*"How strong is the underlying evidence, how stable is the finding, and what would another researcher need to reproduce it?"*

We believe better scientific conclusions begin with better evidence.

---

**Research area:** Computational Biology | Bioinformatics | Metagenomics | Antimicrobial Resistance

**Language:** Python (planned)

**License:** MIT

**Repository:** ResistomeLens

**Maintainer:** Mithun Pranesh

---

*Building open scientific tools, one reproducible experiment at a time.*
