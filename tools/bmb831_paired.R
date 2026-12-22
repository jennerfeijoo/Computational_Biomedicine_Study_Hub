# Synthetic paired log2 protein intensities. Run outside the in-app reader.
# Question: what is the mean within-donor change after exposure?
donor <- rep(letters[1:6], each = 2)
arm <- rep(c("before", "after"), 6)
id <- paste(donor, arm, sep = "_")
meta <- data.frame(id, donor, arm)
before <- c(8, 12, 9, 15, 11, 10)
delta <- rbind(P1 = c(1, 1.2, 0.9, 1.3, 0.8, 1.1),
               P2 = c(-1, 1, -2, 2, 1, -1),
               P3 = c(NA, -1, 0.2, -0.5, 0.3, -1.2))
x <- matrix(NA_real_, 3, 12, dimnames = list(rownames(delta), id))
baseline <- outer(c(0, 2, -1), before, "+")
x[, arm == "before"] <- baseline
x[, arm == "after"] <- baseline + delta
x <- x[, rev(id)]

# Validate before reordering. Never assume adjacent columns are pairs.
stopifnot(!anyNA(meta), !anyDuplicated(meta$id), !anyDuplicated(colnames(x)),
          setequal(meta$id, colnames(x)), all(table(meta$donor, meta$arm) == 1))
ids <- function(group) {
  z <- meta[meta$arm == group, ]
  z$id[order(z$donor)]
}
d <- x[, ids("after")] - x[, ids("before")]
colnames(d) <- sort(unique(meta$donor))
print(d)
summarize_change <- function(v) {
  v <- v[is.finite(v)]
  stopifnot(length(v) >= 2, sd(v) > 0)
  fit <- t.test(v, mu = 0)
  c(pairs = length(v), change = mean(v), lower = fit$conf.int[1],
    upper = fit$conf.int[2], p = fit$p.value)
}
results <- as.data.frame(t(apply(d, 1, summarize_change)))
results$padj <- p.adjust(results$p, method = "BH")
results$ratio <- 2^results$change
print(results, digits = 4)
# Sensitivity check. Keep the same donors across proteins.
common <- colSums(is.na(d)) == 0
print(rowMeans(d[, common, drop = FALSE]))
if (interactive()) {
  stripchart(as.data.frame(t(d)), vertical = TRUE, method = "stack",
             ylab = "After minus before (log2)")
  abline(h = 0, lty = 2)
}
sessionInfo()
