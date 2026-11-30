Hajee Mohammad Danesh Science and Technology University (HSTU)

Dinajpur, Bangladesh

Conference manuscript prepared for the BUFT Conference

Uncertainty-Aware AI Dispatching of Autonomous Mobile Robots to Prevent Material Starvation in High-Mix Garment Sewing Lines: A Discrete-Event Simulation Study

Golam Kuadir Khan Prince¹, Md. Jamiul Islam Sarker², and Md. Hasibur Rahman³

¹ Department of Electrical and Electronic Engineering, HSTU

² Department of Physics, HSTU

³ Department of Statistics, HSTU

Submission date: November 2026

# Abstract

Material starvation at sewing workstations reduces throughput in high-mix garment production, and autonomous mobile robots (AMRs) can automate material feeding only if they are dispatched at the right time. Grounded in a PRISMA 2020-guided systematic literature review (n = 14 appraised full-text studies plus 19 supporting contextual works), this study asks whether a calibrated, uncertainty-aware machine-learning model of workstation shortage risk improves AMR dispatching compared with conventional replenishment rules. A discrete-event simulation of an eight-station sewing line (five garment styles, stochastic cycle times, one to three AMRs, delivery delays) was built and verified. A random-forest classifier with isotonic calibration, trained on simulator states labelled by Monte-Carlo roll-outs, predicts the probability that a station will run out of material before a dispatched bundle arrives, and stations are served in order of risk. The approach was compared with tuned Kanban, reactive and deterministic time-to-stock-out dispatching in 12 scenarios with 30 paired replications each. The model discriminated well (AUC 0.992) and was well calibrated (ECE 0.0024), with quality declining as delays became frequent. With an adequate fleet and varied product mix, calibrated risk dispatching reduced starvation by 26–65% relative to tuned Kanban (for example 0.29 to 0.14 min per station-hour in the primary scenario) at 3–6% higher inventory, and by an order of magnitude relative to reactive requests. It did not differ detectably from a tuned deterministic lead-time rule in 9 of 12 scenarios, gave no advantage on single-style lines and could not compensate for an under-sized fleet. Predictive dispatching is therefore most useful where product mix and delivery times vary and fleet capacity is adequate, and its added value over simple lead-time rules is small.

**Keywords:** autonomous mobile robots; garment manufacturing; material starvation; predictive dispatching; probability calibration; random forest; discrete-event simulation; high-mix production.

# 1. Introduction

Garment manufacturing is organized around sewing lines in which each workstation must receive a steady supply of cut-fabric bundles, trims and components. When a bundle arrives late, the operator waits, the line is unbalanced, and throughput is lost. The problem is aggravated by high-mix production: short runs, frequent style changes and style-dependent operation times make consumption at each station hard to predict [1, 2, 3]. In major apparel-exporting economies such as Bangladesh—where Industry 4.0 adoption remains below 40% and even AI-integrated pilot firms report only 62% on-time raw-material delivery [4]—manufacturers in resource-constrained settings are increasingly interested in automating internal transport, yet they cannot afford large, specialized robotic installations [4, 5].

Autonomous mobile robots (AMRs) are a flexible way to automate material feeding [6, 7]. Their value depends less on the vehicle than on the dispatching decision: which station should the next robot serve, and when? Fixed re-order thresholds (Kanban-type rules) ignore the fact that the same stock level means very different time-to-stock-out at a fast style and a slow style. Requests raised only when material is almost exhausted leave no lead time for a robot whose delivery time is itself uncertain. Dispatching too early wastes robot capacity and inflates line-side inventory; dispatching too late starves the workstation [8, 9].

Recent work shows that real-time shop-floor information improves AMR part feeding in mixed-model assembly [9, 10, 11], that low-cost automated guided vehicles (AGVs) are feasible in textile plants [5], that machine-learning forecasts can support sewing-line management [1, 12] and that fleet sizing and scheduling can be modeled to prevent starvation [13, 14]. What is still missing is a study that asks a narrower and more practical question: is a calibrated probability of material shortage, known before the robot arrives, more useful for dispatching than the current stock level or a deterministic time-to-stock-out estimate? Answering it requires a model whose output probabilities can be trusted, because the dispatching rule acts directly on them [15, 16].

This paper reports a complete, replicated discrete-event simulation study of that question. The contributions are:

- a reproducible simulation of an AMR-fed, high-mix sewing line with style-dependent consumption, stochastic cycle times and delivery delays;
- a lightweight random-forest shortage-risk model, trained on simulated line states with Monte-Carlo-labelled outcomes and post-hoc isotonic calibration, together with a tree-dispersion measure of model uncertainty [17, 18];
- a risk-based dispatching rule and a controlled comparison against three conventional policies (Kanban threshold, reactive request, deterministic time-to-stock-out) and two ablations (uncalibrated model, calibrated model without uncertainty bonus);
- an evidence-based statement of when predictive dispatching helps and when it does not, across product-mix variability, delivery-delay frequency and robot fleet size.

Section 2 states the research problem, Sections 3–5 the questions, hypotheses, objectives and purpose, Section 6 presents a PRISMA 2020 systematic literature review and research gap synthesis, Section 7 describes the method, Section 8 reports results, and Sections 9–11 discuss implications, limitations and conclusions.

# 2. Research Problem

Garment facilities operate several sewing workstations that need continuous supplies of fabric bundles, components and other production materials. When materials are not delivered on time, individual workstations become idle, which creates bottlenecks, reduces throughput and disrupts production schedules. AMRs can automate material transportation between storage and workstations, but they introduce a decision problem. Traditional replenishment depends on fixed inventory thresholds or on requests raised after stock reaches a predefined minimum. These approaches can fail when consumption rates fluctuate, when different garment styles are in production, or when robot delivery times vary. An early dispatch wastes robot capacity and builds unnecessary inventory; a delayed dispatch starves the workstation.

Dynamic AMR scheduling [6, 19, 20] and machine-learning production forecasting [1, 21] have been studied separately. The worthwhile research problem is their integration: calibrated, uncertainty-aware workstation-level shortage prediction used directly to coordinate robot dispatching in high-mix garment production.

> **Problem statement**
> How can an AI system predict workstation-level material shortages early enough to coordinate autonomous material delivery without creating excessive robot movements, unnecessary inventory or additional operating costs?

# 3. Research Questions and Hypotheses

## 3.1 Research questions

> **Primary research question (RQ)**
> Can an uncertainty-calibrated machine-learning model improve autonomous mobile robot dispatching and reduce material-starvation time in high-mix garment sewing lines, compared with conventional threshold-based and reactive replenishment strategies?

Three supporting questions refine the primary question:

- RQ1. How does product-mix variability affect the accuracy and calibration of AI-based material-shortage prediction?
- RQ2. How does predictive dispatching affect production throughput, workstation idle time and AMR utilization?
- RQ3. Under what operating conditions does predictive AI give meaningful improvement over conventional Kanban-based replenishment?

## 3.2 Testable hypotheses

Each question is turned into a hypothesis with a pre-specified outcome measure, so that the results in Section 8 can confirm or reject it (Table 1).

**Table 1. Hypotheses, outcome measures and decision rules.**

| ID | Hypothesis (alternative) | Outcome measure | Decision rule |
| --- | --- | --- | --- |
| H1 | Prediction quality (discrimination and calibration) deteriorates as product-mix variability and delivery-delay frequency increase. | AUC, Brier score, ECE, calibration slope by mix level; stress test at unseen delay level | Monotone degradation across mix levels; slope outside 0.9–1.1 under shift |
| H2 | Calibrated risk-based dispatching lowers starvation time relative to Kanban and reactive policies at equal or lower average inventory. | Starvation (min per station-hour), average inventory, cost index J | Paired CI excludes 0 in favor of M4; Holm-adjusted p < 0.05 |
| H3 | Calibration and uncertainty adjustment improve dispatch decisions relative to an uncalibrated model. | Paired differences M4b/M4c vs M4a | Paired CI excludes 0 |
| H4 | The advantage of predictive dispatch over a deterministic time-to-stock-out rule grows with variability and delay, and disappears when the fleet is under-sized. | Interaction of policy with mix, delay, fleet size | Difference M4 − M3 changes sign or size across scenarios |

# 4. Research Objectives

The primary objective is to develop and evaluate a lightweight, uncertainty-aware AI-based dispatching framework for autonomous mobile robots through discrete-event simulation of a high-mix garment sewing environment. The specific, measurable objectives are:

- Develop a simulated sewing floor with multiple workstations, style-dependent variable material consumption and AMR-based transport (Section 7.2–7.3).
- Develop a lightweight machine-learning model that outputs the probability that a workstation will run out of material before replenishment arrives, and verify that those probabilities are calibrated (Section 7.5).
- Integrate the model into an AMR dispatching mechanism that prioritizes workstations by predicted shortage risk (Section 7.4).
- Compare the proposed approach with Kanban, reactive and deterministic time-to-stock-out replenishment using paired, replicated experiments (Sections 7.6–7.8).
- Evaluate the effects of production variability, robot fleet size and delivery delays on system performance, including the conditions under which AI does not help (Section 8).

# 5. Research Purpose and Significance

The purpose of this research is to investigate whether predictive artificial intelligence can make autonomous material transportation more efficient and reliable in resource-constrained manufacturing environments. Instead of relying on expensive physical robotics infrastructure, the study uses a computationally inexpensive model and a simulated robotic environment to estimate how much material shortage, production interruption and resource misuse could be avoided. The broader purpose is to establish whether predictive robotic replenishment is practically worthwhile compared with simpler conventional approaches.

The study is significant in three ways. Practically, it gives factory planners a quantified basis for deciding whether a data-driven dispatcher is worth building before any robot is purchased. Methodologically, it treats the probability output of the model as a decision input and tests it for calibration instead of assuming it [16, 22]. Scientifically, it reports negative and conditional results with the same weight as positive ones, which the literature on learning-based production control often under-reports [23].

# 6. PRISMA-Framework Systematic Literature Review

## 6.1 PRISMA 2020 Protocol, Search Scope, Information Sources, and Eligibility Criteria

This section conducts a structured literature review organized under the PRISMA 2020 (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) reporting framework and applied transparently to the verified local research archive and the companion bibliography. No prospective review protocol (such as PROSPERO or OSF) was registered for this investigation—recorded as Not recorded in source archive (NR)—and raw Boolean query strings, exact execution timestamps, and database hit export logs were not retained in the source archive.

Records were assembled across publisher, indexing, and open-repository platforms (spanning ScienceDirect/Elsevier, SpringerLink, Taylor & Francis, IEEE Xplore, MDPI, Frontiers, ACM/ICML, IEOM, HICL, and Google Scholar venues) covering five thematic domains: (i) AMR and AGV intralogistics control, fleet sizing, and dynamic scheduling (Cluster A); (ii) part feeding for mixed-model assembly lines (Cluster B); (iii) garment and textile automation, low-cost IoT monitoring, and AI adoption (Cluster C); (iv) learning-based production control, random forests, probability calibration, and uncertainty quantification (Cluster D); and (v) discrete-event simulation verification and validation (V&V) methodology (synthesized in Section 6.4 and operationalized in Section 7.9). Crucially, Scopus and Web of Science were not searched; consequently, all novelty claims in Section 6.5 remain provisional pending a full multi-database systematic search.

Study eligibility followed an explicit PECO/SPIDER specification (Table 2) restricting primary full-text appraisal to English peer-reviewed journal articles, conference proceedings, and foundational methodological works present in the verified PDF archive, complemented by peer-reviewed DOI-backed contextual references.

**Table 2. PECO/SPIDER eligibility criteria and domain-to-cluster mapping.**

| PECO / SPIDER Dimension | Inclusion Criteria | Exclusion Criteria | Mapped Cluster / Domain |
| --- | --- | --- | --- |
| Population / Sample (P) | Discrete manufacturing, warehousing, mixed-model assembly, or garment/apparel sewing lines with workstation-level material supply; or foundational ML/calibration/uncertainty methods governing risk-threshold dispatch. | Non-manufacturing consumer robotics, outdoor autonomous vehicles, or pure hardware kinematics/SLAM-only perception studies. | Clusters A, B, C, D |
| Exposure / Phenomenon of Interest (E / PI) | AMRs, AGVs, line-feeding scheduling or milk-run routing, shop-floor IoT telemetry, supervised/reinforcement learning control, post-hoc probability calibration, or aleatoric/epistemic uncertainty decomposition. | Pure mechanical sewing-head automation without material transport or production-control analytics. | Clusters A, B, C, D |
| Comparator (C) | Conventional threshold/Kanban rules, reactive operator calls, deterministic optimization/lead-time heuristics, offline/static scheduling, or uncalibrated ML baselines. | Descriptive commentaries lacking any operational, analytical, or methodological baseline (unless retained strictly for macro sector context). | Clusters A, B, D |
| Outcome / Evaluation (O / E) | Material starvation or station idle time, throughput, AMR/MAU utilization, line-side inventory or feeding cost, calibration metrics (ECE, Brier score, slope/intercept), AUC, or forecasting error (MAE/RMSE/sMAPE). | Purely qualitative opinion pieces with zero quantitative or architectural evaluation (restricted to contextual framing). | Clusters A, B, C, D & V&V |
| Study Type & Evidence Tier (R) | Peer-reviewed journal articles, conference proceedings, or authoritative ML monographs in English with verifiable full-text PDFs in the archive (n = 14 appraised) and verifiable DOIs for supporting works (n = 19). | Non-English publications, unverified grey preprints without DOIs, and duplicate file records. | Full corpus (N = 33) |

