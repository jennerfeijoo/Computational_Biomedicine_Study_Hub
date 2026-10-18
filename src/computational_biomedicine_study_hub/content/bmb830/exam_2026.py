"""English exam brief supplied by the learner; original document not yet attached.

Questions are transcribed verbatim. Criteria are authored study guidance, not an
official marking rubric. R exercise HTML is deliberately not reconstructed.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ExamQuestion:
    number: int
    title: str
    question: str
    module_number: int
    study_criteria: tuple[str, ...]


EXAM_DATES = ("2026-10-19", "2026-10-20", "2026-10-21", "2026-10-30")
PRESENTATION_MINUTES = (7, 10)

EXAM_QUESTIONS = (
    ExamQuestion(
        1,
        "Probability distributions",
        "Explain the difference between a probability density function, a cumulative distribution function, and random sampling from a distribution. How are these represented in R? Give an example of how a probability distribution could be used in biological data analysis.",
        3,
        (
            "Distinguish density from probability: interval probabilities are integrals; a CDF is P(X <= x); sampling produces random realizations. For discrete variables use a probability mass function.",
            "Explain R's d/p/q/r prefixes, e.g. dnorm, pnorm, qnorm, rnorm; use set.seed for reproducible simulation and justify a biological distribution such as Poisson counts with its assumptions.",
        ),
    ),
    ExamQuestion(
        2,
        "Linear regression",
        "Describe a linear regression model. How are the model parameters estimated, what are the underlying principles, and how do you assess whether the fitted model is appropriate? How would you fit such a model in R?",
        7,
        (
            "State Y = beta0 + beta1*x + error, the conditional mean and least-squares minimization of residual sums of squares; distinguish estimation from inference.",
            "Use lm(y ~ x, data = dat), summary, confint and residual diagnostics; discuss linearity, independence, constant error variance, influential observations and normal errors for classical small-sample inference. R-squared alone is insufficient.",
        ),
    ),
    ExamQuestion(
        3,
        "Exploratory data analysis and visualization",
        "You have expression measurements for 2000 genes from three knockout mice and three control mice. How would you explore and visualize the data before performing statistical tests? What would the different visualizations tell you?",
        12,
        (
            "Check sample metadata, independent biological replication, missingness, library sizes or intensity distributions and assay-appropriate normalization; do not treat genes as sample replicates.",
            "Explain sample boxplots/densities, mean-variance plots, sample correlations, heatmaps and PCA for dispersion, unusual samples, group separation and batch patterns; six mice limit precision, and visual separation is not a significance test.",
        ),
    ),
    ExamQuestion(
        4,
        "Time-series analysis and clustering",
        "An experiment produces quantitative measurements for 200 features at 10 time points. How would you explore the data and identify features with similar temporal behaviour? Which preprocessing steps and analysis methods might be useful?",
        11,
        (
            "Plot trajectories and missingness, verify time spacing and replication, consider transformation and justified imputation; distinguish repeated measures from independent observations.",
            "For shape-based clustering consider feature-wise centering/scaling and correlation distance with hierarchical clustering or fuzzy clustering; compare cluster profiles and stability. Preserve temporal ordering and explain amplitude loss, autocorrelation and the limits of only ten time points.",
        ),
    ),
    ExamQuestion(
        5,
        "Student's t-test",
        "You want to compare a quantitative measurement between two independent groups. Describe how you would perform a t-test in R. What are the null and alternative hypotheses, what assumptions are involved, and how would you interpret the result?",
        6,
        (
            "State H0: mu1 - mu2 = 0 and a prespecified two-sided or directional alternative. Require independent biological observations and assess distribution, outliers and small-sample normality assumptions.",
            "Use t.test(value ~ group, data = dat), Welch's default for unequal variances; explain that the pooled Student test with var.equal = TRUE additionally assumes equal variances. Report mean difference, confidence interval and p-value without equating non-significance with equality.",
        ),
    ),
    ExamQuestion(
        6,
        "Statistical significance and p-values",
        "What is a p-value? Explain how a p-value is obtained from a test statistic and its null distribution. What is its meaning?",
        5,
        (
            "Define the probability under H0 and model assumptions of a statistic at least as extreme as observed; explain tail areas and the alternative hypothesis, e.g. 2 * pt(-abs(t_obs), df) for a symmetric two-sided t-test.",
            "A p-value is not P(H0 is true), an effect size or the probability that the result occurred by chance. Interpret alongside design, uncertainty, multiplicity and biological relevance.",
        ),
    ),
    ExamQuestion(
        7,
        "Multiple hypothesis testing",
        "Why does testing many features create a multiple-testing problem? Describe approaches for controlling false-positive findings, such as Bonferroni and Benjamini-Hochberg correction.",
        6,
        (
            "Explain accumulating false positives: with m true nulls, expected false rejections at level alpha are m*alpha; 1-(1-alpha)^m is the probability of at least one under independence.",
            "Distinguish Bonferroni family-wise error control from BH expected false discovery proportion control; use p.adjust(p, method = 'bonferroni') or 'BH', define the testing family and discuss dependence conditions and power. Adjusted p-values are not posterior probabilities.",
        ),
    ),
    ExamQuestion(
        8,
        "Fuzzy clustering",
        "Explain fuzzy c-means clustering. How does it differ from k-means clustering, what does the membership value mean, and what is the role of the fuzzifier? Give an example where fuzzy clustering could be useful for biological data.",
        11,
        (
            "Explain minimizing sum over features i and clusters k of u_ik^m times squared distance to centroid k, with memberships in [0,1] summing to one per feature and fuzzifier m > 1.",
            "Contrast hard k-means assignment with graded membership; larger m generally yields softer assignments. Membership is relative affinity, not a calibrated probability of a biological mechanism. Discuss scaled gene time profiles, cluster count, initialization and stability.",
        ),
    ),
    ExamQuestion(
        9,
        "ANOVA and differential protein abundance",
        "You have protein abundance measurements from four experimental conditions with five biological replicates per condition. Describe an analysis workflow for identifying proteins that differ between conditions.",
        6,
        (
            "Check biological replication, missingness, abundance distributions, normalization, log transformation and batch metadata; specify a per-protein model with condition and justified covariates.",
            "Explain the omnibus null of four equal means and ANOVA F ratio; examine independence, residual variance and normality assumptions. Use lm/aov and justified contrasts, distinguish within-protein comparisons from across-protein multiplicity, control FDR over a declared family and report effect sizes and intervals. An omnibus rejection does not identify the differing pair.",
        ),
    ),
    ExamQuestion(
        10,
        "Quality control and batch effects",
        "You have quantitative measurements of thousands of metabolites across several biological samples. How would you determine whether the samples are technically comparable and identify possible outliers or batch effects? Which visualizations or statistical methods would you use?",
        12,
        (
            "Inspect metadata, run order, pooled QC samples, internal standards, missingness, intensity distributions and QC coefficients of variation; examine boxplots, correlations, PCA colored by batch and biology, and drift plots.",
            "Investigate outliers before excluding them; justify normalization and covariate adjustment using the design. Complete batch-condition confounding cannot be disentangled statistically; avoid removing real biology and avoid fitting preprocessing on held-out outcomes.",
        ),
    ),
    ExamQuestion(
        11,
        "Nonlinear modelling and parameter estimation",
        "A publication proposes a nonlinear mathematical function describing bacterial growth. You have experimental growth curves and want to determine whether this function describes your data well. How would you fit the model, estimate its parameters, and evaluate the quality of the fit?",
        9,
        (
            "Write the publication's actual function and an observation-error model before fitting; use nls with biologically plausible starting values and constraints where supported. Do not invent the unspecified publication or function.",
            "Discuss iterative residual-sum-of-squares minimization, convergence, multiple starts, identifiability, parameter uncertainty and biological plausibility. Overlay fits, inspect residuals over fitted values and time, assess heteroscedasticity and within-curve correlation, and compare predictive performance; convergence alone does not establish adequacy.",
        ),
    ),
    ExamQuestion(
        12,
        "Principal Component Analysis (PCA)",
        "Explain the principle of PCA. What are principal components, scores, and loadings? Why might the variables need to be scaled before PCA, and how would you interpret a PCA plot of biological samples?",
        11,
        (
            "Describe orthogonal directions maximizing successive variance in centered data, scores as sample projections and loadings as variable weights; distinguish samples-by-features orientation and explained variance.",
            "Use prcomp(x, center = TRUE, scale. = TRUE) when unit-variance scaling is justified, handling missing and zero-variance variables first. Scaling can amplify noise. Interpret scores with loadings, biology and batch metadata; signs are arbitrary and separation alone proves neither causation nor significance.",
        ),
    ),
)
