"""Short oral cases aligned with the DM847 Fall 2026 topic list."""

from dataclasses import replace

from ...learning.activity_types import ActivityType
from ..localized_models import LocalizedLearningModule
from .authoring import concept, practice

_CASES = (
    (
        "dm847.m01",
        concept(
            "drift",
            (
                "Deriva genética y Hardy–Weinberg",
                "Genetic drift and Hardy–Weinberg",
                "Genetisk drift og Hardy–Weinberg",
            ),
            (
                "En Wright–Fisher neutro, cada generación toma 2N copias al azar con reemplazo. El número de copias A sigue Binomial(2N,p).",
                "In neutral Wright–Fisher sampling each generation draws 2N copies with replacement. The A count follows Binomial(2N,p).",
                "I den neutrale Wright–Fisher-model trækkes 2N kopier med tilbagelægning i hver generation. Antallet af A følger Binomial(2N,p).",
            ),
            (
                (
                    "La varianza de la nueva frecuencia es p(1−p)/(2N). La deriva es mayor en poblaciones pequeñas.",
                    "The new frequency has variance p(1−p)/(2N). Drift is stronger in small populations.",
                    "Den nye frekvens har varians p(1−p)/(2N). Drift er stærkere i små populationer.",
                ),
                (
                    "La unión aleatoria de gametos da proporciones AA, Aa, aa de p², 2pq, q² con q=1−p. Esto no garantiza frecuencias constantes.",
                    "Random gamete union gives AA, Aa, aa proportions p², 2pq, q² with q=1−p. This does not guarantee constant allele frequencies.",
                    "Tilfældig forening af gameter giver AA, Aa, aa i forholdet p², 2pq, q² med q=1−p. Det garanterer ikke konstante allelfrekvenser.",
                ),
            ),
        ),
        practice(
            "m01.oral-drift",
            ActivityType.SHORT_ANSWER,
            (
                "Hay 40 AA, 40 Aa y 20 aa. Calcula p y los recuentos esperados bajo HWE.",
                "Given 40 AA, 40 Aa and 20 aa, find p and expected HWE counts.",
                "Givet 40 AA, 40 Aa og 20 aa, find p og forventede antal under HWE.",
            ),
            ((
                "Cuenta dos alelos por individuo.",
                "Count two alleles per individual.",
                "Tæl to alleler pr. individ.",
            ),),
            (
                "p=(80+40)/200=0.6. AA=36, Aa=48, aa=16.",
                "p=(80+40)/200=0.6. AA=36, Aa=48, aa=16.",
                "p=(80+40)/200=0.6. AA=36, Aa=48, aa=16.",
            ),
            (
                "El déficit de heterocigotos puede reflejar mezcla poblacional o errores. Evalúa el azar antes de atribuir una causa.",
                "A heterozygote deficit could reflect population mixing or error. Assess sampling variation before assigning a cause.",
                "Et underskud af heterozygoter kan skyldes populationsblanding eller fejl. Vurder stikprøvevariation før en årsag udpeges.",
            ),
        ),
    ),
    (
        "dm847.m03",
        concept(
            "gwas",
            (
                "GWAS y estructura poblacional",
                "GWAS and population structure",
                "GWAS og populationsstruktur",
            ),
            (
                "Un GWAS prueba asociaciones entre variantes y un rasgo. Para un rasgo binario se puede ajustar una regresión logística por variante con dosis 0, 1 o 2 y covariables.",
                "A GWAS tests variant–trait associations. For a binary trait fit a logistic regression per variant with dosage 0, 1 or 2 and covariates.",
                "Et GWAS tester sammenhænge mellem varianter og egenskaber. Ved binære udfald kan man bruge logistisk regression pr. variant med dosis 0, 1 eller 2 og kovariater.",
            ),
            (
                (
                    "Si ascendencia y exposición varían juntas, incluye componentes principales genéticos y considera modelos mixtos para parentesco.",
                    "When ancestry and exposure covary, include genetic principal components and consider mixed models for relatedness.",
                    "Når afstamning og eksponering samvarierer, medtag genetiske hovedkomponenter og overvej blandede modeller for slægtskab.",
                ),
                (
                    "Manhattan representa posición genómica frente a −log10(p). Variantes ligadas pueden formar un solo pico de asociación.",
                    "Manhattan plots show genomic position against −log10(p). Linked variants can form a single association peak.",
                    "Manhattan-plot viser genomisk position mod −log10(p). Koblede varianter kan danne én top.",
                ),
            ),
        ),
        practice(
            "m03.oral-gwas",
            ActivityType.SHORT_ANSWER,
            (
                "¿Supera un punto de altura 7 el umbral Bonferroni para un millón de pruebas con α=0.05?",
                "Does height 7 pass Bonferroni for one million tests at α=0.05?",
                "Består højden 7 Bonferroni ved en million test og α=0.05?",
            ),
            ((
                "Invierte el logaritmo.",
                "Invert the logarithm.",
                "Vend logaritmen om.",
            ),),
            (
                "No. 10⁻⁷ > 5×10⁻⁸.",
                "No. 10⁻⁷ > 5×10⁻⁸.",
                "Nej. 10⁻⁷ > 5×10⁻⁸.",
            ),
            (
                "La altura refleja evidencia contra la hipótesis nula. Consulta el efecto y su intervalo para valorar la magnitud.",
                "Height reflects evidence against the null. Inspect the effect and its interval for magnitude.",
                "Højden viser evidens mod nulhypotesen. Se på effekten og dens interval for at vurdere størrelsen.",
            ),
        ),
    ),
    (
        "dm847.m04",
        concept(
            "blast",
            (
                "BLAST y búsqueda local",
                "BLAST and local search",
                "BLAST og lokal søgning",
            ),
            (
                "BLAST busca palabras semilla, extiende coincidencias prometedoras y evalúa alineamientos locales. Puede omitir el óptimo de Smith–Waterman.",
                "BLAST finds seed words, extends promising matches and evaluates local alignments. It can miss the Smith–Waterman optimum.",
                "BLAST finder korte frøsekvenser, udvider lovende match og vurderer lokale aligneringer. Den kan overse Smith–Waterman-optimum.",
            ),
            (
                (
                    "Una semilla exacta más larga reduce coincidencias fortuitas y puede perder homólogos divergentes.",
                    "Longer exact seeds reduce chance matches and can miss divergent homologues.",
                    "Længere eksakte frø giver færre tilfældige match og kan overse fjerne homologer.",
                ),
                (
                    "El valor E estima cuántos resultados al menos tan buenos esperaríamos por azar en ese espacio de búsqueda.",
                    "The E-value estimates the expected number of chance hits at least this good in that search space.",
                    "E-værdien angiver det forventede antal tilfældige fund mindst lige så gode i dette søgerum.",
                ),
            ),
        ),
        practice(
            "m04.oral-blast",
            ActivityType.SHORT_ANSWER,
            (
                "Con la misma consulta y puntuación, ¿qué ocurre con E=0.02 si se multiplica por diez el espacio efectivo?",
                "At fixed query and score, what happens to E=0.02 with tenfold effective search space?",
                "Hvad sker der med E=0.02 ved tidoblet effektivt søgerum med samme forespørgsel og score?",
            ),
            ((
                "Mantén fijo el modelo estadístico.",
                "Keep the statistical model fixed.",
                "Hold den statistiske model fast.",
            ),),
            (
                "E≈0.2.",
                "E≈0.2.",
                "E≈0.2.",
            ),
            (
                "Hay más oportunidades de coincidencia. Comprueba también cobertura e identidad.",
                "There are more opportunities for a match. Check coverage and identity too.",
                "Der er flere muligheder for match. Tjek også dækning og identitet.",
            ),
        ),
    ),
    (
        "dm847.m08",
        concept(
            "discovery",
            (
                "TFBS, MEME y Gibbs",
                "TFBS, MEME and Gibbs",
                "TFBS, MEME og Gibbs",
            ),
            (
                "Para buscar un sitio conocido, compara con el consenso o suma log₂[P(base en posición)/P(base de fondo)]. Para descubrirlo, estima el perfil y las posiciones.",
                "For a known site compare with a consensus or sum log₂[P(base at position)/P(background base)]. For discovery estimate both profile and positions.",
                "Ved et kendt sted sammenlignes med konsensus eller summeres log₂[P(base ved position)/P(baggrundsbase)]. Ved opdagelse estimeres både profil og positioner.",
            ),
            (
                (
                    "MEME usa EM con varios inicios. Un ancho inadecuado o un fondo sesgado pueden alterar el motivo.",
                    "MEME uses EM from multiple starts. Poor width choices or a biased background can distort the motif.",
                    "MEME bruger EM fra flere startpunkter. Forkert bredde eller skæv baggrund kan forvrænge motivet.",
                ),
                (
                    "Gibbs con un sitio por secuencia excluye una secuencia, reconstruye el perfil y sortea su nueva posición según pesos relativos.",
                    "One-site Gibbs sampling leaves one sequence out, rebuilds the profile and samples its new site according to relative weights.",
                    "Gibbs med ét sted pr. sekvens udelader én sekvens, genberegner profilen og trækker dens nye position efter relative vægte.",
                ),
            ),
        ),
        practice(
            "m08.oral-discovery",
            ActivityType.SHORT_ANSWER,
            (
                "Con pesos 1 y 3, ¿qué probabilidad tiene Gibbs de elegir el primer sitio? ¿Qué haría EM?",
                "With weights 1 and 3, how often would Gibbs select site one? What would EM do?",
                "Med vægtene 1 og 3, hvor ofte vælger Gibbs første sted? Hvad gør EM?",
            ),
            ((
                "Normaliza los pesos.",
                "Normalize the weights.",
                "Normalisér vægtene.",
            ),),
            (
                "Gibbs 25%. EM asigna 0.25 y 0.75 en el paso E.",
                "Gibbs 25%. EM assigns 0.25 and 0.75 in the E-step.",
                "Gibbs 25%. EM tildeler 0.25 og 0.75 i E-trinnet.",
            ),
            (
                "Una muestra elige una posición. Los recuentos esperados incluyen ambas.",
                "One draw selects one position. Expected counts include both.",
                "En trækning vælger én position. Forventede antal omfatter begge.",
            ),
        ),
    ),
    (
        "dm847.m09",
        concept(
            "inference",
            (
                "Inferencia de redes y Leiden",
                "Network inference and Leiden",
                "Netværksinferens og Leiden",
            ),
            (
                "Compara genes en muestras independientes. Pearson mide relación lineal, Spearman correlaciona rangos y Kendall compara pares concordantes y discordantes.",
                "Compare genes across independent samples. Pearson measures linear association, Spearman correlates ranks and Kendall compares concordant and discordant pairs.",
                "Sammenlign gener på tværs af uafhængige prøver. Pearson måler lineær sammenhæng, Spearman korrelerer rangtal og Kendall sammenligner samstemmende og modstridende par.",
            ),
            (
                (
                    "La información mutua detecta dependencia no lineal. ARACNE poda la conexión más débil de una tríada bajo supuestos de interacción indirecta y una tolerancia.",
                    "Mutual information captures nonlinear dependence. ARACNE prunes the weakest link in a triplet under indirect interaction assumptions and a tolerance rule.",
                    "Gensidig information måler også ikke-lineær afhængighed. ARACNE beskærer den svageste forbindelse i en trekant under antagelser om indirekte interaktion og en toleranceregel.",
                ),
                (
                    "Leiden mueve nodos, refina comunidades y agrega grupos para optimizar un criterio como la modularidad. Comprueba estabilidad al cambiar resolución.",
                    "Leiden moves nodes, refines communities and aggregates groups to optimize an objective such as modularity. Check stability across resolutions.",
                    "Leiden flytter knuder, forfiner grupper og samler dem for at optimere fx modularitet. Undersøg stabilitet ved forskellige opløsninger.",
                ),
            ),
        ),
        practice(
            "m09.oral-inference",
            ActivityType.SHORT_ANSWER,
            (
                "Si I(A,B)=0.8, I(B,C)=0.7 e I(A,C)=0.3, ¿qué arista podarías sin tolerancia?",
                "If I(A,B)=0.8, I(B,C)=0.7 and I(A,C)=0.3, which edge would you prune at zero tolerance?",
                "Hvis I(A,B)=0.8, I(B,C)=0.7 og I(A,C)=0.3, hvilken kant fjernes ved nul tolerance?",
            ),
            ((
                "Busca el mínimo.",
                "Find the minimum.",
                "Find minimum.",
            ),),
            (
                "A–C, porque 0.3 < min(0.8,0.7).",
                "A–C because 0.3 < min(0.8,0.7).",
                "A–C fordi 0.3 < min(0.8,0.7).",
            ),
            (
                "La cadena es compatible con los datos, pero la dirección causal sigue abierta.",
                "The chain fits the evidence. Causal direction remains open.",
                "Kæden er forenelig med data. Årsagsretningen er stadig ukendt.",
            ),
        ),
    ),
    (
        "dm847.m09",
        concept(
            "ranked",
            (
                "RNA-seq y enriquecimiento",
                "RNA-seq and enrichment",
                "RNA-seq og berigelse",
            ),
            (
                "En RNA-seq masivo revisa lecturas con FastQC, alinea o pseudoalinea, cuantifica y evalúa sesgos de composición y lote.",
                "For bulk RNA-seq inspect reads with FastQC, align or pseudoalign, quantify and assess composition and batch effects.",
                "Ved bulk RNA-seq kontrolleres læsninger med FastQC, efterfulgt af alignering eller pseudoalignering, kvantificering og vurdering af sammensætning og batch.",
            ),
            (
                (
                    "DESeq2 modela recuentos con una binomial negativa y factores de tamaño. limma-voom usa modelos lineales con pesos de precisión. Controla la FDR entre genes.",
                    "DESeq2 models counts with a negative binomial and size factors. limma-voom uses precision-weighted linear models. Control FDR across genes.",
                    "DESeq2 modellerer tællinger med negativ binomialfordeling og størrelsesfaktorer. limma-voom bruger præcisionsvægtede lineære modeller. Kontrollér FDR på tværs af gener.",
                ),
                (
                    "ORA mide solapamiento con una lista seleccionada. GSEA recorre un ranking firmado y mide la concentración en los extremos.",
                    "ORA tests overlap with a selected list. GSEA walks a signed ranking to measure concentration at the extremes.",
                    "ORA tester overlap med en udvalgt liste. GSEA gennemløber en rangordning med fortegn og måler ophobning i yderpunkterne.",
                ),
            ),
        ),
        practice(
            "m09.oral-ranked",
            ActivityType.SHORT_ANSWER,
            (
                "Muchos genes de una vía suben ligeramente sin pasar el umbral individual. ¿Cómo lo investigarías?",
                "Many pathway genes rise slightly without passing individual cutoffs. How would you investigate?",
                "Mange gener i en signalvej stiger lidt uden at nå individuelle grænser. Hvordan vil du undersøge det?",
            ),
            ((
                "Considera qué información pierde el umbral.",
                "Consider what a cutoff discards.",
                "Overvej hvad en grænse udelader.",
            ),),
            (
                "GSEA con todos los genes evaluables ordenados por un estadístico con signo.",
                "Use GSEA on all testable genes ranked by a signed statistic.",
                "Brug GSEA på alle testbare gener sorteret efter en teststørrelse med fortegn.",
            ),
            (
                "Evalúa el resultado con una distribución nula apropiada y corrige por las vías probadas.",
                "Assess against an appropriate null and adjust across tested pathways.",
                "Vurder mod en passende nulfordeling og korrigér for de testede signalveje.",
            ),
        ),
    ),
    (
        "dm847.m10",
        concept(
            "cells",
            (
                "Célula única y unidad experimental",
                "Single cells and experimental units",
                "Enkeltceller og forsøgsenheder",
            ),
            (
                "En scRNA-seq hay muchos ceros por muestreo limitado o ausencia biológica. Revisa complejidad, fracción mitocondrial y dobletes por muestra antes de filtrar.",
                "In scRNA-seq many zeros arise from limited sampling or biological absence. Review complexity, mitochondrial fraction and doublets per sample before filtering.",
                "I scRNA-seq skyldes mange nuller begrænset prøvetagning eller biologisk fravær. Undersøg kompleksitet, mitokondrieandel og dubletter pr. prøve før filtrering.",
            ),
            (
                (
                    "Normaliza, elige genes variables, calcula PCA y construye un grafo de vecinos. Agrupa con Leiden y contrasta con k-means en las mismas componentes.",
                    "Normalize, select variable genes, compute PCA and build a neighbor graph. Cluster with Leiden and compare with k-means on the same components.",
                    "Normalisér, vælg variable gener, udfør PCA og byg en nabograf. Brug Leiden og sammenlign med k-means på de samme komponenter.",
                ),
                (
                    "UMAP muestra vecindades aproximadas. Verifica marcadores y donantes. El pseudotiempo ordena estados según una raíz y una trayectoria supuestas.",
                    "UMAP displays approximate neighborhoods. Check markers and donors. Pseudotime orders states given an assumed root and trajectory.",
                    "UMAP viser omtrentlige naboskaber. Kontrollér markører og donorer. Pseudotid ordner tilstande ud fra en antaget rod og bane.",
                ),
            ),
        ),
        practice(
            "m10.oral-cells",
            ActivityType.SHORT_ANSWER,
            (
                "Hay 600 células beta de seis donantes, tres por condición. ¿Cuántas réplicas hay por grupo?",
                "There are 600 beta cells from six donors, three per condition. How many replicates per group?",
                "Der er 600 betaceller fra seks donorer, tre pr. betingelse. Hvor mange replikater pr. gruppe?",
            ),
            ((
                "Identifica dónde varía la condición.",
                "Identify where condition varies.",
                "Find det niveau hvor betingelsen varierer.",
            ),),
            (
                "Tres donantes independientes por grupo. Suma recuentos crudos por donante y tipo celular para pseudobulk.",
                "Three independent donors per group. Sum raw counts by donor and cell type for pseudobulk.",
                "Tre uafhængige donorer pr. gruppe. Summér rå tællinger pr. donor og celletype til pseudobulk.",
            ),
            (
                "Comprueba representación por donante. Más células mejoran la estimación individual sin aumentar el número de donantes.",
                "Check donor representation. More cells improve individual estimates without increasing donor count.",
                "Kontrollér donorernes repræsentation. Flere celler forbedrer individuelle estimater uden at øge antallet af donorer.",
            ),
        ),
    ),
    (
        "dm847.m10",
        concept(
            "classifiers",
            (
                "Clasificadores y curvas ROC",
                "Classifiers and ROC curves",
                "Klassifikatorer og ROC-kurver",
            ),
            (
                "Naive Bayes multiplica la probabilidad previa de la clase por las verosimilitudes de cada variable condicionadas a la clase. Genes correlacionados pueden duplicar evidencia.",
                "Naive Bayes multiplies a class prior by class-conditional feature likelihoods. Correlated genes can double-count evidence.",
                "Naive Bayes ganger klassens a priori-sandsynlighed med de klassebetingede likelihoods for hver variabel. Korrelerede gener kan tælle evidens dobbelt.",
            ),
            (
                (
                    "Un árbol elige divisiones que reducen la impureza ponderada de Gini (1−Σpᵢ²). Random forest combina árboles con muestras bootstrap y subconjuntos aleatorios de variables en cada división.",
                    "A tree chooses splits reducing weighted Gini impurity (1−Σpᵢ²). A random forest combines trees using bootstrap samples and random feature subsets at each split.",
                    "Et træ vælger opdelinger der reducerer vægtet Gini-urenhed (1−Σpᵢ²). Random forest kombinerer træer med bootstrap-stikprøver og tilfældige variabeludvalg ved hver opdeling.",
                ),
                (
                    "La ROC representa sensibilidad frente a 1−especificidad al variar el umbral. Separa donantes antes de seleccionar genes.",
                    "ROC plots sensitivity against 1−specificity across thresholds. Split donors before selecting genes.",
                    "ROC viser sensitivitet mod 1−specificitet ved forskellige tærskler. Opdel donorer før genudvælgelse.",
                ),
            ),
        ),
        practice(
            "m10.oral-classifiers",
            ActivityType.SHORT_ANSWER,
            (
                "Detectas 8 de 10 positivos y clasificas bien 18 de 20 negativos. ¿Qué punto ROC obtienes?",
                "You detect 8 of 10 positives and correctly classify 18 of 20 negatives. Find the ROC point.",
                "Du finder 8 af 10 positive og klassificerer 18 af 20 negative korrekt. Find ROC-punktet.",
            ),
            ((
                "Usa los negativos reales en el denominador del eje x.",
                "Use actual negatives in the x-axis denominator.",
                "Brug de faktiske negative i nævneren på x-aksen.",
            ),),
            (
                "(x,y)=(2/20,8/10)=(0.10,0.80).",
                "(x,y)=(2/20,8/10)=(0.10,0.80).",
                "(x,y)=(2/20,8/10)=(0.10,0.80).",
            ),
            (
                "Un único punto no determina el área bajo la curva. Repite con otros umbrales sobre predicciones de validación.",
                "One point cannot determine the area under the curve. Repeat across thresholds on validation predictions.",
                "Ét punkt bestemmer ikke arealet under kurven. Gentag ved flere tærskler på valideringsdata.",
            ),
        ),
    ),
)


def with_oral_cases(module: LocalizedLearningModule) -> LocalizedLearningModule:
    """Keep existing concepts, exercises and assessment identities in their original order."""
    for module_id, topic, exercise in _CASES:
        if module.module_id != module_id:
            continue
        tutor = module.tutor_support
        module = replace(
            module,
            concepts=(*module.concepts, topic),
            practice_exercises=(*module.practice_exercises, exercise),
            tutor_support=replace(
                tutor,
                knowledge_fragments=(*tutor.knowledge_fragments, topic.body, *topic.key_points),
                socratic_questions=(*tutor.socratic_questions, exercise.prompt),
            ),
        )
    return module