## 6.2 Study Selection, PRISMA 2020 Flow Reporting, and Corpus Reconciliation

To comply with verifiable PRISMA 2020 reporting, only counts directly auditable from the source archive and companion manuscript are reported as numeric values; all unretained pre-retrieval, title/abstract screening, and full-text exclusion logs are explicitly marked as Not recorded in source archive (NR) rather than estimated or reconstructed retroactively. The primary full-text appraised corpus comprises exactly n = 14 unique PDF documents stored in the project archive (265 total PDF pages, matching the 14-entry DOI reference inventory 1-to-1, with 0 binary SHA-256 duplicates and 0 semantic duplicates). Ten of these 14 PDFs appeared in the baseline manuscript, and four previously uncited local PDFs—Jahan et al. (2026) [4], Kousi et al. (2019) [10], Fatemi & Montazer (2025) [14], and Adenipekun et al. (2022) (synthesized in Section 6.3.2)—are fully integrated into this review and the unified bibliography.

In addition, 19 peer-reviewed supporting contextual works with verifiable DOIs (10 cited in Sections 1–5 and 9 additional mixed-model part-feeding, garment-scheduling, and simulation V&V references synthesized in Sections 6.3–6.4) lack local PDF files in the archive; they are included as contextual literature rather than full-text quality-appraised studies, yielding N = 33 unique IEEE references in total (14 + 19 = 33, zero duplicates). Note also that one included systematic review, Fragapane et al. (2021) [6], reports screening 302 records to include 108 articles within its own review; those 302 and 108 counts belong strictly to [6] and must not be conflated with the identification or screening flow of the present review (Table 3).

**Table 3. PRISMA 2020 flow reporting and source-archive corpus reconciliation.**

| PRISMA 2020 Stage | Item / Metric | Reported Value / Status | Verifiable Archive Evidence |
| --- | --- | --- | --- |
| Identification | Records identified per database/register (ScienceDirect, Springer, T&F, IEEE, MDPI, Frontiers, ACM, IEOM, Google Scholar) | Not recorded in source archive (NR) | No raw .csv, .bib, or .ris export logs or search hit counts exist in the source archive. |
| Identification | Scopus and Web of Science database hits | Not searched (0 queried) | Explicitly disclosed in Section 6.1 (Scopus and Web of Science were not searched). |
| Identification | Pre-screening duplicates / automation-ineligible records removed | Not recorded in source archive (NR) | Pre-retrieval deduplication logs not retained in archive. |
| Screening | Title and abstract records screened and excluded | Not recorded in source archive (NR) | Screening decision logs not retained in archive. |
| Eligibility (Retrieval) | Full-text PDFs retrieved in archive | n = 14 unique full-text PDFs (265 total pages) | Exact 1-to-1 match with 14-entry archive reference list; 0 binary (SHA-256) and 0 semantic duplicates. |
| Eligibility (Exclusions) | Reports sought not retrieved or excluded with reasons beyond the 14 PDFs | Not recorded in source archive (NR) | Only the 14 retained full-text PDFs are present in the archive. |
| Included — Full-Text Appraised Corpus | Local full-text studies synthesized and quality-appraised in Sections 6.3–6.5 | n = 14 (Cluster A = 4, B = 3, C = 2, D = 5) | 10 baseline PDFs plus 4 newly integrated PDFs (Jahan 2026 [4], Kousi 2019 [10], Fatemi & Montazer 2025 [14], Adenipekun 2022). |
| Included — Supporting Contextual Corpus | Peer-reviewed DOI works cited without local PDFs in archive | n = 19 external contextual works | 10 works cited in Sections 1–5 and 9 works introduced in Sections 6.3–6.4; excluded from full-text PDF quality appraisal. |
| Total Unique Bibliography | Unified IEEE Reference list (33 entries) | N = 33 unique peer-reviewed references | Bijective 1-to-1 mapping across body citations and References (14 + 19 = 33, zero duplicates). |
| Secondary-Count Disambiguation | Embedded review count inside Fragapane et al. (2021) [6] | 302 screened -> 108 included (internal to [6] only) | Explicitly isolated from the present review's PRISMA identification and screening flow. |

## 6.3 Thematic Synthesis Across Clusters A–D

### 6.3.1 Cluster A: AMR/AGV Intralogistics Planning, Fleet Sizing, and Dynamic Scheduling (n = 4 PDFs + 3 Contextual Works)

Foundational AGV research by Le-Anh and De Koster [8] established the classical taxonomy of dispatching rules, idle-vehicle positioning, and guide-path routing. Building on that foundation, Fragapane et al. (2021) [6] conducted a journal-only review (screening 302 records to include 108 articles across 130 decision-area occurrences: scheduling 22% with 29 occurrences, vehicle sizing 18% with 23, path planning 18% with 23, zoning 14% with 18, dispatching 12% with 15, decentralization 8% with 11, robustness 5% with 7, and resource management 3% with 4; spanning 79 manufacturing and 36 warehousing applications). They highlighted that free-navigation AMRs introduce significant travel-time variability and called explicitly for combining simulation, machine learning, and predictive analytics to dispatch AMRs proactively before demand is announced.

At the strategic network level, Fragapane et al. (2022) [7] evaluated 21,870 analytical k-out-of-n scenarios and proved that AMR-interconnected production networks achieve 1.7× to 2.0× higher flexibility and throughput ratios up to roughly 1.7 (at 3 phases and 0.90 availability), while remaining profitable at a 0.01 EUR/piece margin only when annual robot cost is at most 1,000 EUR/yr (becoming unprofitable at 5,000 EUR/yr) and performing best under multi-shift, high-mix operation. However, [7] is an aggregate deterministic loop model with no real-time dispatching or stochastic delivery delays. At the operational warehouse level, Hu et al. (2023) [19] combined an MILP formulation with a two-level hierarchical planner (HDSTA plus an offline improved-A* path expert database) in FlexSim on real data (12 buffer depots, 12 shop depots, 15 vertical depots, 5 chargers). Across 50 replications per configuration (5–15 AGVs, 50–100 tasks), their method reduced average completion time by 13.62% and average delay by 76.69% compared with sequential planning (delay gaps of 219 s at 50 tasks/5 AGVs and 3,591 s at 100 tasks/15 AGVs), and outperformed PPA and HALNS across 150 instances by 3.44% and 7.27% in completion time while cutting computation by 84.15% and 81.92% (2.23–14.16 s). Yet [19]—like dynamic uncertain multi-robot allocation [20] and time-indexed fleet-sizing MILPs [13]—assumes transport tasks arrive as known orders at interrupt instants rather than forecasting workstation consumption under calibrated uncertainty.

Complementing these studies, Fatemi and Montazer (2025) [14] built an ARENA discrete-event simulation of four injection-molding machines (cycle times 30, 23, 18, and 12 s; bin fill times 50, 14, 23, and 16 min) with 30% charging downtime and ±50% travel-time interference (8.3 min average at 0.8 m/s; 5.6 min average at 0.6 m/s). Sweeping 1 to 15 AMRs yielded 79, 161, 238, 261, and 268 full bins/h at 5 AMRs (exceeding 90% machine utilization), plateauing at 269 (6 AMRs) and 272 bins/h (8–15 AMRs). Although illustrative of fleet-capacity saturation, [14] relies on hypothetical specifications, static routes, and internal validation only, with no predictive dispatching.

### 6.3.2 Cluster B: Mixed-Model Assembly Line Part Feeding and Real-Time Mobile Robot Dispatching (n = 3 PDFs + 7 Contextual Works)

Part feeding for mixed-model assembly is the closest established operations-research stream. Boysen et al. [24] synthesized automotive part-logistics decision problems, Battini et al. [25] formalized just-in-time supermarkets decoupling supply from line-side demand, Golz et al. [26] modeled high-variant part feeding, Faccio [27] demonstrated that production-mix variation and model variety shift which feeding policy minimizes cost, Emde and Boysen [28] optimized in-house logistics area locations, and Alnahhal and Noche [29] proposed dynamic material-flow control. Within this stream, Tappia et al. [9] showed via agent-based simulation that real-time AMR scheduling outperforms static rules (while noting earlier SVM and GRNN feeding heuristics, proving that merely pairing ML with delivery is insufficient novelty).

Three full-text studies anchor Cluster B quantitatively. First, Kousi et al. (2019) [10] implemented a three-level service-oriented architecture (ROS, Java/Liferay, and shared ontology) with an online depth-limited random-sampling scheduler and a Witness 2007 DES driven by a Remaining Cycles (RC) threshold on a four-model automotive line (4 rear-wheel and 7 rear-axle stations, 1.5 min cycle time, 46%/20%/28%/6% mix, 518,400 min/yr). Raising the trigger and vehicle capacity from (minRC < 10, 1 box) to (minRC < 25, 3 boxes) increased machine utilization from 80.6% to 89.17% and output from 275,062 to 304,326 parts, while MAU utilization moved from 65.05% to 64.81% across those endpoints (and expanding capacity from 1 to 3 boxes at minRC < 25 lowered MAU utilization from 70% to 64.81% while raising machine utilization from 86.87% to 89.17% and output from 296,463 to 304,326 parts); however, cycle and travel times were deterministic and the RC threshold lacked probabilistic calibration. Second, Moretti et al. (2021) [11] developed a Python Mesa agent-based simulation comparing offline (OFF-FA, OFF-TP) and real-time (RT-TP, RT-TPD) AMR scheduling and validated OFF-FA against a 23-station, 11-AMR car assembly plant (36 min takt, 0.9 m/s, 30 s load/unload), matching plant completion time (7.2 vs. 7.41 min, −2.8%), distance (258.1 vs. 270.9 m/task, −4.7%), and AMR utilization (83.6% vs. 86.1%, −3.0%). While establishing station starvation as a primary KPI, [11] omitted numerical comparisons for RT-TP/RT-TPD and triggered requests via fixed box thresholds. Third, Adenipekun et al. (2022) [30] solved the joint tactical Assembly Line Feeding Problem (feeding policy, vehicle type, milk-run routes, and fleet size under Border-of-Line space constraints) via MILP Cut-and-Branch in Gurobi 9 across 60 instances (15 stations, 162–490 parts, 50-takt horizon). Joint optimization achieved 100% feasibility (60/60 instances) versus 54/60 and 33/60 for sequential baselines and cut unit cost by at least 7.54% (7.56% single-policy, 7.54% mixed-policy), while removing AGVs raised unit cost by 0.93% and 0.90%; yet [30] is purely tactical and deterministic, explicitly leaving stochastic consumption open.

### 6.3.3 Cluster C: Garment and Textile Manufacturing Automation, Low-Cost IoT, and AI Adoption (n = 2 PDFs + 7 Contextual Works)

In textile logistics, Pecev et al. [5] built a low-cost AGV from a commercial hoverboard platform to carry fabric bundles between sewing workstations along fixed paths, proving physical affordability without predictive dispatching. For shop-floor telemetry, Vo et al. (2026) [1] deployed a custom 2.4 GHz RF IoT system (nRF24L01+, ~15 USD bill of materials per gateway) across 18 sewing lines in Vietnam for over six months, achieving 99.4% station-to-gateway (4–10 ms) and 98.62% gateway-to-server (4–20 ms) packet delivery. Across 1,151 daily samples (9,082 rolling-origin instances), a 500-tree Random Forest achieved MAE = 41.490, RMSE = 63.173, best sMAPE = 5.16%, and test R² = 0.963 (train 0.997) in 6.310 s—nearly matching LSTM accuracy (MAE 40.231) at less than one-twelfth the training time (77.39 s) and outperforming XGBoost (MAE 44.168)—while real-time line balancing converged within 0.7% of the end-of-day target (954 vs. 988 pieces). Yet [1] forecasts aggregate cluster output rather than workstation stock-out risk and has no AMR loop. Jahan et al. (2026) [4] synthesized macro-level AI adoption barriers in Bangladesh's ready-made garment (RMG) sector (>80% of national exports, ~60% female workforce, <40% Industry 4.0 adoption, only 62% on-time raw-material delivery in AI-integrated pilots, and ~15–20% defect reductions in AI+IoT trials), underscoring why lightweight, simulation-tested AI must precede expensive robotics CAPEX, though offering no AMR or calibration modeling. Contextual garment and smart-manufacturing works—IoT-driven Real-RCPSP sewing scheduling [31], garment productivity mining [2, 12], Industry 4.0 barrier modeling [3], IoT production-logistics synchronization [32], and data-driven scheduling [21]—likewise stop short of coupling workstation shortage prediction to AMR dispatching.

