# BMB831 | Can you defend an omics result?

The nine modules provide a foundation for students who can already index matrices, fit a regression and interpret a confidence interval in R. Test yourself by predicting each output, editing one assumption and explaining the change before opening the solution.

## Study route

| Module | Task to complete without hints | Check your reasoning |
| --- | --- | --- |
| M01 | Join patients and visits, then count independent units. | Multiple visits increase rows. Check patient IDs, join cardinality and the observation window. |
| M02 | Reorder a sample sheet and inspect LC-MS drift in m02.e03. | Verify unique IDs and matching sets before reordering. A pooled QC monitors measurement stability. A blank helps identify background. Neither adds biological replication. |
| M03 | Run m03.e03 and m03.e04. Explain the denominator and every missing test result. | Six nuclei here represent four donors. Perfect group–batch confounding makes separate effects unidentifiable, even with more nuclei. |
| M04 | Repeat clustering with different seeds. | Compare pairwise co-membership. Swapping labels alone leaves the partition unchanged. Colour PCA scores by batch and donor as well as condition. |
| M05 | Draw an MA plot and a volcano plot. | Look for unstable effects at low abundance. Show how many rows lack adjusted p-values and how you handle zeros on a log axis. |
| M06 | Run m06.e03. Record accession, file version, scale, peptide mapping and missingness by group. | If changing one fill value reverses direction, qualify the result and investigate detection before modelling. |
| M07–08 | Interpret one protein and its enrichment result. | Separate sequence predictions from experimental evidence. Use the eligible, mapped background for overrepresentation and adjust across tested terms. |
| M09 | Write a short report on the paired exercise below. | Include the contrast, independent units, exclusions, uncertainty, test family, sensitivity analysis and a plausible alternative explanation. |

## Paired proteomics exercise

Run [the script](../tools/bmb831_paired.R) from the repository root with R installed.

```sh
Rscript --vanilla tools/bmb831_paired.R
```

All intensities are simulated and already on a comparable log2 scale. Each donor has two measurements. Columns were deliberately reversed. Match IDs before subtracting. As a negative test, duplicate a sample ID in the metadata before validation and check that execution stops.

For each protein let d be the vector of after-minus-before differences. Test a zero mean difference using t = mean(d) / (sd(d) / sqrt(n)) with n − 1 degrees of freedom. This assumes independent donors and approximately normal differences for small samples. Inspect individual differences for extreme observations. A missing measurement removes its pair for that protein. Systematic nondetection can bias this estimate.

Before checking the answers, identify the protein with fewer pairs. Predict the effect of removing that donor from every comparison. Explain why the number of proteins determines the BH family while the number of complete donors determines each standard error.

<details>
<summary>Reference results and interpretation</summary>

P1 increased by 1.05 log2 units across six donors (ordinary 95% CI 0.854 to 1.246, BH-adjusted p approximately 0.000110 across three tests). The geometric mean ratio is 2.07. The intervals are per protein and do not provide simultaneous coverage. Without a parallel control group, time can also explain a before–after change.

P2 has mean change zero but its interval spans about −1.63 to 1.63. This leaves considerable uncertainty. P3 has five pairs and mean change −0.44. Restricting every protein to the same five donors gives 1.06, 0.20 and −0.44. This checks sample composition and cannot recover the unobserved measurement.

</details>

## Transfer to count data

For a single cell type, sum raw counts within each biological sample, preserving donor and condition. Record nuclei per sample and flag absent cell types separately. A missing sample cannot be replaced with a column of zeros. For paired exposure include donor in the model. For independent groups with one sample per donor, a separate coefficient for every donor would absorb the group difference.

DESeq2 fits a negative binomial model with mean equal to size factor times expected relative expression. Variance equals mean plus dispersion times mean squared. Keep integer gene counts for the matrix workflow. Normalized counts support inspection and variance-stabilized values support exploratory PCA.

The following is a template for an external R session with DESeq2 installed. Supply a gene-by-sample integer matrix `counts` and sample metadata `meta` with sample IDs as row names. This design assumes independent donors, a crossed batch factor and two groups. Verify biological replication and sample provenance first.

```r
stopifnot(is.matrix(counts), !is.null(colnames(counts)), !anyNA(colnames(counts)),
          !anyDuplicated(colnames(counts)), setequal(colnames(counts), rownames(meta)),
          all(is.finite(counts)), all(counts >= 0), all(counts == floor(counts)))
meta <- meta[colnames(counts), , drop = FALSE]
meta$group <- factor(meta$group, levels = c("control", "treated"))
meta$batch <- factor(meta$batch)
stopifnot(!anyNA(meta[c("group", "batch")]), all(table(meta$group) >= 2))
print(table(meta$batch, meta$group))
X <- model.matrix(~ batch + group, meta)
stopifnot(qr(X)$rank == ncol(X), nrow(X) > ncol(X))
dds <- DESeq2::DESeqDataSetFromMatrix(counts, meta, design = ~ batch + group)
dds <- DESeq2::DESeq(dds)
res <- DESeq2::results(dds, contrast = c("group", "treated", "control"), alpha = 0.05)
print(table(zero = res$baseMean == 0, missing_p = is.na(res$pvalue),
            missing_adjusted = is.na(res$padj)))
print(S4Vectors::metadata(res)$filterThreshold)
DESeq2::plotMA(res, alpha = 0.05)
sessionInfo()
```

For positive means with missing p-values inspect Cook's distances. When only the adjusted value is missing, verify independent filtering and the recorded settings. Keep the complete table. Prioritising large observed effects after BH does not by itself establish FDR control for that smaller list.

## Evidence and limits

The [SDU entry](https://odin.sdu.dk/sitecore/index.php?a=searchfagbesk&internkode=BMB831&lang=en) viewed on 22 December 2026 was labelled Fall 2025 and approved 6 March 2025. It describes broad outcomes. The exercises here are original training material. Demonstrate independent proficiency by importing an unfamiliar dataset, reproducing its preprocessing and defending the results against a second defensible analysis. The in-app runner restricts file access and specialist packages. Real raw-file processing, private assignment requirements and instructor feedback remain separate.

- [DESeq2 vignette](https://bioconductor.org/packages/release/bioc/vignettes/DESeq2/inst/doc/DESeq2.html) covers model design, transformations and filtering.
- [Squair et al.](https://pubmed.ncbi.nlm.nih.gov/34584091/) examine biological replication in single-cell inference.
- [Broadhurst et al.](https://doi.org/10.1007/s11306-018-1367-3) discuss QC samples in untargeted metabolomics.
- [Karpievitch et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3489534/) discuss normalization and missingness in label-free LC-MS.
