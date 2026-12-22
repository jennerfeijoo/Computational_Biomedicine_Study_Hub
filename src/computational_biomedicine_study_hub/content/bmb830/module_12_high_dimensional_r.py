"""Executable base-R examples for BMB830 module 12."""

from __future__ import annotations

from .module_12_high_dimensional_text import tr

R_DATA = """n <- 48
p <- 240
patient_id <- sprintf("P%02d", seq_len(n))
disease <- factor(rep(c("control", "case"), each = n / 2))
batch <- factor(rep(c("B1", "B2"), times = n / 2))
set.seed(830)
row_effect <- rnorm(n, sd = 0.15)
feature_effect <- seq(-0.4, 0.4, length.out = p)
noise <- matrix(rnorm(n * p, sd = 1.5), nrow = n)
x <- 100 + outer(row_effect, feature_effect, "+") + noise
x[disease == "case", 1:12] <- x[disease == "case", 1:12] + 10
x[batch == "B2", 13:42] <- x[batch == "B2", 13:42] + 14
x[seq(1, n, by = 2), 221:224] <- NA
x[seq(3, n, by = 6), 5:20] <- NA
x[, 240] <- 100
colnames(x) <- sprintf("protein_%03d", seq_len(p))
rownames(x) <- patient_id
metadata <- data.frame(patient_id, disease, batch, row.names = patient_id)
"""

_QC = """stopifnot(identical(rownames(x), rownames(metadata)))
feature_missing <- colMeans(is.na(x))
feature_sd <- apply(x, 2, sd, na.rm = TRUE)
keep <- feature_missing <= 0.20 & is.finite(feature_sd) & feature_sd > 0
filtered <- x[, keep, drop = FALSE]
for (j in seq_len(ncol(filtered))) {
  filtered[is.na(filtered[, j]), j] <- median(filtered[, j], na.rm = TRUE)
}
log_matrix <- log2(filtered)
"""

_AUDIT = r"""scaled <- scale(log_matrix)
fit <- prcomp(scaled, center = FALSE, scale. = FALSE, rank. = 5)
cat("patients=", nrow(x), "\n", sep = "")
cat("features_raw=", ncol(x), "\n", sep = "")
cat("missing_cells=", sum(is.na(x)), "\n", sep = "")
cat("features_retained=", ncol(filtered), "\n", sep = "")
cat("p_gt_n=", ncol(x) > nrow(x), "\n", sep = "")
cat("missing_after=", sum(is.na(filtered)), "\n", sep = "")
cat("pca_scores=", paste(dim(fit$x), collapse = "x"), sep = "")
"""

_SPLIT = """validation <- seq(1, n, by = 5)
training <- setdiff(seq_len(n), validation)
x <- x[training, , drop = FALSE]
metadata <- metadata[training, , drop = FALSE]
"""

_SCREENING = r"""fit <- prcomp(log_matrix, center = TRUE, scale. = TRUE, rank. = 3)
pc1 <- fit$x[, 1]
disease_numeric <- as.integer(metadata$disease == "case")
batch_numeric <- as.integer(metadata$batch == "B2")
batch_corr <- abs(cor(pc1, batch_numeric))
disease_corr <- abs(cor(pc1, disease_numeric))
pc1_metadata <- if (batch_corr > disease_corr) "batch" else "disease"
standardised_difference <- function(values, groups) {
  abs(diff(tapply(values, groups, mean))) / sd(values)
}
scores <- apply(log_matrix, 2, standardised_difference, groups = metadata$disease)
top10 <- names(sort(scores, decreasing = TRUE))[1:10]
signal_ids <- sprintf("protein_%03d", 1:12)
uses_validation <- any(rownames(log_matrix) %in% patient_id[validation])
cat("pc1_metadata=", pc1_metadata, "\n", sep = "")
cat(sprintf("abs_corr_batch=%.3f\nabs_corr_disease=%.3f\n", batch_corr, disease_corr))
cat("top10_true_signal=", sum(top10 %in% signal_ids), "\n", sep = "")
cat("validation_rows=", length(validation), "\n", sep = "")
cat("ranking_uses_validation=", uses_validation, sep = "")
"""