### 6.3.4 Cluster D: Learning-Based Production Control, Random Forests, Probability Calibration, and Uncertainty (n = 5 PDFs + 1 Contextual Work)

Kuhnle et al. (2021) [23] demonstrated adaptive TRPO reinforcement learning (SimRLFab, 8 machines, 2 scenarios), where their best dense-reward agent reached U = 82.0% (WT = 88.1, I = 11.2, α = 0.73) in Scenario 1 and U = 86.9% (WT = 119.7, I = 22.3, α = 0.47) in Scenario 2, outperforming FIFO and NJF heuristics. However, sparse rewards failed to learn valid actions, irrelevant state features inflated convergence to 45 million steps (~45 hours), and black-box RL policies lack auditable probability calibration. Conversely, Breiman (2001) [17] proved ensemble convergence for Random Forests (error bounded by correlation-to-strength ratio), achieving 2.8% error versus 6.2% for Naive Bayes on weak synthetic inputs, running ~40× faster than AdaBoost on zip-code classification (4.0 min vs. ~3 h), and resisting 5% label noise (+1.8% vs. +43.2% AdaBoost error on Breast Cancer). Because raw forest votes can exhibit mild sigmoidal distortion on some datasets (observed on 4 of 8 benchmarks by Niculescu-Mizil and Caruana (2005) [15]), post-hoc calibration is critical: [15] proved that isotonic regression matches or beats Platt scaling once calibration samples reach at least 1,000. Van Calster et al. (2019) [16] demonstrated via a four-level calibration hierarchy that higher AUC alone cannot prevent harmful decisions—an overestimated risk model (AUC 0.776) flagged 206/1,000 cases versus 110/1,000 for a calibrated model (AUC 0.771), and external shift degraded calibration to intercept = −1.04 and slope = 0.63 before refitting restored 0.00 and 1.02—motivating proper scoring rules [22] and slope/ECE monitoring under delay shifts. Finally, Hüllermeier and Waegeman (2021) [18] formalized the separation of irreducible aleatoric uncertainty (captured by calibrated stock-out probabilities) from reducible epistemic uncertainty (approximated by ensemble variance/dispersion across trees under distribution shift).

**Table 4. Study characteristics and verified quantitative findings of the 14 appraised full-text studies across Clusters A–D.**

| Cluster & Study | Domain / Setting | Method / Tool | Verified Quantitative Findings | Key Scope Limitation |
| --- | --- | --- | --- | --- |
| A: Fragapane et al. (2021) [6] | Intralogistics AMRs (79 mfg, 36 warehouse) | Journal review (302->108 internal; SJR > 0.5) | 130 decision occurrences: scheduling 22% (29), vehicles 18% (23), path 18% (23), zoning 14% (18), dispatch 12% (15). | Excludes conferences; calls for ML+DES proactive dispatch. |
| A: Fragapane et al. (2022) [7] | Industry 4.0 production networks | Analytical k-out-of-n model (21,870 scenarios) | 1.7x-2.0x flexibility gain; R_Q up to ~1.7; viable (R_pn < 1) at p=0.01 EUR/pc only if c_AMR <= 1,000 EUR/yr. | Strategic aggregate loop; no real-time dispatch or delays. |
| A: Hu et al. (2023) [19] | Heterogeneous warehouse AGVs | MILP + HDSTA + A* DB (FlexSim, Changsha data) | -13.62% completion time & -76.69% delay vs. sequential (50 runs); -3.44%/-7.27% time & >81% faster compute vs. PPA/HALNS. | Tasks known at interrupts; no consumption forecast. |
| A: Fatemi & Montazer (2025) [14] | 4-machine molding bin transport | ARENA DES (1-15 AMRs, 30% charge, +/-50% travel) | Bins/h: 1=79, 2=161, 3=238, 4=261, 5=268 (>90% util.), 6=269, 8-15=272 plateau. | Hypothetical specs; internal V&V only; static routes; no AI. |
| B: Kousi et al. (2019) [10] | 4-model automotive assembly (11 stations) | 3-level SOA + online search + Witness DES (RC rule) | (minRC<10, 1 box) -> (minRC<25, 3 boxes) raised util. 80.6%->89.17% & output 275,062->304,326 (MAU 65.05%->64.81%); at minRC<25, 1->3 boxes cut MAU 70%->64.81%. | Fixed 1.5 min cycle & travel; uncalibrated static RC rule. |
| B: Moretti et al. (2021) [11] | 23-station, 11-AMR car assembly | Python Mesa ABM (OFF-FA/TP, RT-TP/TPD) | OFF-FA vs. plant: 7.2 vs. 7.41 min (-2.8%), 258.1 vs. 270.9 m (-4.7%), 83.6% vs. 86.1% util. (-3.0%). | Only OFF-FA numerically benchmarked; fixed box trigger. |
| B: Adenipekun et al. (2022) [30] | Tactical ALFP (15 stations, 60 inst.) | MILP + Cut-and-Branch (Gurobi 9, BoL space) | 100% feasible (60/60) vs. 54/60 & 33/60; >=7.54% unit cost cut (7.56% VS, 7.54% VM); no-AGV +0.93%/+0.90% cost. | Deterministic tactical horizon; leaves stochastic demand open. |
| C: Vo et al. (2026) [1] | 18 Vietnam garment sewing lines | 2.4 GHz RF IoT (~15 USD/gw) + 500-tree RF | 99.4%/98.62% RF delivery; RF MAE 41.490, RMSE 63.173, sMAPE 5.16%, R^2 0.963 in 6.310 s (vs. LSTM 77.39 s); EOD 0.7%. | Aggregate cluster output only; no stock-out or AMR loop. |
| C: Jahan et al. (2026) [4] | Bangladesh RMG apparel sector | Narrative review + 6-stage AI roadmap | RMG >80% exports, ~60% female; I4.0 <40%; only 62% on-time raw materials in AI pilots; ~15-20% defect drop. | Secondary narrative review; zero AMR or calibration modeling. |
| D: Breiman (2001) [17] | UCI, synthetic & noise benchmarks | Forest-RI / Forest-RC, OOB convergence proof | 2.8% vs. 6.2% NB error on 1,000-bit test; ~40x faster than AdaBoost on zip-code; +1.8% vs. +43.2% under 5% noise. | Raw votes uncalibrated; no epistemic/aleatoric split. |
| D: Niculescu-Mizil & Caruana (2005) [15] | 8 binary problems (10 ML models) | Platt Scaling vs. Isotonic Regression (PAV) | RF shows mild sigmoidal distortion on 4/8 sets; isotonic matches/beats Platt at >=1,000 calibration samples. | Static offline benchmarks; no closed-loop control. |
| D: Van Calster et al. (2019) [16] | Risk prediction calibration (N=2M; 4,888) | 4-level calibration hierarchy & slope/intercept | AUC 0.776 flagged 206/1,000 vs. calibrated AUC 0.771 flagging 110/1,000; oCAD shift -1.04/0.63 refit to 0.00/1.02. | Clinical domain framing; no manufacturing DES tests. |
| D: Hüllermeier & Waegeman (2021) [18] | Supervised ML uncertainty theory | Aleatoric vs. epistemic decomposition survey | Formalizes ensemble variance dispersion & OOD shift detection evaluated via downstream decision utility. | Theoretical survey; no industrial dispatch implementation. |
| D: Kuhnle et al. (2021) [23] | 8-machine job shop (SimRLFab) | TRPO RL vs. FIFO / NJF heuristics | Agent 32: U=82.0%, alpha=0.73 (S1) and U=86.9%, alpha=0.47 (S2); irrelevant state spiked to 45M steps (~45 h). | Opaque black-box policy; compute-heavy; uncalibrated. |

## 6.4 Methodological Quality, Risk-of-Bias Appraisal, and Bibliographic Caveats

To evaluate evidentiary reliability across the 14 full-text PDFs—and align simulation credibility with Sargent's [33] verification and validation principles (applied in Section 7.9)—each study was appraised across five explicit criteria adapted from PRISMA 2020 risk-of-bias guidance and simulation/ML reporting standards: (C1) empirical or analytical grounding, (C2) verification, validation, and reproducibility, (C3) uncertainty, stochasticity, and calibration rigor, (C4) reporting completeness and internal consistency, and (C5) overall evidentiary weight.

Twelve studies in Clusters A–D provide high or moderate evidentiary weight grounded in peer-reviewed factory measurements, large-scale benchmarks, or formal proofs. By contrast, two newly integrated studies require explicit methodological downgrading. First, Fatemi and Montazer (2025) [14] carries high risk / low evidentiary weight for absolute numerical magnitudes because it relies on hypothetical, randomly generated machine cycle and bin-fill specifications, reports only internal consistency checks without external validation or stochastic replication confidence intervals, and contains an editorial defect on page 5 where the captions of Figure 1 and Figure 2 are swapped; consequently, [14] is cited strictly as an illustrative DES demonstration of fleet-size capacity plateauing. Second, Jahan et al. (2026) [4] is a non-systematic narrative review relying exclusively on secondary sector statistics, exhibiting extensive bibliography self-citation bias and reference-formatting inconsistencies, and offering zero coverage of AMR/AGV intralogistics or probability calibration; it is therefore restricted strictly to macro Bangladesh RMG motivation. Two additional bibliographic caveats are documented for traceability: the published PDF of Moretti et al. (2021) [11] prints the first author's surname with a typographical omission ("Emilio Morett" / "Morett et al.") on pages 1–2 and running headers, whereas the DOI metadata and archive bibliography verify "Moretti"; and Hu et al. (2023) [19] was published on January 9, 2023 while its registered DOI retains a 2022 year suffix (Table 5).

**Table 5. Methodological quality, risk-of-bias appraisal, and bibliographic caveats for the 14 appraised full-text studies.**

| Study | C1: Grounding | C2: V&V / Repro. | C3: Uncert. / Calib. | C4: Completeness | C5: Weight & Caveats |
| --- | --- | --- | --- | --- | --- |
| Fragapane et al. (2021) [6] | High (108 journals) | High (explicit protocol) | Moderate (notes gap) | High (full taxonomy) | High — Excludes conferences; 302->108 internal to [6]. |
| Fragapane et al. (2022) [7] | High (analytical proof) | Moderate (parametric) | Low (deterministic) | High (21,870 runs) | High — Strategic aggregate model; no dispatch dynamics. |
| Hu et al. (2023) [19] | High (Changsha plant) | High (50/150 runs) | Low (known tasks) | High (clear tables) | High — DOI carries 2022 suffix despite Jan 2023 pub. |
| Fatemi & Montazer (2025) [14] | Low (hypothetical specs) | Low (internal only) | Low (bounds only) | Low (Fig. 1-2 swapped) | Low (High Risk) — Illustrative fleet plateau only; no CIs. |
| Kousi et al. (2019) [10] | High (automotive case) | Moderate (1-yr DES) | Low (deterministic) | High (Table 1 metrics) | Moderate-High — Fixed cycle/travel; static RC rule. |
| Moretti et al. (2021) [11] | High (23-station plant) | High (OFF-FA vs. plant) | Moderate (failures) | Moderate (RT omitted) | Moderate-High — PDF typo 'Morett'; RT-TP/TPD unprinted. |
| Adenipekun et al. (2022) [30] | Moderate (60 instances) | High (0.35-0.37% gap) | Low (deterministic) | High (full breakdowns) | High — Tactical deterministic demand; flags stochastic gap. |
| Vo et al. (2026) [1] | High (18 sewing lines) | High (rolling-origin) | Low (point forecast) | High (Tables 1-3) | High — Aggregate output only; unencrypted RF polling. |
| Jahan et al. (2026) [4] | Low (secondary only) | Low (no protocol) | N/A (no model) | Low (self-cite bias) | Low / Contextual-Only — Bangladesh RMG motivation only. |
| Breiman (2001) [17] | High (UCI + proofs) | High (OOB/noise tests) | Low (uncalibrated) | High (DOI in archive) | High — Foundational RF; DOI absent inside PDF header. |
| Niculescu-Mizil & Caruana (2005) [15] | High (8 benchmarks) | High (learning curves) | High (Platt/Isotonic) | High (DOI in archive) | High — Static calibration; DOI absent inside PDF header. |
| Van Calster et al. (2019) [16] | High (N=2M; 4,888) | High (external val.) | High (4-level calib.) | High (STRATOS guide) | High — Clinical framing; transferable decision theory. |
| Hüllermeier & Waegeman (2021) [18] | High (math/theory) | N/A (survey) | High (aleat./epist.) | High (50 pp. survey) | High — Conceptual ML uncertainty foundation. |
| Kuhnle et al. (2021) [23] | High (SimRLFab) | High (ablations/seeds) | Low (no calibration) | High (open-source) | Moderate-High — Compute-heavy (45M steps); opaque. |

