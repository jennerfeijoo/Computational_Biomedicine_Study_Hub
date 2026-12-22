# Run with Rscript --vanilla tools/check_bmb830.R "path/to/EXERCISES".
# Read-only diagnostic. Never source the course helper or run imported code.
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 1L || !dir.exists(args[1])) {
  stop("Pass the EXERCISES directory as the only argument.")
}
root <- normalizePath(args[1])
# Some Windows launchers redirect LOCALAPPDATA to an empty profile.
# Keep configured paths first and only probe the matching R major.minor.
if (.Platform$OS.type == "windows" && nzchar(Sys.getenv("USERPROFILE"))) {
  series <- paste(R.version$major, sub("[.].*$", "", R.version$minor), sep = ".")
  fallback <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local",
                        "R", "win-library", series)
  if (dir.exists(fallback)) .libPaths(c(.libPaths(), fallback))
}
packages <- c("MASS", "DAAG", "Mfuzz", "e1071", "Biobase", "matrixStats",
              "preprocessCore", "qvalue", "limma")
ok <- TRUE
cat(R.version.string, "\n")
for (pkg in packages) {
  installed <- length(find.package(pkg, quiet = TRUE)) > 0L
  loaded <- installed && suppressPackageStartupMessages(requireNamespace(pkg, quietly = TRUE))
  detail <- if (loaded) as.character(packageVersion(pkg)) else if (installed) "not loadable" else "missing"
  cat(pkg, detail, "\n")
  ok <- ok && loaded
}
expected <- list(
  "DataTable.csv" = c(2703, 28, 58220),
  "mmc5_vclust_in.csv" = c(533, 12, 0),
  "MetaboIonsNormed.csv" = c(379, 80, 0),
  "me_bestprobes.csv" = c(14363, 31, 96),
  "AllQuantProteinsInAllSamples.csv" = c(1145, 8, 367)
)
for (name in names(expected)) {
  path <- file.path(root, name)
  valid <- tryCatch({
    d <- if (name == "DataTable.csv") {
      read.delim(path, skip = 1, row.names = 1, check.names = FALSE)
    } else {
      read.csv(path, row.names = 1, check.names = FALSE)
    }
    observed <- c(dim(d), sum(is.na(d)))
    cat(name, "rows / columns / NA:", observed, "\n")
    stopifnot(all(observed == expected[[name]]))
    if (name == "DataTable.csv") stopifnot(sum(complete.cases(d)) == 71L)
    if (name == "AllQuantProteinsInAllSamples.csv") {
      stopifnot(identical(names(d), rep(c("Control", "Treatment 1"), each = 4)))
      cat("7.4-7.5: Control vs Treatment 1. Check sample metadata before assigning subtype labels.\n")
    }
    TRUE
  }, error = function(e) {
    message(name, " - ", conditionMessage(e))
    FALSE
  })
  ok <- ok && valid
}
helper <- file.path(root, "FcmClustPEst.R")
present <- file.exists(helper) && !dir.exists(helper) && file.size(helper) > 0
cat("FcmClustPEst.R:", if (present) "present, not executed" else "missing", "\n")
if (!ok || !present) quit(status = 1L)
cat("Package and matrix checks passed. This does not execute the 47 solutions.\n")