EXAMPLES = (
    (
        "m12.e01",
        tr("Auditoría y preprocesamiento", "Audit and preprocessing", "Revision og forbehandling"),
        tr(
            "Explora 48 pacientes y 240 proteínas sintéticas. Excluye las proteínas con más del 20 % de datos ausentes o varianza cero, imputa medianas, aplica log2, escala y calcula PCA.",
            "Explore 48 synthetic patients and 240 proteins. Exclude proteins with over 20% missing values or zero variance, median-impute, log2-transform, scale, and run PCA.",
            "Undersøg 48 syntetiske patienter og 240 proteiner. Fjern proteiner med over 20 % manglende værdier eller nulvarians, medianimputér, log2-transformér, skalér og udfør PCA.",
        ),
        (
            tr(
                "La matriz tiene p mayor que n.",
                "The matrix has p greater than n.",
                "Matricen har p større end n.",
            ),
            tr(
                "Las reglas se aplican sin usar etiquetas de enfermedad.",
                "Rules are applied without disease labels.",
                "Regler anvendes uden sygdomsetiketter.",
            ),
        ),
        R_DATA + _QC + _AUDIT,
        "patients=48\nfeatures_raw=240\nmissing_cells=224\nfeatures_retained=235\np_gt_n=TRUE\nmissing_after=0\npca_scores=48x5",
        tr(
            "Hay 24 × 4 + 8 × 16 = 224 valores ausentes. Al excluir cuatro proteínas con un 50 % de ausencias y una constante, quedan 235. Este PCA describe las 48 muestras sintéticas. Para predecir, primero separa los datos de validación.",
            "There are 24 × 4 + 8 × 16 = 224 missing values. Removing four proteins with 50% missingness and one constant protein leaves 235. This PCA describes all 48 synthetic samples. For prediction, set validation data aside first.",
            "Der er 24 × 4 + 8 × 16 = 224 manglende værdier. Fjern fire proteiner med 50 % manglende værdier og ét konstant protein, så er der 235 tilbage. Denne PCA beskriver alle 48 syntetiske prøver. Ved prædiktion skal valideringsdata først holdes adskilt.",
        ),
    ),
    (
        "m12.e02",
        tr(
            "Lote y cribado sin fuga",
            "Batch and leakage-safe screening",
            "Batch og lækagesikker screening",
        ),
        tr(
            "Identifica si PC1 se asocia más con lote o enfermedad y ordena características usando solo entrenamiento.",
            "Identify whether PC1 is more associated with batch or disease and rank features using training only.",
            "Identificér om PC1 er stærkere associeret med batch eller sygdom, og rangér features kun med træning.",
        ),
        (
            tr(
                "Reserva diez pacientes antes del filtrado, la imputación, el PCA y el cribado.",
                "Set ten patients aside before filtering, imputation, PCA, and screening.",
                "Hold ti patienter ude inden filtrering, imputering, PCA og screening.",
            ),
            tr(
                "Compara correlaciones absolutas porque el signo de PC1 puede invertirse. Usa los identificadores originales para comprobar la selección de proteínas tras el filtrado.",
                "Compare absolute correlations because the sign of PC1 can flip. Use the original identifiers to check selected proteins after filtering.",
                "Sammenlign absolutte korrelationer, da fortegnet på PC1 kan skifte. Kontrollér de valgte proteiner med de oprindelige identifikatorer efter filtrering.",
            ),
        ),
        R_DATA + _SPLIT + _QC + _SCREENING,
        "pc1_metadata=batch\nabs_corr_batch=0.983\nabs_corr_disease=0.046\ntop10_true_signal=10\nvalidation_rows=10\nranking_uses_validation=FALSE",
        tr(
            "En los 38 pacientes de entrenamiento, PC1 se asocia más con el lote (0,983) que con la enfermedad (0,046). Las diez proteínas seleccionadas contienen señal simulada. Aún falta evaluar el rendimiento en datos independientes y controlar la multiplicidad para hacer inferencia.",
            "In the 38 training patients, PC1 is more strongly associated with batch (0.983) than disease (0.046). All ten selected proteins carry simulated signal. Performance still needs evaluation on independent data, and inference requires multiplicity control.",
            "Hos de 38 patienter i træningssættet er PC1 stærkere forbundet med batch (0,983) end med sygdom (0,046). Alle ti udvalgte proteiner bærer simuleret signal. Ydeevnen skal stadig vurderes på uafhængige data, og inferens kræver korrektion for multiple test.",
        ),
    ),
)