## 6.5 Cross-Study Synthesis, Methodological Taxonomy, and Research Gap Matrix

Synthesizing all 33 works across Clusters A–D exposes four concrete research gaps that define this investigation. First, the intralogistics and part-feeding literature solves tactical Border-of-Line optimization [30], fleet sizing [7, 13, 14], and threshold- or optimization-based real-time scheduling [9, 10, 11, 19], yet assumes consumption is either known or triggered by static inventory/RC thresholds rather than calibrated shortage probabilities. Second, garment automation and analytics demonstrate affordable AGV transport [5], low-cost RF sewing telemetry with fast Random Forests [1], and pressing Bangladesh RMG supply bottlenecks [4], yet no prior work couples sewing-line shortage forecasts with AMR dispatching. Third, ML and uncertainty theory provide noise-robust Random Forests [17], isotonic calibration [15], decision-threshold validation [16], and aleatoric/epistemic decomposition [18], while showing RL dispatching [23] is compute-heavy and uncalibrated—yet none integrates calibrated shortage risk into closed-loop AMR dispatching or tests whether it beats a strong adaptive deterministic lead-time rule. Fourth, prior studies rarely report negative or boundary conditions where AI fails (single-style lines, under-sized fleets, high delay variance). Consistent with Section 6.1, because Scopus and Web of Science were not searched, this gap synthesis is promising rather than novelty-certified.

**Table 6. Cross-study methodological taxonomy and RP / RQ / RO / research purpose gap matrix.**

| Cluster / Study | Domain & Method | RP | Prim. RQ | RQ1 | RQ2 | RQ3 | Prim. RO | RO1 | RO2 | RO3 | RO4 | RO5 | Purpose |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A: Fragapane et al. (2021) [6] | AMR intralogistics review | Yes | Yes | No | Yes | Yes | Yes | Yes | No | Yes | No | Yes | Yes |
| A: Fragapane et al. (2022) [7] | Analytical k-out-of-n network | Yes | No | No | Yes | Yes | No | No | No | No | No | Yes | Yes |
| A: Hu et al. (2023) [19] | Warehouse MILP + HDSTA | Yes | No | No | Yes | No | No | No | No | Yes | Yes | No | No |
| A: Fatemi & Montazer (2025) [14] | Molding ARENA DES (1-15) | Yes | No | No | Yes | No | Yes | Yes | No | No | No | Yes | Yes |
| B: Kousi et al. (2019) [10] | Automotive SOA + RC DES | Yes | Yes | No | Yes | Yes | No | Yes | No | Yes | Yes | No | No |
| B: Moretti et al. (2021) [11] | Automotive Mesa ABM | Yes | Yes | No | Yes | No | No | Yes | No | Yes | Yes | No | No |
| B: Adenipekun et al. (2022) [30] | ALFP MILP + Cut-and-Branch | Yes | No | No | No | Yes | No | No | No | No | Yes | Yes | Yes |
| C: Vo et al. (2026) [1] | Garment RF IoT + RF reg. | Yes | No | Yes | No | No | Yes | Yes | Yes | No | No | No | Yes |
| C: Jahan et al. (2026) [4] | Bangladesh RMG roadmap | Yes | No | No | No | No | No | No | No | No | No | No | Yes |
| D: Breiman (2001) [17] | Random Forest theory | No | Yes | No | No | No | Yes | No | Yes | No | No | No | Yes |
| D: Niculescu-Mizil (2005) [15] | Platt vs. Isotonic calib. | No | Yes | Yes | No | No | Yes | No | Yes | Yes | No | No | No |
| D: Van Calster et al. (2019) [16] | 4-level risk calibration | Yes | Yes | Yes | No | No | No | No | Yes | Yes | No | Yes | Yes |
| D: Hüllermeier (2021) [18] | Aleatoric/epistemic split | No | Yes | Yes | No | No | Yes | No | Yes | Yes | No | No | No |
| D: Kuhnle et al. (2021) [23] | TRPO RL (SimRLFab) | No | No | No | Yes | No | Yes | No | No | Yes | Yes | No | Yes |
| Contextual [2,3,5,8,9,12,13,20,21,22,24,25,26,27,28,29,31,32,33] | AGV/JIT/Textile/V&V base | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Present Study (Sec. 7-11) | DES + Isotonic RF + Risk | All | All | All | All | All | All | All | All | All | All | All | All |

### 6.5.1 Gap-to-Contribution Summary

Across the six core dimensions linking the Research Problem, Primary and supporting RQs, Primary and specific ROs, and Research Purpose, this study makes the following targeted contributions:

- **AI-based production prediction (RP, RQ1, RO2):** Advances beyond line-level output forecasting [1, 2] to workstation-level shortage-risk prediction prior to robot arrival.
- **Textile AGV/AMR transportation (RP, RO1, Purpose):** Extends low-cost fixed-path textile AGV demonstrations [5] and macro RMG barriers [4] to a verified discrete-event simulation of high-mix sewing material delivery.
- **AMR dynamic scheduling (Primary RQ, RQ2, RO3):** Replaces known-task MILP/heuristic scheduling [19, 20] and uncalibrated RL [23] with risk-prioritized predictive dispatching.
- **Starvation prevention (RQ2, RQ3, RO4):** Shifts from static RC/box thresholds [10, 11] and deterministic MILP fleet sizing [13, 30] to a calibrated probabilistic early-warning trigger tested against an adaptive deterministic lead-time baseline.
- **Prediction uncertainty (Primary RQ, RQ1, RO2–RO3):** Operationalizes calibration validation [15, 16] and aleatoric/epistemic decomposition [18] directly inside the dispatch cost threshold and dispersion ablation.
- **High-mix operating boundaries (RQ3, RO5, Purpose):** Quantifies both positive regimes and failure/parity regimes across product-mix levels [26, 27], delay probabilities, and fleet sizes [7, 14] to establish practical worthwhileness.

# 7. Methodology

## 7.1 Research design

The study is a controlled, replicated computational experiment. No physical robot is built and no human participants are involved. A virtual sewing floor and AMR fleet are simulated in Python as a discrete-event system. Four dispatching approaches (plus two ablations) are run on identical exogenous random inputs (common random numbers) across 12 scenarios, and paired differences are analysed statistically. Figure 1 shows the physical layout and Figure 2 the study pipeline.

![Figure 1](figures/fig_01.png)

**Figure 1.** *Simulated sewing floor: central store, eight workstations at 20–76 m, and an AMR corridor.*

![Figure 2](figures/fig_02.png)

**Figure 2.** *Study pipeline: simulator, state logging, roll-out labelling, calibrated random forest, risk-based dispatcher and evaluation.*

## 7.2 System description

**Component 1 — garment production system.** The floor has eight workstations. Each holds a stock of material pieces, consumes one piece per operation cycle, and has a style-dependent processing time. A workstation is *starved* (idle) whenever its stock is exhausted and no piece is in process. **Component 2 — autonomous mobile robots.** One to three AMRs carry one bundle of 24 pieces per trip from a central store to a workstation, at 0.6 m/s over a distance of 20 m (WS1) to 76 m (WS8). Each trip has a 15 s loading and a 10 s unloading time; each travel leg is multiplied by a log-normal factor with unit mean and coefficient of variation 0.15; and with probability *p*<sub>d</sub> a trip suffers an extra delay drawn from an exponential distribution with mean 90 s (traffic, obstruction, battery or safety stop). Each robot keeps its own availability status, and a station can have at most one delivery pending. To respect line-side space, a station is eligible for dispatch only if it holds at most 12 pieces. Each replication simulates one 8-hour shift, with initial station stock drawn uniformly from 6–24 pieces.

## 7.3 Garment styles and product-mix variability

Piece cycle times are log-normal with a style-specific mean and coefficient of variation (Table 7). Product-mix variability is controlled by three levels (Table 8). Style-change times at each station follow a Poisson process, and a new style is drawn uniformly from the allowed set, so that style changes create abrupt shifts in consumption rate.

**Table 7. Garment style parameters (cycle time per piece).**

| Style | S1 | S2 | S3 | S4 | S5 |
| --- | --- | --- | --- | --- | --- |
| Mean cycle time (s) | 35 | 50 | 28 | 65 | 42 |
| Coefficient of variation | 0.15 | 0.20 | 0.25 | 0.30 | 0.40 |

**Table 8. Product-mix variability levels.**

| Level | Styles in use | Mean time between style changes (per station) | Cycle-time CV multiplier |
| --- | --- | --- | --- |
| Low | S2 only (single-style line) | none | 1.00 |
| Medium | S1, S2, S3, S5 | 90 min | 1.00 |
| High | S1–S5 | 30 min | 1.25 |

## 7.4 Dispatching policies compared

The dispatcher is polled every 15 s and whenever a robot becomes free. If a robot is idle, eligible stations are screened by the policy and served in the policy's priority order, one robot per station. Table 9 summarises the policies; M1–M3 are the conventional baselines and M4 is the proposed contribution.

**Table 9. Dispatching policies.**

| Model | Trigger | Priority | Tuned parameter |
| --- | --- | --- | --- |
| M1 Kanban threshold | On-hand pieces ≤ R | Lowest stock first | R ∈ {4, 6, 8, 10, 12} |
| M2 Reactive request | On-hand pieces ≤ 3 (operator call) | Lowest stock first | none (fixed by definition) |
| M3 Deterministic time-to-stock-out | Slack = TTS − ETA ≤ m, where TTS = stock × recent mean cycle time and ETA = nominal delivery time × recent trip-time ratio | Smallest slack first | m ∈ {−60 … 420} s |
| M4a RF risk (uncalibrated) | Raw forest probability ≥ τ | Highest risk first | τ |
| M4b RF risk (calibrated) | Isotonic-calibrated probability ≥ τ | Highest risk first | τ, look-ahead Λ |
| M4c RF risk (calibrated + uncertainty) | Calibrated probability + κ·(tree dispersion) ≥ τ | Highest adjusted risk first | τ, κ, Λ |

M3 is deliberately strong: it uses the observed recent cycle time and the observed ratio of actual to nominal travel time, so it adapts to style changes and delays but treats the future as deterministic. Comparing M4 with M3 therefore isolates the value of the *probabilistic* treatment.

## 7.5 Predictive model

**Target.** For workstation *i* at time *t* with no delivery pending, the label is *y* = 1 if the stock-out occurs before a bundle dispatched at *t* would arrive, i.e. if *T*<sub>out</sub> < *D*; *T*<sub>out</sub> is the time to process the pieces on hand (plus the remainder of the current piece) and *D* is the delivery time, comprising any robot wait, loading and the stochastic travel time with possible delay. The model outputs *p* = P(*y* = 1 | **x**).

**Features.** Fourteen variables are available to the dispatcher at decision time (Table 10); they correspond to the draft's inputs (inventory, consumption rate, style, processing-time variability, AMR availability, travel time, pending deliveries) plus three derived or adaptive quantities.

**Table 10. Model input variables.**

| Input variable | Definition | Purpose |
| --- | --- | --- |
| inv | Pieces on hand at the workstation | Material remaining |
| obs_ct | Mean of the last five observed cycle times (s) | Speed of material usage |
| cv_obs | Coefficient of variation of recent cycle times | Processing-time variability |
| style0–style4 | One-hot indicator of current garment style | Production requirements |
| n_idle | Number of idle AMRs | AMR availability |
| eta_nom | Robot wait estimate + loading + nominal travel × trip ratio (s) | Estimated delivery time |
| pending | Number of deliveries pending in the system | Current workload |
| trip_ratio | Exponentially smoothed ratio of actual to nominal travel time | Observed delivery-time variability and delays |
| tts_obs, slack | inv × obs_ct, and tts_obs − eta_nom | Derived time-to-stock-out and lead-time slack |

**Training data and labels.** Line states are logged every 60 s from 162 simulated shifts run under mixed baseline policies across all mix levels, delay probabilities (0, 0.10, 0.25) and fleet sizes (1–3), restricted to states with at most 14 pieces on hand (the decision-relevant range). Because the counterfactual outcome (starving before a bundle that was not sent would arrive) is not observed, each state's label is generated by one independent Monte-Carlo roll-out of the station and delivery processes from that state, using the same stochastic model as the simulator. The label is then a Bernoulli draw whose success probability is the quantity the classifier must learn.

**Classifier and calibration.** A random-forest classifier [17] (100 trees, minimum leaf size 30, half the features tried per split) is trained on replication seeds 0–3 of the data; isotonic regression [15] is fitted to the forest output on separate calibration seeds; the final evaluation uses held-out seeds. Splitting by replication seed prevents leakage between neighboring states of the same shift. The tree-to-tree standard deviation σ of predicted probabilities is a cheap proxy for epistemic uncertainty [18]. The adjusted risk used by M4c is *p̃* = min(1, *p*<sub>cal</sub> + κσ).

**Look-ahead.** Because robots are shared, a greedy rule that evaluates risk only against an immediate delivery under-estimate the waiting time that will occur if other stations are served first. The dispatcher therefore adds a look-ahead allowance Λ (s) to the robot-wait term in *eta_nom* when it queries the model. Λ is tuned with τ and κ. **Dispatch rule:** station *i* is served when *p̃*<sub>i</sub> ≥ τ, highest *p̃* first. In decision-theoretic terms, if a false dispatch costs *c*<sub>FD</sub> and a starvation costs *c*<sub>S</sub>, the cost-minimizing threshold on a *calibrated* probability is τ* = *c*<sub>FD</sub> / (*c*<sub>FD</sub> + *c*<sub>S</sub>); this is the reason calibration matters, because the threshold is expressed in probability units.

## 7.6 Experimental design

**Table 11. Experimental factors and scenarios.**

| Factor | Levels | Scenarios |
| --- | --- | --- |
| Product-mix variability | Low, medium, high | 3 × 3 factorial at fleet = 2 (9 scenarios) |
| Delivery-delay probability p_d | 0, 0.10, 0.25 |  |
| AMR fleet size | 1, 2, 3 | High mix, p_d = 0.10, fleet = 1 and fleet = 3 (2 scenarios) |
| Out-of-range stress | p_d = 0.40 (never seen in training) | High mix, fleet = 2 (1 scenario) |

Each scenario is run for 30 replications (independent shifts). Within a replication, all policies see the same station cycle-time draws, style-change timelines, initial stocks and trip-noise sequences (common random numbers), so differences are attributable to the policy. Seeds are disjoint across roles: training data (5000+), tuning (1000–1003), evaluation (0–29), trade-off sweep (100–119) and the out-of-range classifier test (7000+). The tunable parameter of each policy is chosen on the tuning seeds to minimize a cost index

*J* = *S* + 0.1 · *Ī*   (1)

where *S* is starvation (minutes per station-hour) and *Ī* is time-average on-hand inventory (pieces). The weight is a modelling choice, which is why Section 8 also reports the full starvation–inventory trade-off curves.

## 7.7 Performance indicators

**Table 12. Performance indicators.**

| Indicator | Definition |
| --- | --- |
| Material starvation time | Total workstation idle time caused by lack of material, in minutes per station-hour and % of shift |
| Production throughput | Number of completed pieces per shift |
| AMR utilization | Robot busy time (loading, travel, unloading, return) as % of fleet time |
| Robot travel distance | Total round-trip distance travelled by the fleet (km per shift) |
| Average inventory | Time-average pieces on hand per workstation |
| Prediction precision | % of dispatches that were justified, i.e. the bundle arrived while the station held at most 8 pieces (including a stock-out) |
| False dispatch rate | 100 − precision: deliveries that arrived with more than 8 pieces still on hand (dispatched too early) |
| Late-arrival rate | % of deliveries that reached an already starved station |

## 7.8 Statistical analysis

Model quality is reported on held-out seeds by the area under the ROC curve (AUC), the Brier score [22], expected calibration error (ECE, ten equal-width bins) and the calibration slope and intercept [16]. Policy comparisons use paired differences across the 30 replications with t-based 95% confidence intervals, the Wilcoxon signed-rank test, Holm correction across the 12 scenarios for each comparison and metric, and Cohen's *d*<sub>z</sub> as an effect size. The analysis does not assume the AI policy wins; scenarios where it does not are reported.

## 7.9 Verification and validation

Following Sargent [33], the simulator was verified by (i) a conservation identity (initial stock plus delivered pieces equals final stock plus pieces started) on every checked run, (ii) a null-policy test in which no robot is ever dispatched, so throughput must equal the initial stock, (iii) a capacity test in which an effectively unlimited fleet must eliminate starvation, and (iv) a comparison of simulated AMR utilization with the analytical load (deliveries required × mean service time ÷ fleet). Results of these checks are in Section 8.1. **Operational validity** against a real factory was not possible, because no plant data were available; parameters are plausible engineering values and conclusions are therefore comparative (policy versus policy) rather than absolute.

## 7.10 Software and reproducibility

The simulator is pure Python with NumPy; the classifier uses scikit-learn 1.9.1, with SciPy 1.18.1 for statistics and Matplotlib 3.11.2 for figures. All runs are deterministic given the seeds. The complete code (simulator, model training, experiment runner, figure and table generation) is supplied with this manuscript.

# 8. Results

## 8.1 Simulator verification

All verification checks passed (Table 13). The conservation identity held on all 90 runs; with no dispatching, throughput equaled the initial stock exactly; an effectively unlimited fleet (50 AMRs) reduced starvation to 0.006 min per station-hour; and simulated AMR utilization matched the analytical load to within 0.24 percentage points.

**Table 13. Verification checks.**

| Check | Expectation | Outcome |
| --- | --- | --- |
| Conservation of pieces | Initial stock + 24 × deliveries = final stock + pieces started | 0 violations in 90 runs |
| Null policy (never dispatch) | Throughput = initial stock | Max absolute difference 0 pieces (30 runs) |
| Unlimited fleet (50 AMRs), Kanban R = 12 | Starvation ≈ 0 | Mean 0.006, max 0.039 min per station-hour |
| Analytical vs simulated AMR utilization (3 AMRs, p_d = 0) | Agreement | low: 41.4% vs 41.4%; medium: 56.4% vs 56.1%; high: 50.7% vs 50.7% |

## 8.2 Predictive model performance (RQ1, H1)

On held-out replication seeds (n = 68,467 states; shortage prevalence 29.2%) the random forest discriminates very well (AUC 0.992) and is already well calibrated before post-hoc correction (ECE 0.0024, slope 0.99). Isotonic calibration therefore changed little at the classifier level (Table 14, Figure 3). The deterministic slack rule has an AUC of 0.990, only slightly lower, which signals that the target is largely determined by the slack between time-to-stock-out and delivery lead time; the added value of a learned model is expected to be modest in this simulated setting.

**Table 14. Classifier performance on held-out seeds.**

| Model | AUC | Brier | Log loss | ECE | Cal. slope | Cal. intercept |
| --- | --- | --- | --- | --- | --- | --- |
| RF raw | 0.9920 | 0.0233 | 0.0856 | 0.0024 | 0.99 | 0.05 |
| RF isotonic-calibrated | 0.9920 | 0.0233 | 0.0855 | 0.0024 | 0.98 | 0.02 |
| Logistic regression | 0.9915 | 0.0259 | 0.1016 | 0.0162 | 1.00 | 0.13 |
| Deterministic slack rule (−slack) | 0.9899 | – | – | – | – | – |

![Figure 3](figures/fig_03.png)

**Figure 3.** *Reliability diagrams on held-out seeds: observed stock-out frequency against predicted probability, raw and calibrated random forest.*

**Effect of variability (H1).** Table 15 stratifies the held-out data. Brier score rises from 0.016 (low mix) to 0.027 (medium) and 0.026 (high), but AUC is flat between medium and high mix (0.990 vs 0.991). Delivery-delay frequency has a clean monotone effect: AUC falls from 0.998 to 0.985 and Brier doubles (0.016 to 0.032) as *p*<sub>d</sub> goes from 0 to 0.25. The calibration slope drifts from 1.22 (under-confident when there are no delays) to 0.89 (slightly over-confident at *p*<sub>d</sub> = 0.25) because the model can only infer the delay regime from the smoothed trip-time ratio. H1 is therefore **partially supported**: degradation is clear for delays, and present but non-monotone for product mix.

**Table 15. Held-out classifier quality by product-mix level and delay probability (calibrated forest).**

| Stratum | n | Prevalence | AUC | AUC of slack rule | Brier | ECE | Cal. slope |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mix: low | 19,724 | 20.2% | 0.995 | 0.994 | 0.0162 | 0.0016 | 1.00 |
| Mix: medium | 22,818 | 30.9% | 0.990 | 0.987 | 0.0268 | 0.0030 | 0.99 |
| Mix: high | 25,925 | 34.5% | 0.991 | 0.989 | 0.0257 | 0.0042 | 0.97 |
| p_d = 0 | 22,735 | 27.6% | 0.998 | 0.997 | 0.0157 | 0.0067 | 1.22 |
| p_d = 0.10 | 22,848 | 28.9% | 0.993 | 0.991 | 0.0224 | 0.0034 | 0.97 |
| p_d = 0.25 | 22,884 | 31.1% | 0.985 | 0.983 | 0.0319 | 0.0085 | 0.89 |

**Out-of-range stress test.** At *p*<sub>d</sub> = 0.40, a delay level never seen in training, discrimination fell to AUC 0.934 and the calibration slope to 0.91 (raw forest: 0.87), with the model slightly under-predicting risk (mean predicted 0.063 against observed 0.072). Calibration degraded gracefully but did not hold exactly, which argues for re-calibrating on recent data whenever the delay regime changes. Figure 4 shows that the forest relies mainly on the slack, inventory and time-to-stock-out features, i.e. on the same information a deterministic rule uses.

![Figure 4](figures/fig_04.png)

**Figure 4.** *Impurity-based feature importance of the random forest.*

## 8.3 Tuned dispatch parameters

Parameters were selected on the tuning seeds by minimizing *J* (Table 16). Among the three model-based variants, the calibrated forest without uncertainty bonus (M4b) had the lowest tuning cost (1.861 against 1.868 for M4a and 1.874 for M4c), and is therefore treated as the headline proposed model (Model 4) in what follows; M4a and M4c are reported as ablations. A look-ahead of Λ = 180 s was selected for all three, which is close to the typical time a robot is committed to another delivery (mean service time of roughly three minutes).

**Table 16. Selected policy parameters (tuning seeds 1000–1003).**

| Policy | Selected parameters |
| --- | --- |
| M1 Kanban | Reorder point R = 8 pieces |
| M2 Reactive | Operator call at 3 pieces (fixed) |
| M3 Time-to-stock-out | Safety margin m = 300 s |
| M4a RF raw | τ = 0.1, Λ = 180 s |
| M4b RF calibrated (headline) | τ = 0.05, Λ = 180 s |
| M4c RF calibrated + uncertainty | τ = 0.2, κ = 1, Λ = 180 s |

## 8.4 Policy comparison in the primary scenario (RQ2)

Table 17 reports all indicators for the primary scenario: high product mix, delay probability 0.10 and two AMRs. Starvation is low for every tuned policy because two robots can carry the load (utilization about 79%), but the reactive rule is clearly worse. The calibrated forest (M4b) cut starvation to 0.14 min per station-hour, from 0.29 under tuned Kanban (50% lower) and 2.20 under the reactive rule, and was statistically indistinguishable from the deterministic rule (0.15). Average inventory was 0.5 pieces higher than under Kanban. Kanban's precision of 100% is a by-construction artefact (its reorder point of 8 pieces equals the 8-piece precision threshold), so precision and false-dispatch rate are informative only for the model-based and deterministic rules. The absolute gain in output is small: about 18 additional pieces per shift (0.32%).

**Table 17. Primary scenario (high mix, p_d = 0.10, 2 AMRs): mean ± SD over 30 replications.**

| Indicator | M1 Kanban | M2 Reactive | M3 Time-to-stock-out | M4a RF raw | M4b RF calibrated | M4c RF cal.+unc. |
| --- | --- | --- | --- | --- | --- | --- |
| Starvation (min per station-hour) | 0.288 ± 0.183 | 2.197 ± 0.454 | 0.153 ± 0.113 | 0.196 ± 0.125 | 0.145 ± 0.115 | 0.207 ± 0.127 |
| Throughput (pieces per shift) | 5602 ± 183 | 5390 ± 157 | 5619 ± 182 | 5616 ± 182 | 5620 ± 182 | 5613 ± 181 |
| AMR utilisation (%) | 78.9 ± 2.5 | 75.2 ± 2.0 | 79.4 ± 2.6 | 79.2 ± 2.5 | 79.3 ± 2.6 | 79.1 ± 2.5 |
| Robot distance (km per shift) | 22.6 ± 0.7 | 21.5 ± 0.6 | 22.7 ± 0.7 | 22.7 ± 0.7 | 22.7 ± 0.7 | 22.7 ± 0.7 |
| Average inventory (pieces) | 16.3 ± 0.3 | 12.0 ± 0.2 | 17.2 ± 0.2 | 16.4 ± 0.2 | 16.9 ± 0.2 | 16.4 ± 0.2 |
| Deliveries per shift | 234.3 ± 7.8 | 224.0 ± 6.3 | 235.5 ± 7.7 | 234.9 ± 7.5 | 235.3 ± 7.7 | 234.7 ± 7.6 |
| Prediction precision (%) | 100.0 ± 0.0 | 100.0 ± 0.0 | 85.3 ± 2.7 | 95.1 ± 1.3 | 91.6 ± 1.8 | 95.1 ± 1.4 |
| False dispatch rate (%) | 0.0 ± 0.0 | 0.0 ± 0.0 | 14.7 ± 2.7 | 4.9 ± 1.3 | 8.4 ± 1.8 | 4.9 ± 1.4 |
| Late-arrival rate (%) | 7.1 ± 2.5 | 44.3 ± 5.2 | 3.8 ± 2.0 | 4.6 ± 2.0 | 3.8 ± 1.9 | 4.9 ± 2.1 |
| Cost index J | 1.923 ± 0.165 | 3.399 ± 0.436 | 1.874 ± 0.106 | 1.840 ± 0.119 | 1.833 ± 0.108 | 1.843 ± 0.119 |

## 8.5 Effects of product-mix variability and delivery delays (RQ1, RQ3)

![Figure 5](figures/fig_05.png)

**Figure 5.** *Starvation by product-mix level and delay probability (2 AMRs); bars are means with 95% confidence intervals, log scale. Bars below 0.003 min per station-hour are not visible.*

Starvation rises with both variability and delay for every policy (Figure 5, Table 18). Under a single-style line the tuned Kanban rule is already near-perfect (0.001 min per station-hour with no delays), and the model-based policies do not beat it on starvation; they only hold less stock (16.4 against 17.5 pieces at *p*<sub>d</sub> = 0.10). Once product mix varies, a fixed re-order point is a poor proxy for time-to-stock-out, and calibrated risk dispatching lowers starvation by 26–65% across the medium- and high-mix scenarios with two or three AMRs (Table 19). The relative advantage is largest when delays are absent and shrinks as delays increase, because delay variance eventually dominates what any dispatcher can anticipate.

**Table 18. Starvation (min per station-hour), mean of 30 replications, all scenarios.**

| Scenario | M1 Kanban | M2 Reactive | M3 Time-to-stock-out | M4a RF raw | M4b RF calibrated | M4c RF cal.+unc. |
| --- | --- | --- | --- | --- | --- | --- |
| Low, p_d=0.00, 2 AMRs | 0.001 | 0.168 | 0.003 | 0.009 | 0.006 | 0.011 |
| Low, p_d=0.10, 2 AMRs | 0.037 | 0.498 | 0.053 | 0.092 | 0.070 | 0.093 |
| Low, p_d=0.25, 2 AMRs | 0.082 | 0.869 | 0.105 | 0.191 | 0.141 | 0.186 |
| Medium, p_d=0.00, 2 AMRs | 0.165 | 2.260 | 0.048 | 0.089 | 0.058 | 0.098 |
| Medium, p_d=0.10, 2 AMRs | 0.594 | 3.009 | 0.301 | 0.378 | 0.315 | 0.391 |
| Medium, p_d=0.25, 2 AMRs | 1.383 | 4.283 | 1.066 | 1.141 | 1.017 | 1.123 |
| High, p_d=0.00, 2 AMRs | 0.091 | 1.536 | 0.033 | 0.053 | 0.033 | 0.061 |
| High, p_d=0.10, 2 AMRs | 0.288 | 2.197 | 0.153 | 0.196 | 0.145 | 0.207 |
| High, p_d=0.25, 2 AMRs | 0.718 | 3.141 | 0.491 | 0.571 | 0.497 | 0.600 |
| High, p_d=0.10, 1 AMR | 17.438 | 17.594 | 25.543 | 21.446 | 20.060 | 16.390 |
| High, p_d=0.10, 3 AMRs | 0.061 | 0.790 | 0.024 | 0.035 | 0.026 | 0.035 |
| High, p_d=0.40, 2 AMRs | 1.318 | 4.338 | 1.021 | 1.173 | 0.980 | 1.117 |

## 8.6 Paired comparisons with the conventional policies (H2, H4)

**Table 19. Paired differences, M4b minus comparator (negative = M4b better). Starvation in min per station-hour with 95% CI; J = starvation + 0.1 × inventory. Holm-adjusted Wilcoxon p-values in brackets.**

| Scenario | Starvation vs M1 | Inventory vs M1 | J vs M1 | Starvation vs M3 | J vs M3 |
| --- | --- | --- | --- | --- | --- |
| Low, p_d=0.00, 2 AMRs | +0.005 [+0.001, +0.009] (0.022) | -1.37 | -0.132 (<0.001) | +0.003 [-0.000, +0.007] (0.876) | -0.077 (<0.001) |
| Low, p_d=0.10, 2 AMRs | +0.033 [+0.019, +0.047] (<0.001) | -1.11 | -0.078 (<0.001) | +0.017 [+0.007, +0.028] (0.007) | -0.052 (<0.001) |
| Low, p_d=0.25, 2 AMRs | +0.059 [+0.037, +0.081] (<0.001) | -0.80 | -0.021 (0.010) | +0.036 [+0.025, +0.047] (<0.001) | -0.024 (<0.001) |
| Medium, p_d=0.00, 2 AMRs | -0.107 [-0.136, -0.078] (<0.001) | +0.89 | -0.018 (0.316) | +0.010 [-0.000, +0.021] (0.384) | -0.046 (<0.001) |
| Medium, p_d=0.10, 2 AMRs | -0.279 [-0.348, -0.209] (<0.001) | +0.87 | -0.192 (<0.001) | +0.014 [-0.009, +0.038] (1.000) | -0.040 (0.006) |
| Medium, p_d=0.25, 2 AMRs | -0.367 [-0.434, -0.299] (<0.001) | +0.68 | -0.298 (<0.001) | -0.049 [-0.112, +0.014] (1.000) | -0.082 (0.026) |
| High, p_d=0.00, 2 AMRs | -0.059 [-0.078, -0.040] (<0.001) | +0.44 | -0.015 (0.316) | +0.000 [-0.010, +0.010] (1.000) | -0.036 (<0.001) |
| High, p_d=0.10, 2 AMRs | -0.144 [-0.180, -0.107] (<0.001) | +0.54 | -0.089 (<0.001) | -0.008 [-0.035, +0.018] (1.000) | -0.041 (0.003) |
| High, p_d=0.25, 2 AMRs | -0.221 [-0.284, -0.157] (<0.001) | +0.54 | -0.166 (<0.001) | +0.006 [-0.043, +0.054] (1.000) | -0.023 (0.328) |
| High, p_d=0.10, 1 AMR | +2.622 [+2.206, +3.038] (<0.001) | -0.52 | +2.570 (<0.001) | -5.483 [-5.944, -5.021] (<0.001) | -5.378 (<0.001) |
| High, p_d=0.10, 3 AMRs | -0.036 [-0.049, -0.022] (<0.001) | +0.69 | +0.034 (<0.001) | +0.002 [-0.004, +0.009] (1.000) | -0.033 (<0.001) |
| High, p_d=0.40, 2 AMRs | -0.337 [-0.409, -0.266] (<0.001) | +0.53 | -0.284 (<0.001) | -0.041 [-0.099, +0.018] (1.000) | -0.054 (0.140) |

**Against Kanban,** M4b has significantly lower starvation in 8 of 12 scenarios (all medium- and high-mix scenarios with at least two AMRs, and the out-of-range stress scenario), but significantly *higher* starvation in the three single-style scenarios and with a single AMR. Its inventory is 0.4 to 0.9 pieces (about 3–6%) higher in the medium- and high-mix scenarios, so the clause of H2 requiring "equal or lower inventory" is not met there. The cost index *J*, which prices both, is significantly lower for M4b in 7 of 12 scenarios. Output is 0.08–0.82% higher in medium- and high-mix scenarios.

**Against the deterministic rule,** M4b's starvation is statistically indistinguishable from M3 in 9 of 12 scenarios (confidence interval includes zero), better in the under-sized fleet scenario, and worse in the single-style line with delays. *J* is significantly lower for M4b in 10 of 12 scenarios (by a wide margin in the under-sized fleet case), but in the adequately sized scenarios by only 0.02–0.08 units (about 1–4%). The probabilistic treatment therefore adds a small, consistent improvement in the combined cost, mostly through lower inventory, and does not materially cut starvation beyond what a well-tuned deterministic lead-time rule achieves. H4's expectation that the advantage over M3 grows with variability and delay is **not supported**: the difference is small and shows no upward trend in either factor.

## 8.7 Starvation–inventory trade-off

Because the policies sit at different operating points, Figure 6 sweeps each policy's main parameter in the primary scenario (20 fresh replications). All policies lie on nearly the same frontier. In the mid-range, around 15–17 pieces of average inventory, the Kanban curve lies above the others. Interpolating the Kanban curve at the inventory levels of the other sweeps, the deterministic rule achieves about 21–31% lower starvation at matched inventory in the 15–19-piece range, and the calibrated forest (M4b) about 24–46% in the 15–18-piece range, so the probabilistic rule keeps a small edge over the deterministic one on the frontier, although the two curves overlap within replication noise. This confirms that the apparent advantage over Kanban in Section 8.6 is not an artefact of operating at a different point of the trade-off, and that the difference between probabilistic and deterministic dispatch is second-order.

![Figure 6](figures/fig_06.png)

**Figure 6.** *Starvation–inventory trade-off in the primary scenario; each point is one parameter setting, 20 replications.*

## 8.8 Effect of robot fleet size (RQ2, RQ3, H4)

![Figure 7](figures/fig_07.png)

**Figure 7.** *Starvation by fleet size in the high-mix, p_d = 0.10 scenario (log scale).*

Fleet capacity dominates every dispatching effect (Figure 7). With one AMR the system is overloaded (utilization near 100%) and every policy starves stations for about 16–26 min per station-hour (27.32–42.57% of the shift); no dispatch rule can compensate. With two AMRs starvation is typically below about 1 min per station-hour (0.0–1.4 across mix and delay levels for the tuned policies), and with three it falls to 0.03–0.79, where the policies differ by less than a minute per station-hour even for the reactive rule. In the overloaded case the ordering is also unusual: M3 is worst (25.5), Kanban and the reactive rule are close (17.4), and the uncertainty-adjusted M4c is best (16.4). This supports the "disappears when under-sized" part of H4: the first design decision is fleet sizing [13], and dispatch intelligence only matters in the band where fleet capacity is adequate but not abundant.

## 8.9 Ablation: calibration and uncertainty (H3)

**Table 20. Ablation, paired differences in starvation (min per station-hour) and J. Negative values favour the first-named model.**

| Scenario | M4b − M4a starvation | M4b − M4a J | M4c − M4b starvation | M4c − M4b J |
| --- | --- | --- | --- | --- |
| Low, p_d=0.00, 2 AMRs | -0.002 | +0.050 * | +0.005 | -0.052 * |
| Low, p_d=0.10, 2 AMRs | -0.022 * | +0.038 * | +0.023 * | -0.041 * |
| Low, p_d=0.25, 2 AMRs | -0.049 * | +0.009 | +0.044 * | -0.020 |
| Medium, p_d=0.00, 2 AMRs | -0.031 * | +0.017 * | +0.040 * | -0.015 * |
| Medium, p_d=0.10, 2 AMRs | -0.063 * | -0.020 | +0.076 * | +0.031 |
| Medium, p_d=0.25, 2 AMRs | -0.125 * | -0.087 * | +0.106 * | +0.070 |
| High, p_d=0.00, 2 AMRs | -0.020 * | +0.027 * | +0.028 * | -0.028 * |
| High, p_d=0.10, 2 AMRs | -0.051 * | -0.006 | +0.062 * | +0.009 |
| High, p_d=0.25, 2 AMRs | -0.074 * | -0.031 | +0.103 * | +0.054 * |
| High, p_d=0.10, 1 AMR | -1.385 * | -1.358 * | -3.670 * | -3.567 * |
| High, p_d=0.10, 3 AMRs | -0.009 * | +0.040 * | +0.009 * | -0.046 * |
| High, p_d=0.40, 2 AMRs | -0.192 * | -0.146 * | +0.136 * | +0.097 |

* Holm-adjusted *p* < 0.05 (Wilcoxon signed-rank, 30 pairs).

Calibration lowers starvation relative to the raw forest in 11 of 12 scenarios (confidence interval below zero), by about 13–38% in the high-mix scenarios, but at a higher inventory, so its effect on *J* is mixed: better when delays are frequent (medium mix at *p*<sub>d</sub> = 0.25 and the stress scenario), slightly worse (by about 0.03–0.05) when delays are rare. The epistemic bonus κσ does not help consistently: M4c has a lower *J* than M4b in scenarios without or with rare delays and with one or three AMRs, and a higher *J* in the medium- and high-mix scenarios with *p*<sub>d</sub> ≥ 0.25 and in the stress scenario. H3 is therefore **partially supported for calibration and not supported for the uncertainty bonus** in the form tested here.

## 8.10 Summary of hypothesis tests

**Table 21. Outcome of each hypothesis.**

| Hypothesis | Verdict | Evidence |
| --- | --- | --- |
| H1 Variability degrades prediction | Partially supported | Monotone degradation with delay frequency (AUC 0.998 → 0.985); Brier rises from low to medium mix but is flat from medium to high; slope drifts outside 0.9–1.1 at p_d = 0 and 0.25. |
| H2 Calibrated dispatch beats Kanban/reactive at equal or lower inventory | Partially supported | Clearly better than reactive; lower starvation than Kanban in 8 of 12 scenarios and lower J in 7; but inventory is 0.4–0.9 pieces higher in medium/high mix. |
| H3 Calibration and uncertainty improve decisions | Partially / not supported | Calibration lowers starvation vs raw forest in 11 of 12 scenarios; the κσ bonus does not help consistently. |
| H4 Advantage over deterministic rule grows with variability/delay and vanishes when under-sized | Second part supported, first not | M4b − M3 starvation difference is not different from zero in 9 of 12 scenarios and shows no trend; with one AMR all policies fail. |

# 9. Discussion

## 9.1 Answers to the research questions

**RQ1 (variability and prediction).** Prediction stays accurate in all in-range conditions (AUC ≥ 0.98), but both discrimination and calibration weaken as delays become frequent and as the mix moves from a single style to several. The out-of-range delay frequency produced a further loss (AUC about 0.93), so calibration should be monitored and refreshed in operation [16].

**RQ2 (throughput, idle time and AMR utilization).** With an adequate fleet, predictive dispatching reduced starvation relative to Kanban by 26–65% in varied-mix scenarios, raising output by 0.08–0.82%, with AMR utilization and robot distance essentially unchanged (within about one percentage point and 0.3 km per shift in every scenario), because every bundle must still be delivered; the gain comes from *when* and *to whom* the robot is sent, not from fewer trips.

**RQ3 (when does AI help?).** It helps relative to Kanban when product mix varies and the fleet is adequate; it adds little when the line is single-style (Kanban already works), when delays are rare and the fleet is generous (all policies near zero), and it does not help at all when the fleet is under-sized. Relative to a strong deterministic time-to-stock-out rule, the benefit is marginal.

> **Answer to the primary research question**
> An uncertainty-calibrated machine-learning model can reduce material-starvation time in high-mix garment sewing lines compared with threshold-based and reactive replenishment, by roughly 26–65% against a tuned Kanban rule and by an order of magnitude against reactive requests, in this simulated setting. However, most of that benefit can also be obtained from a well-tuned deterministic lead-time rule that uses the same observed information, and the effect is dwarfed by the effect of having enough robots.

## 9.2 Interpretation and relation to the literature

The empirical results agree with prior assembly-line studies showing that real-time shop-floor information improves AMR part feeding [9, 10, 11], while extending those findings in two directions. First, whereas Kousi et al. [10] relied on a deterministic Remaining Cycles (RC) threshold (raising machine utilization from 80.6% to 89.17% across static 1–3-box sweeps) and Moretti et al. [11] relied on fixed box triggers, our paired comparisons demonstrate that a transparent, adaptive deterministic lead-time rule (M3) captures almost all the starvation-reduction benefit of calibrated Random Forest dispatching (M4b) without black-box opacity or multi-million-step reinforcement-learning overhead [23]. Second, fleet capacity dominates dispatch intelligence—corroborating both the fleet-sizing MILP emphasis of Ekim [13] and the ARENA capacity plateau reported by Fatemi and Montazer [14] (where throughput saturated at 5 AMRs / 268 bins/h, subject to that study's hypothetical and internal-only validation caveats), as well as the multi-shift cost-flexibility conditions derived by Fragapane et al. [7].

Sensitivity to product mix confirms Faccio's [27] finding that mix variety alters optimal feeding-policy selection, and explains why Kanban remains nearly unbeatable on a stable single-style line. Moreover, the modest 3–6% inventory increase (0.4–0.9 pieces) observed under M4b in varied-mix scenarios reflects the line-side space–inventory–transport trade-off formalized by Adenipekun et al. [30] under Border-of-Line capacity constraints, which our 12-piece eligibility cap enforces dynamically. Finally, from a garment-sector perspective, combining lightweight Random Forest probability estimation (extending the fast RF shop-floor telemetry of Vo et al. [1]) with discrete-event simulation directly addresses the capital and raw-material delivery constraints documented in Bangladesh's RMG industry [4]: factories can verify fleet requirements and dispatch rules digitally before committing capital.

The near-identical frontiers in Figure 6 have a simple explanation. The shortage event is largely determined by two observable quantities (time-to-stock-out and delivery lead time), so a deterministic rule that uses them, with a safety margin tuned to the variability, captures most of the achievable performance; the classifier's AUC advantage over the slack rule is only about 0.002. A learned probabilistic model could be expected to add more where hidden state matters (e.g. operator absence, machine breakdowns, bundle quality), which this simulator does not contain.

## 9.3 Practical implications for garment manufacturers

- **Size the fleet first.** In the tested line (8 stations, 24-piece bundles), one AMR was overloaded, two sufficed, and three removed nearly all starvation; no dispatch rule rescues an under-sized fleet.
- **Replace fixed reorder points by lead-time-aware triggers** when many styles run on the line. A rule based on observed cycle time and observed delivery time captures most of the gain at negligible implementation cost.
- **Use calibrated risk if delays are frequent or variable,** because the probability can be tied to an explicit cost ratio (τ* = *c*<sub>FD</sub> / (*c*<sub>FD</sub> + *c*<sub>S</sub>)) and because calibration reduces starvation in the delay-heavy scenarios.
- **Monitor calibration** and refresh the calibrator when the delay regime changes; out-of-range delays degraded calibration in the stress test.
- **Do not expect large absolute gains in a well-sized line:** starvation was already below about 1.4 min per station-hour (2.3% of time) for every tuned policy with an adequate fleet, so the economic value of prediction depends on the cost of idle time per operator-minute.

# 10. Limitations and Threats to Validity

- **No empirical validation.** Parameters are plausible engineering values, not measurements from a factory; the conclusions are comparative and should be re-examined with plant data (cycle-time logs, AMR trip logs) before deployment [33].
- **Labels come from the simulator's own stochastic model.** The classifier is trained to predict outcomes of the process that also generates the test data, which makes the target nearly deterministic (AUC ≈ 0.99) and probably flatters model-based approaches relative to real, noisier data.
- **Simplified logistics.** One depot, a single corridor, one bundle per trip, no battery or charging, no congestion or deadlock between robots, no operator-initiated priority requests, and no machine breakdowns.
- **Operational metrics.** Precision and false-dispatch rate are defined through an arrival-inventory threshold of 8 pieces; other thresholds would change those numbers. The cost index weights (0.1 per piece) are a modelling choice, mitigated by the trade-off analysis.
- **Tuning protocol.** Each policy was tuned on 16 shifts from four scenarios and then applied unchanged to all scenarios; a per-scenario tuning would favor all policies. The headline model variant was chosen on tuning seeds, not on the evaluation seeds.
- **Statistical scope.** Holm correction is applied across the 12 scenarios within each comparison and metric, not across metrics; effects are reported with confidence intervals and effect sizes, and large *p*-value contrasts should not be over-interpreted because 30 replications of a simulation can make trivial differences significant.
- **Uncertainty proxy.** Tree dispersion is only a rough epistemic-uncertainty measure; conformal or Bayesian alternatives [18] might behave differently.

# 11. Conclusion and Future Work

This study built and verified a discrete-event simulation of an AMR-fed, high-mix sewing line and compared three conventional dispatching policies with a calibrated random-forest risk dispatcher across 12 scenarios and 30 paired replications. Calibrated risk dispatching cut starvation by 26–65% relative to tuned Kanban in varied-mix lines with an adequate fleet and by far more relative to reactive requests, at slightly higher inventory and with little change in AMR utilization. It did not outperform a tuned deterministic time-to-stock-out rule in starvation, offered no advantage on single-style lines, and could not compensate for an under-sized fleet. The work therefore supports a nuanced position: *predictive, uncertainty-aware dispatch is worthwhile mainly where product mix and delivery times are variable and the fleet is adequate, and its marginal value over a good deterministic lead-time rule is small*.

By evaluating a computationally inexpensive classifier inside a verified simulation before any physical deployment, the study fulfills its broader purpose of testing practical worthwhileness for resource-constrained garment facilities [4]. Future work should (i) calibrate the simulator with real cycle-time and AMR trip data from a Bangladeshi garment plant [4], (ii) add battery management, multi-drop trips, congestion and operator-initiated priority requests, (iii) test conformal prediction intervals and online recalibration for epistemic uncertainty and regime change, (iv) compare with reinforcement-learning dispatchers [23], (v) quantify the economic value of avoided idle time and of fleet size in taka per shift, and (vi) run a pilot with a low-cost AGV platform [5] on a real line.

# Declarations

**Data and code availability.** The simulator, model-training and experiment scripts, random seeds, trained model file, and all result files are documented in Appendix D and supplied in the companion archive. Every figure and table in Section 8 is regenerated from those files.

**Ethics.** This study is purely computational and discrete-event simulation based; it involves no human participants, animals, or personal data.

**Funding.** This research received no external funding.

**Competing interests.** The authors declare no competing interests.

**Author contributions.** G. K. K. Prince, M. J. I. Sarker, and M. H. Rahman jointly conceptualized the study, designed the simulation and analytical framework, verified the experimental outputs, and reviewed and approved the final manuscript.

**Use of AI assistance.** AI-assisted tools were used to support simulation scripting, statistical verification, manuscript drafting, and structured literature synthesis. The authors independently verified all claims, quantitative results, and cited references and take full responsibility for the final manuscript.

# References

[1] C. D. Vo, T.-T. Nguyen, and D. A. Dang, “A low-cost IoT architecture with RF communication and data analytics for real-time productivity monitoring in garment manufacturing,” *iScience*, vol. 29, no. 1, Art. no. 114536, 2026. https://doi.org/10.1016/j.isci.2025.114536

[2] A. A. Imran, M. S. Rahim, and T. Ahmed, “Mining the productivity data of the garment industry,” *Int. J. Bus. Intell. Data Min.*, vol. 19, no. 3, pp. 319–342, 2021. https://doi.org/10.1504/IJBIDM.2021.118183

[3] A. Majumdar, H. Garg, and R. Jain, “Managing the barriers of Industry 4.0 adoption and implementation in textile and clothing industry: Interpretive structural model and triple helix framework,” *Comput. Ind.*, vol. 125, Art. no. 103372, 2021. https://doi.org/10.1016/j.compind.2020.103372

[4] S. N. Jahan, M. K. Ahmed, A. A. Rabbi, and S. Ahmad, “The role of AI in apparel manufacturing,” *Eur. J. Logistics, Purchasing Supply Chain Manag.*, vol. 14, no. 1, pp. 36–51, 2026. https://doi.org/10.37745/ejlpscm.2013/vol14n13651

[5] P. Pecev et al., “Exploring a cost-effective approach to AGV solutions: A case study in the textile industry,” *Automation*, vol. 6, no. 4, Art. no. 72, 2025. https://doi.org/10.3390/automation6040072

[6] G. Fragapane, R. de Koster, F. Sgarbossa, and J. O. Strandhagen, “Planning and control of autonomous mobile robots for intralogistics: Literature review and research agenda,” *Eur. J. Oper. Res.*, vol. 294, no. 2, pp. 405–426, 2021. https://doi.org/10.1016/j.ejor.2021.01.019

[7] G. Fragapane, D. Ivanov, M. Peron, F. Sgarbossa, and J. O. Strandhagen, “Increasing flexibility and productivity in Industry 4.0 production networks with autonomous mobile robots and smart intralogistics,” *Ann. Oper. Res.*, vol. 308, no. 1–2, pp. 125–143, 2022. https://doi.org/10.1007/s10479-020-03526-7

[8] T. Le-Anh and M. B. M. De Koster, “A review of design and control of automated guided vehicle systems,” *Eur. J. Oper. Res.*, vol. 171, no. 1, pp. 1–23, 2006. https://doi.org/10.1016/j.ejor.2005.01.036

[9] E. Tappia, E. Moretti, U. Mohring, and I. Adan, “Part feeding scheduling for mixed-model assembly lines with autonomous mobile robots: Benefits of using real-time data,” *Int. J. Comput. Integr. Manuf.*, vol. 38, no. 4, pp. 485–500, 2025. https://doi.org/10.1080/0951192X.2024.2380276

[10] N. Kousi, S. Koukas, G. Michalos, and S. Makris, “Scheduling of smart intra-factory material supply operations using mobile robots,” *Int. J. Prod. Res.*, vol. 57, no. 3, pp. 801–814, 2019. https://doi.org/10.1080/00207543.2018.1483587

[11] E. Moretti, E. Tappia, and M. Melacini, “Scheduling mobile robots in part feeding systems,” *in Proc. Hamburg Int. Conf. Logistics (HICL)*, vol. 31, Berlin, Germany: epubli, 2021, pp. 129–149. https://doi.org/10.15480/882.3979

[12] M. E. Biswas, M. Shahzamal, and M. D. Haque, “Machine learning approach to estimate requirements for target productivity of garments employees,” *in Proc. Int. Conf. Elect. Eng. Inf. Commun. Technol. (ICEEICT)*, Dhaka, Bangladesh, 2024. https://doi.org/10.1109/ICEEICT62016.2024.10534399

[13] P. Oğuz Ekim, “Integrated analysis of fleet sizing and time index scheduling for feeding autonomous mobile robot-based manufacturing systems,” *Machines*, vol. 14, no. 4, Art. no. 376, 2026. https://doi.org/10.3390/machines14040376

[14] K. Fatemi and M. A. Montazer, “Simulation of autonomous vehicle in manufacturing,” *in Proc. 10th North Amer. Int. Conf. Ind. Eng. Oper. Manag. (IEOM)*, Orlando, FL, USA, 2025, pp. 302–308. https://doi.org/10.46254/NA10.20250085

[15] A. Niculescu-Mizil and R. Caruana, “Predicting good probabilities with supervised learning,” *in Proc. 22nd Int. Conf. Mach. Learn. (ICML)*, Bonn, Germany, 2005, pp. 625–632. https://doi.org/10.1145/1102351.1102430

[16] B. Van Calster, D. J. McLernon, M. van Smeden, L. Wynants, and E. W. Steyerberg, “Calibration: the Achilles heel of predictive analytics,” *BMC Med.*, vol. 17, Art. no. 230, 2019. https://doi.org/10.1186/s12916-019-1466-7

[17] L. Breiman, “Random forests,” *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001. https://doi.org/10.1023/A:1010933404324

[18] E. Hüllermeier and W. Waegeman, “Aleatoric and epistemic uncertainty in machine learning: An introduction to concepts and methods,” *Mach. Learn.*, vol. 110, no. 3, pp. 457–506, 2021. https://doi.org/10.1007/s10994-021-05946-3

[19] E. Hu, J. He, and S. Shen, “A dynamic integrated scheduling method based on hierarchical planning for heterogeneous AGV fleets in warehouses,” *Front. Neurorobot.*, vol. 16, Art. no. 1053067, 2023. https://doi.org/10.3389/fnbot.2022.1053067

[20] S. Choudhury, J. K. Gupta, M. J. Kochenderfer, D. Sadigh, and J. Bohg, “Dynamic multi-robot task allocation under uncertainty and temporal constraints,” *Auton. Robots*, vol. 46, no. 1, pp. 231–247, 2022. https://doi.org/10.1007/s10514-021-10022-9

[21] D. A. Rossit, F. Tohmé, and M. Frutos, “A data-driven scheduling approach to smart manufacturing,” *J. Ind. Inf. Integr.*, vol. 15, Art. no. 100189, 2019. https://doi.org/10.1016/j.jii.2019.04.003

[22] T. Gneiting and A. E. Raftery, “Strictly proper scoring rules, prediction, and estimation,” *J. Am. Stat. Assoc.*, vol. 102, no. 477, pp. 359–378, 2007. https://doi.org/10.1198/016214506000001437

[23] A. Kuhnle, J.-P. Kaiser, F. Theiß, N. Stricker, and G. Lanza, “Designing an adaptive production control system using reinforcement learning,” *J. Intell. Manuf.*, vol. 32, no. 3, pp. 855–876, 2021. https://doi.org/10.1007/s10845-020-01612-y

[24] N. Boysen, S. Emde, M. Hoeck, and M. Kauderer, “Part logistics in the automotive industry: Decision problems, literature review and research agenda,” *Eur. J. Oper. Res.*, vol. 242, no. 1, pp. 107–120, 2015. https://doi.org/10.1016/j.ejor.2014.09.065

[25] D. Battini, N. Boysen, and S. Emde, “Just-in-Time supermarkets for part supply in the automobile industry,” *J. Manag. Control*, vol. 24, no. 2, pp. 209–217, 2013. https://doi.org/10.1007/s00187-012-0154-y

[26] J. Golz, R. Gujjula, H.-O. Günther, S. Rinderer, and M. Ziegler, “Part feeding at high-variant mixed-model assembly lines,” *Flex. Serv. Manuf. J.*, vol. 24, no. 2, pp. 119–141, 2012. https://doi.org/10.1007/s10696-011-9116-1

[27] M. Faccio, “The impact of production mix variations and models varieties on the parts-feeding policy selection in a JIT assembly system,” *Int. J. Adv. Manuf. Technol.*, vol. 72, no. 1–4, pp. 543–560, 2014. https://doi.org/10.1007/s00170-014-5675-0

[28] S. Emde and N. Boysen, “Optimally locating in-house logistics areas to facilitate JIT-supply of mixed-model assembly lines,” *Int. J. Prod. Econ.*, vol. 135, no. 1, pp. 393–402, 2012. https://doi.org/10.1016/j.ijpe.2011.07.022

[29] M. Alnahhal and B. Noche, “Dynamic material flow control in mixed model assembly lines,” *Comput. Ind. Eng.*, vol. 85, pp. 110–119, 2015. https://doi.org/10.1016/j.cie.2015.03.009

[30] E. O. Adenipekun, V. Limère, and N. A. Schmid, “The impact of transportation optimisation on assembly line feeding,” *Omega*, vol. 107, Art. no. 102544, 2022. https://doi.org/10.1016/j.omega.2021.102544

[31] H. D. Quoc, L. N. The, T. B. Quang, and P. H. Minh, “IoT-driven intelligent scheduling solution for industrial sewing based on Real-RCPSP model,” *Future Internet*, vol. 17, no. 2, Art. no. 56, 2025. https://doi.org/10.3390/fi17020056

[32] T. Qu et al., “IoT-based real-time production logistics synchronization system under smart cloud manufacturing,” *Int. J. Adv. Manuf. Technol.*, vol. 84, pp. 147–164, 2016. https://doi.org/10.1007/s00170-015-7220-1

[33] R. G. Sargent, “Verification and validation of simulation models,” *J. Simul.*, vol. 7, no. 1, pp. 12–24, 2013. https://doi.org/10.1057/jos.2012.20

# Appendix A. Simulation parameters

**Table 22. Fixed simulation parameters.**

| Parameter | Value |
| --- | --- |
| Workstations | 8, at 20, 28, 36, 44, 52, 60, 68, 76 m from the store |
| Shift length | 8 h (28,800 s); initial stock U{6,…,24} pieces per station |
| Bundle size / robot capacity | 24 pieces; one bundle per trip |
| AMR speed; load; unload | 0.6 m/s; 15 s; 10 s |
| Travel-time noise | Log-normal, unit mean, CV 0.15 (each leg) |
| Delay event | Probability p_d per trip; extra delay Exp(mean 90 s) on the outbound leg |
| Dispatch eligibility | No delivery pending and ≤ 12 pieces on hand |
| Dispatcher polling interval | 15 s and at every robot-free event |
| Cycle-time distribution | Log-normal; style means 35, 50, 28, 65, 42 s; CVs 0.15, 0.20, 0.25, 0.30, 0.40 (× 1.25 in high mix) |
| Mix levels | Low: S2 only, no changes; medium: S1,S2,S3,S5, mean 90 min between changes; high: S1–S5, mean 30 min |
| Precision threshold θ | 8 pieces on hand at arrival |
| Random forest | 100 trees, min. leaf 30, max. features 0.5, isotonic calibration on separate seeds |
| Cost index | J = starvation (min per station-hour) + 0.1 × average inventory (pieces) |

# Appendix B. Algorithms

**Algorithm 1 — dispatcher (called every 15 s and when a robot becomes free).**

```text
idle  <- robots with free_time <= now
elig  <- stations with no pending delivery and on_hand <= 12
if idle is empty or elig is empty: return
case policy:
  M1 Kanban:   cand <- {i in elig : on_hand[i] <= R};   order by on_hand asc
  M2 Reactive: cand <- {i in elig : on_hand[i] <= 3};   order by on_hand asc
  M3 TTS:      slack[i] <- on_hand[i]*obs_ct[i] - ETA[i];
               cand <- {i : slack[i] <= m};              order by slack asc
  M4 ML:       x[i] <- features(i, wait = Lambda);  p[i] <- forest(x[i])
               p[i] <- isotonic(p[i])  (M4b, M4c);  p~[i] <- min(1, p[i] + kappa*sd[i])
               cand <- {i : p~[i] >= tau};               order by p~ desc
for each (station i in cand, robot r in idle): dispatch(i, r)
```

**Algorithm 2 — label generation for one logged state (station i, time t).**

```text
T <- remaining time of current piece
for k = 1..on_hand:                      # pieces still to be processed
    update style by the station's Poisson style-change process
    T <- T + LogNormal(mu[style], sigma[style])
D <- wait*LogNormal(CV=0.3) + load + (d_i/v)*LogNormal(CV=0.15)
       + Bernoulli(p_d) * Exp(90 s)
label y <- 1 if T < D else 0              # stock-out before bundle arrives
```

# Appendix C. Tuning results

Tuning used 16 shifts per setting (low, medium and high mix at p_d = 0.10, and high mix at p_d = 0.25; two AMRs; seeds 1000–1003). Entries are the mean cost index J (lower is better).

**Table 23. Kanban reorder point and deterministic safety margin.**

| Policy | Parameter | J | Starvation (min/station-h) | Inventory |
| --- | --- | --- | --- | --- |
| M1 Kanban | R = 4 | 2.736 | 1.453 | 12.8 |
| M1 Kanban | R = 6 | 2.201 | 0.745 | 14.6 |
| M1 Kanban | R = 8 | 1.959 | 0.323 | 16.4 |
| M1 Kanban | R = 10 | 1.990 | 0.167 | 18.2 |
| M1 Kanban | R = 12 | 2.113 | 0.105 | 20.1 |
| M3 TTS | m = -60 s | 11.416 | 10.465 | 9.5 |
| M3 TTS | m = 0 s | 4.081 | 2.955 | 11.3 |
| M3 TTS | m = 60 s | 2.994 | 1.763 | 12.3 |
| M3 TTS | m = 120 s | 2.345 | 0.999 | 13.5 |
| M3 TTS | m = 180 s | 2.061 | 0.588 | 14.7 |
| M3 TTS | m = 300 s | 1.914 | 0.202 | 17.1 |
| M3 TTS | m = 420 s | 1.987 | 0.117 | 18.7 |

**Table 24. Calibrated forest (M4b): cost index J by threshold τ and look-ahead Λ.**

| τ \ Λ (s) | 0 | 90 | 180 | 270 |
| --- | --- | --- | --- | --- |
| τ = 0.02 | 2.497 | 1.905 | 1.900 | 2.020 |
| τ = 0.05 | 3.164 | 2.043 | 1.861 | 1.965 |
| τ = 0.1 | 3.698 | 2.231 | 1.867 | 1.933 |
| τ = 0.2 | 4.020 | 2.443 | 1.889 | 1.886 |
| τ = 0.3 | 4.306 | 2.709 | 1.985 | 1.910 |
| τ = 0.5 | 4.687 | 2.977 | 2.270 | 2.055 |

# Appendix D. Supplementary files

**Supplementary code and result artifacts.**

| File | Purpose |
| --- | --- |
| sim.py | Discrete-event simulator and dispatching policies |
| ml_train.py | State logging, roll-out labelling, random-forest training and calibration |
| ml_strat.py | Held-out classifier metrics by mix level and delay probability |
| run_eval.py | Parameter tuning, 12-scenario evaluation, trade-off sweep |
| stats2.py, vv.py | Paired statistics with Holm correction; verification checks |
| fig_static.py, fig_pipeline.py, fig_results.py | Figure generation |
| eval_results.json, ml_results.json, ml_strat.json, vv_results.json, stats2.json | Result files used in Section 8 |
