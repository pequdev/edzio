ACHERON ▩ Scientific Peer-Review Report
Companion to the complete Whitepaper v. 15, with the v. 16 addendum and review in § R.8–§ R.9 and the v. 17 addendum and review in § R.10–§ R.11
Prepared for Maciej Piernikowski ▩ 11 September 2026

**Review outcome ▩** Major conceptual revision was required. The corrected paper supplies a coherent classical probabilistic baseline and retains the original architecture, names, § numbering, mathematical display style, and ▩ notation. Quantum-like and metamathematical language is retained where it has a defined role; unsupported truth, independence, complexity, and legal guarantees are withdrawn.

**Review type ▩** A simulated seven-persona scientific review conducted through one AI-assisted analysis. The personas below are structured critical perspectives, not seven independent human reviewers, external endorsements, or completed laboratory studies.

**Finding count ▩** 199 recorded findings: 44 critical, 150 major, and 5 moderate. These include incorrect claims, missing assumptions, underspecified mechanisms, repository conflicts, and open validation/documentation requirements. They are not 199 independent experimental falsifications. Repeated instances of one defect are consolidated where useful; repository migrations are separately recorded because fixing the paper does not modify those specifications.

---

# § R.1. Scope and Evidence

The revision source is the latest supplied `ACHERON_08_Whitepaper___01_THEOREM.md`, v. 14, by Maciej Piernikowski. Its original SHA-256 is:

`010de9aea02615a4788f4e17bb7fa12ef778aa6348d0b0fed4f7300e0dfb0609`

The earlier supplied copies contain the same substantive paper; the latest removes an initial image placeholder. All 13 numbered sections and all 205 numbered headings were reviewed and retained in order. Titles were corrected where the original title itself made a false claim. Redundant prose and broken formatting were repaired; this is a complete revised paper, not a list of proposed edits.

GitHub was consulted through the connected repository at [pequdev/acheron-model, commit 1d89275c141ba33e9a76904ce6e62fbf92ca9153](https://github.com/pequdev/acheron-model/tree/1d89275c141ba33e9a76904ce6e62fbf92ca9153), dated 5 September 2026. The returned tree contains 190 TSV files and one Markdown file. Sixteen relevant files were inspected: the white paper, domain registry, legend, six Formalism mappings and FILTER, two roadmap tables, and selected DOM_24 topology, DOM_19 ontology, DOM_28 junction, and DOM_26 META specifications.

The repository review is scoped to those files. It does not assert that every row in the other tables has been audited. The inspected snapshot provides specifications and plans; it does not supply executable deployment code, calibration datasets, benchmark results, or the promised separate appendices.

Primary scientific, technical, and legal sources were checked for the relevant claims. Failed retrieval or incomplete metadata is recorded as uncertainty, not evidence that a citation is fabricated. The complete issue ledger below lists the findings identified within this review; it is not a guarantee that no further defect exists.

# § R.2. Multi-Persona Review Scenario

## Round 1 ▩ Specialist assessments

| Persona | Review question | Principal finding | Required revision |
|---|---|---|---|
| P1 — Mathematical logician | Do the formal theories, encodings, categories and proofs have their stated types and hypotheses? | Integer coding does not establish Gödel incompleteness; graph joins are not automatically subtopos inclusions. | Replace theorem analogies with conditional mathematical statements and typed graph constructions. |
| P2 — Bayesian statistician | Is there one coherent probability model, with valid normalization and dependence treatment? | The original evidence aggregation, variational Bayes-factor bound and joint-state factorization are not generally valid. | Normalize observation models, distinguish exact and approximate inference, and model shared sources explicitly. |
| P3 — Quantum-information reviewer | Does the operator formalism do what the paper claims? | Pure-state entropy is zero; diagonal observations cannot identify phase; periodic phase signs do not define finite windows. | Use diag(q) as the baseline and require independent validation for any phase-sensitive extension. |
| P4 — Forensic-methods reviewer | Are observations, extracted assertions, hypotheses and legal findings distinguishable? | Hard constraints can suppress authentic contradictory records; confidence and pattern labels overstate what is established. | Preserve evidence, type diagnostics, expose competing explanations and calibrate task-specific likelihoods. |
| P5 — Systems and privacy reviewer | Can the proposed storage, execution, custody and access properties be implemented and checked? | Keys, retention, token semantics, runtime assumptions and replay claims conflict or lack evidence. | Supply consistent storage layouts, enforcement requirements and reproducibility manifests. |
| P6 — Legal-use reviewer | Do the cited rules support the claimed admissibility and compliance conclusions? | Authentication, expert reliance, admissibility, privilege release and AI Act classification are conflated. | Make the intended use and jurisdiction explicit; withdraw universal legal guarantees. |
| P7 — Reproducibility and research-design reviewer | What has been derived, implemented, measured and independently tested? | Promised appendices and calibration evidence are absent; proposed tests are described as achieved validation. | Supply proofs and finite checks now, and define prospective empirical acceptance criteria. |

## Round 2 ▩ Cross-examination and resolution

| Challenge | Response considered | Resolution incorporated in v. 15 |
|---|---|---|
| P3: “Can the quantum-like notation remain after removing phase-based truth claims?” | P2: A diagonal density operator can encode the classical posterior exactly. | Retain the notation, distinguish pure and mixed states, and treat noncommutative extensions as unvalidated research. |
| P1: “Does adding more domains establish a theorem that false narratives collapse?” | P2: Only with discriminating observations, a fixed hypothesis family, controlled dependence and explicit probability assumptions. | Replace the universal 28-domain threshold with a conditional held-out evidence bound; no numerical deployment threshold is claimed. |
| P4: “Should an impossible-looking ledger or timeline be deleted from the inferential record?” | P2: The observation can be genuine while the reported assertion is erroneous or the world model is incomplete. | Separate observed records from latent-world constraints; preserve the discrepancy and its alternative explanations. |
| P5: “Is a source rank merely display policy or a probabilistic prior?” | P2: If it changes a likelihood or prior, it changes inference. | Canonical survivorship is display-only; any probabilistic reliability role must be explicit in the model. |
| P7: “Can a top-two action gap establish a confident conclusion?” | P2: Many weaker alternatives can dominate total probability. | Add exact mass formulas, tail-bound requirements and unknown-search status. |
| P5: “Do bounded depth and a resettable no-progress counter guarantee termination?” | P1: No; a finite-state controller can cycle. | Add a persistent epoch budget, deadline, time-bounded steps and guard priority. |
| P6: “Does preserving a hash or using a synthetic persona settle legal admissibility or exemption?” | P4/P5: It establishes only a particular provenance or implementation fact. | Separate technical checks, analytical interpretation and legal-use decisions. |

## Round 3 ▩ Simulated editorial decision

**Decision on v. 14 ▩** The paper's central claims require major revision. It should not be represented as an established theorem of forensic truth, a validated quantum method, or a certified legal/compliance architecture.

**Decision on v. 15 ▩** The rewritten baseline is materially more precise and reviewable. It can serve as a research specification with explicit proof obligations and open empirical questions. The new likelihood models, controller, triage score, and configuration map are specifications; their practical effectiveness is not established by this review.

The editorial choice is to preserve ACHERON's layered architecture and named components while changing their mathematical interpretation where necessary. This changes substantive claims, not merely grammar.

# § R.3. Principal Formal Corrections

The most consequential corrections can be read together:

| Topic | Corrected statement |
|---|---|
| Case uncertainty | $\rho_{\mathrm{cl}}=\operatorname{diag}(q)$ has $H_{\mathrm{vN}}=H(q)$; a pure $\rho_\psi$ has zero von Neumann entropy. |
| Observation model | $L_{d,o}(\gamma)=\sum_zC_d(o\mid z)p_d(z\mid\gamma)$, with exhaustive normalized outcomes. |
| Dependence | A coherent joint likelihood or conditional chain is required; neither commutation nor a covariance matrix alone establishes it. |
| Variational comparison | $\ln\mathrm{BF}_{a:b}=F_b-F_a+\epsilon_a-\epsilon_b$; the gap difference has no fixed sign. |
| Model averaging | Exact weights use $\pi_kp(o\mid M_k)$; variational weights are qualified approximations. |
| Action | $S=-\ln p(o,\gamma)$ includes the initial prior and every emission; MAP is distinct from evidence and marginals. |
| Concentration | $p(\gamma^\star\mid o)=[1+\sum_{\gamma\ne\gamma^\star}e^{-\Delta S_\gamma}]^{-1}$. |
| Contradiction | An explicitly interpreted inconsistent subset is not equivalent to low cosine similarity, destructive interference or intentional deception. |
| Constraint typing | History feasibility, observation discrepancies, custody failures and authorization controls have different consequences. |
| Control | Prioritized guards and a persistent finite epoch budget replace the unsupported entropy/finite-graph termination argument. |

The variational distinction follows the ordinary ELBO/KL relationship; the additional forensic conclusions do not follow from that relationship alone. [Blei, Kucukelbir and McAuliffe](https://arxiv.org/html/1601.00670v9)

The review also retained correct elements of v. 14: the KL/free-energy identity, the Bernoulli pairwise covariance/independence equivalence, the distinction between model averaging and evidence aggregation, and the policy of preserving raw evidence during synthetic tests. The source already states that persona labels are configuration conventions; the revision makes their operational map explicit rather than treating them as measured psychology.

The operator distinction follows standard density-operator and entropy definitions. The finite phase-window and diagonal-update counterexamples are supplied in the verification script. [Watrous, *The Theory of Quantum Information*](https://cs.uwaterloo.ca/~watrous/TQI/TQI.pdf)

# § R.4. Complete Finding Ledger

**Severity ▩** Critical = invalidates a central inference or a release/security guarantee. Major = substantive correction, missing premise, implementation conflict or validation gap. Moderate = documentation, metadata or formatting defect with more limited direct impact.

**Disposition ▩**

| Code | Meaning | Count |
|---|---|---|
| C | Incorrect statement corrected or removed in the revised paper | 102 |
| Q | Claim narrowed to its justified conditional or proposed scope | 20 |
| D | Missing mechanism replaced with an explicit new specification; empirical validation remains | 50 |
| O | Open external requirement, including repository migration, operative legal text, metadata or empirical artifacts | 27 |

Section references in this ledger identify v. 14's affected location unless the adjustment explicitly names a revised target. The same numbered location is retained in v. 15. For repository rows, Appendix G provides exact pinned file links and proposed migration details.

## F ▩ Formal logic, scope, and graph semantics

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| F01 | Critical | § 1.1; § 6.2.2 | The count of 28 domains is treated as a critical dimension that defeats false narratives. Domain count supplies neither independence nor identifiability. | Replace with a conditional evidence-accumulation proposition and explicit assumptions (§ 6.2.2; Appendix D.3). | Q |
| F02 | Critical | § 1.4; § 7.3 | Inconsistency, interference, surprise, and intentional falsehood are treated as equivalent mechanisms. Measurement and model errors provide counterexamples. | Separate inconsistency, model fit, sensitivity, and intent throughout. | C |
| F03 | Major | § 1.7–1.9 | System contribution and certainty claims exceed the supplied research evidence. No comparative study establishes practical advantage. | State research-proposal status and prospective validation requirements (§ 13.6; Appendix B). | Q |
| F04 | Critical | § 1.6; § 4.1; § 5.1.2 | Integer-encoded records are assumed to make the system an arithmetic theory subject to incompleteness. Encoding alone does not meet the theorem's hypotheses. | State effective axiomatization, consistency and arithmetic-strength conditions; remove claimed operational implication. | C |
| F05 | Major | § 4.1.2 | “Neither proved nor refuted” omits conflicting support and confuses a bounded failed search with formal independence. | Use four support states plus separate probabilistic status (§ 4.1.2). | C |
| F06 | Major | § 4.1.2; § 4.4 | Extracted assertions can be treated as unquestioned axioms of one classical theory, making inconsistent inputs explosive. | Separate reported claims from world assumptions and use bounded non-explosive checking. | D |
| F07 | Critical | § 4.1.3 | Cross-domain joins are said to resolve Gödel incompleteness. A join may add no relevant information or create new conflict. | Retain joins as an operational information operation; remove the theorem-based guarantee. | C |
| F08 | Major | § 2.4.3; § 4.1.3; § 9.0 | A domain identifier is treated as a subtopos and a row as the relevant categorical construction without a schema category. | Specify typed graph instances; make a presheaf extension conditional on an explicit construction. | D |
| F09 | Major | § 4.1.3 | General predicate classification is written as a closed truth-value map. The types differ. | Use χ_P:X→Ω for a subobject P↪X; reserve 1→Ω for closed truth values. | C |
| F10 | Major | § 4.1.3; § 9.6.1 | Graph joins and overlays are called functors or categorical inclusions without defined domains, morphisms, or preservation laws. | Use graph morphisms and validated anchor maps; uncertain identity remains an overlay. | D |
| F11 | Major | § 2.1.3 | Signature, authority rules, and invariants are combined as though one homogeneous logical axiom set; soft assumptions are conflated with hard axioms. | Use typed configuration tuples and distinguish hard assumptions from soft models. | D |
| F12 | Major | § 4.1.4 | Lazy-walk spectral claims are generalized beyond their reversible undirected assumptions. Directed graphs need not have real spectrum. | State the valid graph conditions, isolated-vertex handling, and heuristic status. | C |
| F13 | Critical | § 4.2.1 | Second-incompleteness conditions and the internal consistency predicate are underspecified. | State the usual strength and derivability assumptions; avoid the blanket software analogy. | C |
| F14 | Critical | § 4.2.2 | The claimed probability identity says self-certificates carry no information. It does not follow from Gödel's theorem. | Withdraw the identity and require a certificate-generation/trust model. | C |
| F15 | Critical | § 4.2.3; § 11.0 | An isolated referee is asserted to be a strictly stronger formal meta-system. Deployment separation proves no such inclusion or soundness. | Describe an isolated checker with limited permissions and explicit certificates. | C |
| F16 | Major | § 4.2.3; § 11.4 | Exogenous or human review implicitly closes verification regress or guarantees correctness. | Make human review accountable and fallible; retain independent validation obligations. | Q |
| F17 | Major | § 4.3 | Prime encoding lacks complete treatment of tuple length, codebook versions, missing values, and signed timestamps. | Supply injective length/version encoding and signed-integer map (§ 2.5.3; Appendix D.9). | D |
| F18 | Major | § 4.3; § 9.1 | Nominal Gödel codes and vector coordinates invite an unsupported numerical notion of semantic distance. | Separate syntax codes, embeddings, and real-world identity; define scalar coordinate operators only optionally. | C |
| F19 | Major | § 4.4.2 | Minimal and minimum inconsistency are conflated; background assumptions and certified minimality are not consistently specified. | Define inclusion-minimal inconsistent subsets relative to fixed satisfiable W; disclose search status. | C |
| F20 | Major | § 4.4.2 | Finite input is used to imply inexpensive or complete inconsistency enumeration. The number of subsets can be exponential. | Bound solver time, subset size and output; distinguish none found from none existing. | Q |
| F21 | Major | § 2.0; § 4.4; § 13.2 | Append-only provenance, runtime flow, arbitrary graph cycles, and impossible causal cycles are conflated. | Separate version-provenance DAG, runtime feedback, property graph and temporal constraints. | C |
| F22 | Major | § 5.3.1 | The union of theories is said to strictly enlarge the decided set while remaining incomplete, without excluding redundant theories or inconsistency. | State that unions may add nothing or become inconsistent; incompleteness requires its hypotheses. | C |

## J ▩ Jury aggregation and calibration

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| J01 | Major | § 3.0 | Latent correctness indicators are used as though available to the decision rule. | Distinguish observed votes Y_i from correctness X_i, which requires reference labels. | C |
| J02 | Major | § 3.0; § 3.1 | Every proposition is implicitly evaluated by all 28 domains. | Use a proposition-specific eligible set N(P)≤28 with abstention. | C |
| J03 | Critical | § 3.1 | Above-chance heterogeneous voters are claimed to improve majority accuracy monotonically as voters are added. | Give the 0.99/0.51/0.51 counterexample and retain a conditional Hoeffding bound. | C |
| J04 | Major | § 3.1 | Finite-size majority statements omit tie handling and parity qualifications. | Define strict majority, count ties separately, and qualify homogeneous claims. | C |
| J05 | Major | § 3.1 | An average competence merely greater than one half is treated as sufficient for asymptotic concentration without a rate condition. | Require a sufficient margin condition, such as a fixed positive lower margin. | C |
| J06 | Major | § 3.2 | Below-chance behavior and latent vote sign are interpreted too directly as malicious or false narrative construction. | Treat competence as task/distribution-specific; identify label-inversion non-identifiability. | C |
| J07 | Major | § 3.2.2 | Competence log-odds are used without a complete symmetric-error or asymmetric class-conditional model. | State the hypotheses, observed vote sign, priors, loss threshold, and error assumptions. | C |
| J08 | Critical | § 3.2.2; § 11.1.1 | A correctness covariance matrix is used as a general correction for dependent evidence likelihoods. | Require a joint generative model; covariance alone does not identify it. | C |
| J09 | Major | § 3.3.1 | The normal approximation lacks continuity correction and conditions supporting its use for 28 dependent indicators. | Correct the threshold; add applicability limits and a Cantelli bound. | C |
| J10 | Major | § 3.3.1 | Increasing variance is treated as universally lowering exact majority accuracy across arbitrary joint distributions. | Withdraw the universal monotonic claim; distinguish approximation from exact distribution. | C |
| J11 | Major | § 3.3.1–3.3.5 | Arbitrary covariance modifications or designed negative correlation are presumed feasible. | Require Bernoulli bounds, positive semidefiniteness and joint realizability; validate role diversity. | Q |
| J12 | Major | § 3.3.2 | Valid Bernoulli pairwise covariance/MI equivalence is overextended to mutual or conditional independence. | Retain the correct pairwise statement; add the XOR counterexample and conditional distinction. | C |
| J13 | Major | § 3.3.3; § 11.3.10 | A smaller information cut is treated as less dependence; merging all blocks defeats the criterion without changing dependence. | Use cut size as a partition diagnostic, not an epistemic invariant. | C |
| J14 | Major | § 3.3.4; § 10 | Different persona names or modality emphases are assumed to produce independent or anticorrelated errors. | Make diversity and incremental ensemble value empirical questions. | Q |
| J15 | Major | § 3.4 | Error-rate quantities mix extraction, identity, proposition classification, and end-to-end outcomes. | Separate tasks, populations, labels, proper scores, abstention and error severity. | D |
| J16 | Major | § 3.4 | Binomial intervals and covariance estimates overlook clustered cases, repeated sources and uncertain labels. | Use source/case-aware splits and uncertainty methods suited to the sampling design. | D |
| J17 | Major | § 3.4 | Point estimates crossing one half are used as if they reveal current subgraph competence; drift testing lacks a repeated-testing policy. | Gate on validation adequacy and uncertainty; specify sequential monitoring separately. | D |

## B ▩ Bayesian modeling and free energy

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| B01 | Critical | § 2.5.2; § 7.2 | Scalar extractor confidence or an indicator-based formula does not define a complete normalized multi-outcome likelihood. | Construct L through normalized latent-label and confusion kernels. | D |
| B02 | Major | § 2.5.2; § 9.7 | WER, FMR or another aggregate error rate is treated as a full observation model. | Require class/condition-specific outcome probabilities and uncertainty. | C |
| B03 | Major | § 7.2; § 13.1 | Missing, failed, censored, absent and multilabel observations lack distinct semantics. | Define exhaustive outcomes, observation opportunities and missingness/selection models. | D |
| B04 | Major | § 6.2.2; § 9.7 | Zero likelihood is attributed only to a kernel entry, while all evidentiary zeros/ones are governed by blanket confidence rules. | Distinguish structural support, prior exclusions, calibration uncertainty and model failure. | C |
| B05 | Critical | § 2.6.3; § 6.0.1 | A tensor product plus unspecified overlapping correlated blocks is presented as a valid joint state. | Use coherent factor models with shared variables and stated approximation/reconstruction. | D |
| B06 | Critical | § 6.2 | Variational factorization, observation independence and complete generative factorization are conflated. | Separate H1, H2 and H3; count shared prior/entropy terms once. | C |
| B07 | Critical | § 3.3; § 9.2 | Dependencies are said to arise only when joins create blocks, or disappear through a join. | Represent pre-existing shared sources and latent causes; joining does not remove dependence. | C |
| B08 | Major | § 6.2.1; § 11.1.1 | Independence conditional on a full history is treated as independence conditional on a coarse proposition. | Use the probability chain rule or establish independence under both compared hypotheses. | C |
| B09 | Major | § 6.2.1 | A composite alternative is called “false narrative” without a normalized distribution over alternatives. | Specify each proposition, nuisance/background model and denominator likelihood. | D |
| B10 | Critical | § 5.3.2; § 11.1.2 | Converged variational scores are treated too strongly as posterior model weights. Convergence need not remove approximation error. | Separate exact w_k from approximate weights with e^{-ε_k} bias. | C |
| B11 | Critical | § 6.2.3 | A difference of free-energy upper bounds is claimed to bound a log Bayes factor in one direction. | Give the exact gap-corrected identity and two-sided bounds when gaps are certified. | C |
| B12 | Major | § 5.3.2; § 11.1.2 | Competence odds are automatically used as Bayesian model priors. These are different quantities. | Require justified proper priors and prior sensitivity; no automatic conversion. | C |
| B13 | Major | § 5.1; § 10.1 | LLM evaluators are assumed to supply normalized history probabilities, free energies and model evidence. | Separate proposal agents from probabilistic components with defined estimators. | D |
| B14 | Major | § 5.3.2 | BMA does not fully constrain common observations, compatible targets and model duplication. | Fix snapshots and interpretations; prevent cloned models from gaining arbitrary prior mass. | D |
| B15 | Critical | § 5.3.3; § 11.1.3 | A reliability-based survivorship prior is said to have no evidential effect, while it resolves factual conflicts. | Use display-only ranking or put reliability explicitly into the generative model. | D |
| B16 | Major | § 5.2.3; § 9.2 | Every disagreement or topology update is said to increase posterior entropy. Realized Bayesian entropy can decrease or increase. | Separate within-model uncertainty, ensemble disagreement and expected information gain. | C |
| B17 | Major | § 4.1.4; § 6.1.3 | Entropy gradient, free-energy gradient, predictive variance and expected information gain are conflated. | Define proposition-specific EIG and a separate cost/risk objective. | C |
| B18 | Major | § 6.1.3 | An expected-free-energy decomposition is asserted without the preferences and conditional model needed for that identity. | Supply an explicit EIG-inspired objective; make preference-based EFE an optional derived extension. | D |
| B19 | Major | § 6.1.3 | Information-seeking alone is claimed to ensure complete exculpatory investigation. | Add a balanced review/search policy as a separate requirement. | Q |
| B20 | Major | § 6.3.1 | An arbitrary coarse graph is identified with a partial trace and described as information-preserving. | Use a pushforward distribution; reserve partial trace for a tensor decomposition and disclose lost information. | C |
| B21 | Major | § 6.3.2 | High entropy, missingness or variance alone establishes the value of refinement. | Estimate target-specific benefit/cost and acknowledge unavailable estimates. | D |
| B22 | Major | § 10.4 | Likelihood precision/power weights omit state-dependent normalization. | Normalize powered likelihoods or label generalized updating and avoid ordinary Bayes-factor claims. | C |
| B23 | Major | § 5.3.1 | The ensemble’s shared blind-spot region is described as automatically escalating, although a common error may produce no disagreement signal. | Treat residual blind spots as an empirical risk; add model-inadequacy status without claiming automatic detection. | Q |

## Q ▩ Quantum-like representation and phase claims

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| Q01 | Critical | § 1.2; § 6.0.1; § 7.1; § 11 | A pure-state density operator is assigned nonzero von Neumann uncertainty entropy. Every normalized pure state has entropy zero. | Use diag(q) for classical uncertainty and distinguish the optional pure state. | C |
| Q02 | Critical | § 7.2; § 9.2 | Commuting diagonal instruments are treated as proof of independent domains or errors. | Retain commutation only as an algebraic update property; show a correlated counterexample. | C |
| Q03 | Major | § 7.2 | Instrument completeness and zero-probability outcome handling are not consistently established. | Require Σ_oL_o(γ)=1 and explicit failure when the update denominator is zero. | D |
| Q04 | Critical | § 7.3; § 9.1 | Phases are supposed to change posterior history weights under diagonal-only likelihoods and projectors. Those observables do not identify phase. | Disable phase-based evidential updates in the classical baseline. | C |
| Q05 | Major | § 7.3.1 | Adding evidence amplitudes is used without a defined common basis, normalization, or relation to Bayesian evidence combination. | State the narrow complex-amplitude identity and require a separately validated extension. | C |
| Q06 | Major | § 7.3.1 | Interference cross terms are assumed between distinct orthogonal history basis vectors. Their norm cross terms vanish. | Clarify orthogonality and the observable/transformation required for interference. | C |
| Q07 | Critical | § 7.3; § 9.1.1 | The symmetric semantic expression θ(1−cos) is called a difference of scalar phases. It generally violates antisymmetry and cycle consistency. | Replace it with a nonperiodic similarity kernel used only for ranking. | D |
| Q08 | Major | § 7.3; § 9.6 | Cosine dissimilarity is called a metric without qualification. | Use normalized-vector Euclidean distance in the optional kernel; keep nominal codes separate. | C |
| Q09 | Critical | § 7.3; § 9.1.2 | A cosine sign is treated as equivalent to membership in a finite temporal window. Periodicity provides immediate counterexamples. | Use an explicit interval/window predicate; retain a counterexample at Δt=4w. | C |
| Q10 | Major | § 7.3; § 9.1.1 | A semantic phase term shifts a claimed purely temporal sign boundary; one edge can be evaluated under several pattern frequencies. | Version relation-specific windows and avoid a single evidential edge phase. | D |
| Q11 | Major | § 7.3 | Absolute epoch-based phase arithmetic mixes units and can incur avoidable precision loss. | Use typed time differences/intervals and positive bandwidths in the baseline. | D |
| Q12 | Critical | § 7.3.2 | Random-phase decoherence is claimed to erase false-history probability. It can remove off-diagonals while preserving every diagonal weight. | Withdraw falsehood-elimination interpretation. | C |
| Q13 | Critical | § 7.3.2; § 9.1.2 | Amplitude cancellation is labeled a minimal inconsistent subset or proof of contradiction. No logical entailment follows. | Require typed predicates and an actual inconsistency check. | C |
| Q14 | Major | § 7.3.1; § 7.3.3 | Normalization after zero amplitude sum or zero-mass feasibility projection is undefined. | Return support failure/empty-model status; no fabricated collapsed state. | C |
| Q15 | Major | § 7.1; § 8.1 | Quantum-like representation is described as carrying additional useful forensic information without identification or validation. | State that the baseline adds no phase information; define research requirements for any extension. | Q |

## A ▩ Forensic action and Decalogue constraints

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| A01 | Critical | § 8.3 | The path action omits the initial prior and/or terminal observation in its stated indexing. | Use the full normalized initial, emission and transition factorization. | C |
| A02 | Critical | § 8.3 | A posterior state probability is substituted for an emission likelihood, creating circular or duplicated use of observations. | Use p(o_t\|g_t), not q(g_t\|o_t), in the generative joint. | C |
| A03 | Critical | § 8.3; § 9.7 | An edge confidence is both an observation score and a transition cost without normalization or dependence accounting. | Define normalized transitions and account for each source observation once. | C |
| A04 | Critical | § 8.3; § 9.1.1 | Minimum-cost path computation is claimed to produce marginal probabilities and model evidence. | Separate MAP/max-product from sum-product/marginalization. | C |
| A05 | Major | § 8.1; § 8.3 | Negative log posterior is equated directly with negative log joint, omitting log Z. | Restore the normalization constant and distinguish joint action from posterior surprisal. | C |
| A06 | Major | § 8.1 | Stationary action is treated as a minimum principle and a physical Hamiltonian identity. | Use discrete MAP optimization; qualify any physical analogy. | C |
| A07 | Major | § 8.3 | Variational optimization is equated with selecting one MAP path regardless of variational family. | Keep distribution optimization and MAP selection separate. | C |
| A08 | Major | § 8.3; § 11.3 | A selected feasible history is assumed to exist because the representation is finite. | Require nonempty feasible support with positive joint probability; report ties and failure. | C |
| A09 | Major | § 8.3 | Constraint projection and constrained-prior model evidence are not distinguished. Data-dependent filtering can alter the comparison. | Normalize a predeclared constrained prior or label posterior conditioning as a new analysis. | D |
| A10 | Major | § 8.3; § 11.1.2 | A mixture over whole models can be confused with averaging each step's transition kernel. | Introduce a fixed global model index and the log-sum-exp mixture action. | D |
| A11 | Critical | § 8.3; § 11.4 | A top-two action gap is used to certify posterior concentration without accounting for many alternatives. | Report alternative mass or tail bounds; give the 100-runner-up counterexample. | C |
| A12 | Major | § 11.3.0 | All ten invariants are given one projection interpretation despite different types and enforcement consequences. | Separate history constraints, observation diagnostics, and system controls. | D |
| A13 | Major | § 11.3.0 | All constraints are called polyhedral or invariant hyperplanes, including Euclidean cones and discrete checks. | Use accurate geometry or omit unneeded geometric claims. | C |
| A14 | Major | § 11.3.0 | Satisfiability of the empty record is claimed to establish case-level feasibility. | Check actual support and disclose infeasibility. | C |
| A15 | Major | § 11.3.0 | Adding constraints is said to imply a particular refutation outcome or an incompleteness result. | State only feasible-set monotonicity; posterior changes require recomputation. | C |
| A16 | Critical | § 11.3.1 | The timestamp tolerance inequality is claimed equivalent to acyclicity and global causal feasibility. | Use latent time difference constraints; the old rule admits an equal-time cycle. | C |
| A17 | Critical | § 11.3.2 | Bytes, money and arbitrary partial observations are subjected to unconditional conservation. Copying, credit and missing sources violate the premise. | Define boundaries, sources/sinks, transformations, units and residual models. | D |
| A18 | Major | § 11.3.3 | Custody failure is typed as an ordinary world-history constraint despite artifact quarantine semantics. | Treat it as an artifact/system control without discarding every factual hypothesis. | C |
| A19 | Critical | § 11.3.4 | Finite-tolerance non-bilocation omits v_max ε_t and is falsely called a corollary of the motion bound. | Restore the travel term and physical-identity assumptions. | C |
| A20 | Major | § 11.3.4–11.3.5 | Account identity, remote access, clock intervals and transport uncertainty are treated as a single known physical trajectory. | Model identity alternatives and joint time/position feasibility. | D |
| A21 | Critical | § 11.3.6 | Unbalanced or incomplete observed ledgers are hard-filtered, potentially excluding the very anomaly being investigated. | Preserve observations; restrict hard equilibrium to justified complete accounting scope. | D |
| A22 | Major | § 11.3.6 | Intercompany amounts are equated without aligned periods, recognition, currency and adjustments. | Require an explicit reconciliation model. | D |

## S ▩ Data architecture, custody, privacy, and numerical implementation

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| S01 | Major | § 2.2.1 | Durable ingestion is described without finite buffer, quota or backpressure limitations. | State capacity, overflow/retry behavior and measured load limits. | Q |
| S02 | Major | § 2.0; § 2.6.4 | Audit-chain serialization, concurrent append ordering and the interval before anchoring are not fully specified. | Use domain-separated length-delimited encoding, sequencing/Merkle rules and explicit anchor exposure. | D |
| S03 | Major | § 2.2.4 | Dual hashes are treated too strongly as independent proof of authenticity or event time. | Separate byte integrity, source authenticity, signed assertions and clock provenance. | C |
| S04 | Major | § 2.3.2 | Confidential-computing products, HSM key release and attestation are treated as interchangeable or self-proving. | Require one verified service/hardware/API configuration and threat model. | Q |
| S05 | Critical | § 2.3.3; § 9.4.1 | Masking is claimed to preserve graph coordinates, degree and posterior probabilities generally. | State that masking changes available information and may change topology and inference. | C |
| S06 | Critical | § 2.3.3 | Conditional independence through a masked input is used as a privacy guarantee. It says nothing about what the supplied view reveals. | Separate statistical Markov chains from information-flow and reidentification assessment. | C |
| S07 | Major | § 9.4.1 | Deterministic cross-domain tokens are treated as universally safe identifiers. They leak equality/frequency and can enable cross-case linkage. | Use authorized scopes, key separation and derived-linkage review. | D |
| S08 | Major | § 2.6.4; § 9.5 | Application append-only behavior is equated with immutable storage under all administrators and failure modes. | Specify permissions, retention, backups, verification and the administrative threat model. | Q |
| S09 | Major | § 2.6.4; § 9.4.2 | Legal-hold expiry is treated as permitting arbitrary reversal of a locked retention policy. | Separate hold release, retention expiry and irreversible lock constraints (Appendix F). | C |
| S10 | Major | § 2.6.4; § 13 | A tombstone is treated as sufficient erasure or disposition. | Track payloads, replicas, backups, indices, embeddings, exports and residual copies. | D |
| S11 | Major | § 2.7.3; § 9.5 | Performance isolation is stated as zero dependence on reasoning load. Shared resources and quotas remain. | Replace with a measured latency SLO conditional on a workload envelope. | Q |
| S12 | Major | § 2.7.2 | O(34) parameter binding is generalized to end-to-end constant-cost agent initialization. | Separate configuration binding from model loading, retrieval, cache and allocation cost. | C |
| S13 | Critical | § 2.6.3; § 7.1; § 9.3 | Linear storage/inference claims ignore dense-state dimensions, shared variables and treewidth. | State probability-vector versus density-matrix cost and factor-dependent inference complexity. | C |
| S14 | Major | § 9.3.1 | Event time, valid time and belief/transaction time are mislabeled or collapsed; acquisition/landing provenance is incomplete. | Separate the clocks and append versioned validity changes. | D |
| S15 | Major | § 9.3 | The core/extension schema lacks sufficient case, observation, extraction, assertion and source-span identity for replay and deduplication. | Add a required versioned envelope while retaining SVO_Core/SVO_Ext. | D |
| S16 | Critical | § 9.3.2 | The proposed interleaved edge key lacks the parent's required ordered key prefix. | Give a consistent parent/child key layout with logical source-node mapping. | C |
| S17 | Major | § 9.3.2 | Adjacency co-location, one remote target hop, and hotspot avoidance are guaranteed independent of data size and workload. | Qualify physical locality, high-degree nodes, sharding tradeoffs and benchmarking. | Q |
| S18 | Major | § 9.3.3 | BigQuery BIGNUMERIC is treated as a universal Spanner type; drift scores are typed as epoch timestamps. | Use platform-specific decimals, typed durations/scores, ranges and conversion checks. | C |
| S19 | Major | § 9.4.3 | Exactly-once delivery or processing is equated with exactly-once evidential updates and external side effects. | Specify stable observation IDs, transactional sinks and replay/idempotency behavior. | D |
| S20 | Major | § 9.4.3 | Watermarks are treated as eliminating all late data and revisions. | Define bounded lateness policy and append superseding analytical results. | D |
| S21 | Major | § 2.6.2; § 5.1.3 | A database snapshot is assumed to freeze external objects, indexes, APIs and model services. | Require a manifest identifying every input version. | D |
| S22 | Major | § 9.6 | ANN search is said to create embeddings and guarantee sublinear query cost. | Separate embedding generation from approximate retrieval and measure recall/runtime. | C |
| S23 | Major | § 9.6.1 | High cosine similarity or a short time window is treated as sufficient identity evidence. | Use calibrated candidate linkage with base-rate, multiplicity, identity-transfer and shared-account alternatives. | D |
| S24 | Major | § 9.6.1 | Excluding direct whistleblower similarity is claimed to make unmasking impossible. Indirect graph and metadata paths remain. | Extend protected-source controls to derived linkage and residual disclosure risk. | C |
| S25 | Major | § 9.6.1 | A biometric hash is implicitly usable as an approximate matching representation. Ordinary cryptographic hashes do not preserve similarity. | Specify an authorized biometric matching scheme separately from integrity digests. | C |
| S26 | Major | § 9.7; § 13.3 | Missing observations are assigned uniform/maximal uncertainty regardless of prior and selection mechanism. | Preserve the prior when absence is uninformative; model informative missingness explicitly. | C |

## C ▩ Agent design, sensitivity metrics, and controller

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| C01 | Major | § 10.0 | The finite-strategy existence justification is not matched to the unspecified continuous belief family μ; finite payoff and attainment conditions are absent. | Specify strategy domains and loss finiteness; distinguish sup/inf, attained extrema and any equilibrium claim. | C |
| C02 | Major | § 10.0; § 11.2 | The perturbation maximizing free energy is assumed to maximize posterior sensitivity or deception success. | Define the tested loss and optimize/report the corresponding objective. | C |
| C03 | Major | § 10.3 | Synthetic edits conflate changes to observations, changes to world histories and changes to protected hashes. | Define attack capabilities and separate integrity attacks from feasible alternative histories. | D |
| C04 | Major | § 10.4 | The “Psychodynamic Tensor Model” supplies six hyperparameters but no additional operative tensor structure. The source calls theory labels naming conventions, so the actual requirement is a defined policy map. | Retain the legacy name and axis notation; state operational vector semantics. | C |
| C05 | Major | § 10.4 | A complete published Φ map is claimed but the referenced appendix is absent. | Supply an explicitly new experimental map and manifest contract (Appendix A). | D |
| C06 | Major | § 10.4; § 10.6.3 | PRI=1 is said to create a prior no evidence can move, despite a finite concentration parameter. | Distinguish finite prior concentration from zero support or an explicitly frozen policy. | C |
| C07 | Major | § 10.1.3; § 10.5.3 | PRI=0 is equated with absence of assumptions, perpetual maximal uncertainty, or unconstrained information pursuit. | Define uniformity relative to a finite selected support and retain costs/authority/budgets. | C |
| C08 | Major | § 10.5–10.6 | Illustrative profile values and modality emphasis are presented as operationally meaningful without calibrated mappings or numerical modality vectors. | Retain inherited vectors as proposed settings; require validation and full manifests. | Q |
| C09 | Major | § 10.6.2 | Synthetic “panicked-actor” and System-1 descriptions have no supplied behavioral-model evidence; they should remain scenario labels rather than explanatory claims. | Use generic test-policy descriptions without fitting or inferring real-person traits. | Q |
| C10 | Major | § 11.2 | The “Topological Tension Tensor” is a scalar norm, and the graph-gradient shorthand is undefined. | Define a scalar RMS sensitivity over explicit predicates and per-edge localization. | C |
| C11 | Major | § 11.2 | An unnormalized Euclidean norm varies with graph size and attacker-added irrelevant edges. | Normalize over a fixed, nonempty predicate set and type empty comparisons explicitly. | D |
| C12 | Major | § 11.2 | The largest sensitivity found in a bounded attack search is treated as the worst possible attack or a robustness certificate. | Identify it as a lower bound on the searched-set supremum; disclose coverage. | C |
| C13 | Major | § 11.2 | High sensitivity is said to mean missing evidence or proximity to fiction; failed attacks are treated as security evidence without scope. | Report model instability within the declared test family and alternative explanations. | C |
| C14 | Major | § 11.2 | Optional Forman–Ricci curvature has unsubstantiated diagnostic meaning and universal cost claims. | Treat it as a descriptive optional statistic requiring an algorithm and validation. | Q |
| C15 | Critical | § 11.4 | EII multiplies entropy by sensitivity, so one zero can hide severe uncertainty in the other component. | Use a disclosed component vector and proposed maximum-based triage score plus separate release gates. | D |
| C16 | Critical | § 11.4 | EII divides by S_ref=min S, which can be zero and changes under a harmless additive action constant. | Retire absolute-action normalization; use probability/entropy-based components and qualified gaps. | C |
| C17 | Major | § 11.4 | Empty support, singleton support, unknown runner-up, omitted mass and unavailable metrics lack complete semantics. | Add explicit statuses and mandatory review for required unavailable quantities. | D |
| C18 | Critical | § 12.2 | Raw guards overlap and can select incompatible transitions. | Use serialized, prioritized effective guards with mutually exclusive outcomes. | D |
| C19 | Critical | § 12.0–12.2 | Critical invariant failure is said to halt globally but the transition table lacks a coherent global stop path. | Add g0 from all applicable active/review states and recheck authority at release. | D |
| C20 | Critical | § 4.1.4; § 12.3 | Finite graphs, bounded depth and resettable no-progress counters are used as a termination proof despite possible NOMINAL/ACTIVE cycling. | Use a persistent total epoch budget and per-step timeout; prove a ranking argument. | D |
| C21 | Major | § 12.1.3; § 12.3 | Bounded human waiting or guaranteed overall termination is implied. | Bound automated work only; human waiting and authorized new epochs remain explicit. | C |
| C22 | Major | § 12.1.4 | Automated “commit” and a legally accepted determination are not cleanly separated from human approval claims. | Define committed analytical records and policy-dependent review requirements. | D |
| C23 | Major | § 12.2 | Automatic reopening can bypass a human stop or expired/revoked authority. | Make HALTED absorbing within an epoch; require a new authorized epoch. | D |
| C24 | Major | § 7.2; § 9.5; § 12.3 | Order-independent exact posteriors are claimed to imply identical approximate runs and controller trajectories. | Limit replay equivalence to fixed models and fully specified event schedules/environment. | C |
| C25 | Major | § 3.3.5; § 9.5 | Volatile-only synthetic execution and run summaries are claimed to support full replay. | Retain access-controlled recipes, necessary inputs, seeds and versions in a separate provenance class. | D |

## L ▩ Legal interpretation and evidentiary claims

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| L01 | Major | § 1.8; § 2.2.4; § 9.4.2 | Hash verification and technical certification are treated as automatically establishing admissibility. | Separate authentication purpose from other admissibility questions and human certification. | C |
| L02 | Major | § 10.7 | FRE 703 is used as an automatic route for agent outputs while 902/803 treatment is categorically excluded by record class. | Make intended evidentiary use and rule requirements case-specific. | C |
| L03 | Major | § 10.7 | Reproducibility and pinned settings are called the sufficient FRE 702(d) showing. | Treat reproducibility as one component of reliable-method/application assessment. | C |
| L04 | Major | § 3.3.5; § 10.7 | Every synthetic artifact is declared legally inadmissible and excluded even from validation exhibits. | Exclude synthetic observations from factual evidence while permitting disclosed method-evaluation use subject to legal review. | C |
| L05 | Major | § 4.4.3; § 10.7; § 11.3 | FRE 403/704(b) are treated as a generic blanket ban covering all automated conclusions or intent-related analysis. | State narrow rule scope and distinguish a product restriction from a legal theorem. | C |
| L06 | Major | § 2.3.4; § 9.4.4; § 11.3.9 | FRE 502(d) is treated as a universal privilege-release authorization. | Separate non-waiver orders, access authority and release procedures. | C |
| L07 | Major | § 6.3.3; § 9.7 | Preservation architecture is claimed to defeat spoliation challenges or establish their legal elements. | Preserve and disclose evidence; keep pattern matches separate from Rule 37(e) findings. | C |
| L08 | Major | § 10.4; § 11.4 | Synthetic internal agent traits are said to keep the entire system outside AI Act Article 5. | Assess actual intended uses; no blanket exemption. | C |
| L09 | Major | § 10.4; § 12.4 | All uses are categorically high-risk and compliant with enumerated AI Act articles. | Require intended-use classification and evidence of applicable obligations. | Q |
| L10 | Major | § 9.6.1 | Biometric authorization rules are generalized to all similarity matching and all jurisdictions. | Use purpose-specific processing and authorization assessments. | C |
| L11 | Major | § 2.3; § 9.4 | Pseudonymization, region pinning and enclave execution are treated as sufficient legal compliance. | Record applicable basis, data conditions, transfers, retention and access decisions. | Q |
| L12 | Major | Throughout legal claims | Applicable legal versions, commencement and scope are not established; the current official Article 6 page itself carries an amendment notice. | Remove unconditional compliance/date claims and require operative-text verification in the deployment manifest. | O |

## R ▩ Repository mismatches and unsupported specification notes

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| R01 | Major | Formalism MODEL | Repository nodes are given eigenstate and domain-subtopos meanings inconsistent with the paper's whole-history basis. | Map typed nodes to predicates and use the corrected history-space baseline (Appendix G.3). | O |
| R02 | Major | Formalism SCHEMA | Nullability, nested payloads and DLP fields are assigned unsupported entropy/tensor/Markov-blanket meanings. | Adopt explicit transformation, missingness and masking semantics. | O |
| R03 | Major | Formalism TOPOLOGY | Deterministic ingestion is equated with weight 1.0; directionality and referential integrity acquire unsupported physical meanings. | Separate byte/record facts, uncertain assertions, relation types and model assumptions. | O |
| R04 | Major | Formalism JUNCTION | Array unrolling and mutation flags are given unsupported independent-state or density-operator interpretations. | Preserve source identity and dependencies; define actual transformation semantics. | O |
| R05 | Major | Formalism ONTOLOGY | Authority hierarchy is conflated with Bayesian agent weights, certainty and decoherence. | Separate type/ranking policy from reliability likelihoods and BMA. | O |
| R06 | Major | Formalism META | Path length and constraint flags are given unproved thermodynamic/information effects and court-admissible output status. | Use bounded query semantics and qualified pattern diagnostics. | O |
| R07 | Major | Formalism FILTER | Precision, versions, keys, retention, regions and legal requirements are broadly marked non-relevant despite affecting validity and reproducibility. | Classify relevance by mathematical/operational/security/legal role; preserve manifest dependencies. | O |
| R08 | Critical | TOP_24_1–TOP_24_9 | Immutable_Fact_1.0 contradicts the paper's non-certain observation model and conflates integrity with truth. | Separate immutability from calibrated observation likelihoods. | O |
| R09 | Major | TOP_24_4 | PHYSICAL_DIGITAL_CONTRADICTION is classified as deterministic ingestion although it is a derived comparison. | Type it as a derived assertion with rule, inputs and uncertainty. | O |
| R10 | Major | TOP_24 table | CASCADE deletion and retention/protection settings lack a reconciled evidence lifecycle. | Specify and test per-table deletion/hold behavior before adoption. | O |
| R11 | Major | ONT_19 rows | Vector_Cosine_Similarity > 0.95 is an unvalidated identity criterion. | Use calibrated candidate resolution with alternatives and false-match evaluation. | O |
| R12 | Major | ONT_19 rows | PERMANENT_IMMUTABLE is used for attribute validity, not just artifact retention. | Separate bitemporal assertions from retention duration. | O |
| R13 | Major | ONT_19_1_5 | Public-register preference is described as collapsing alternative claims into facts. | Retain both assertions and assess the specific attribute, date and reliability. | O |
| R14 | Major | ONT_19_2_1 / ONT_19_2_2 | Personnel records “mathematically override” public filings despite different roles and possible errors. | Use proposition-specific conflict handling rather than absolute precedence. | O |
| R15 | Critical | MET_26_1 | AUTOMATED_SPOLIATION_VERIFIED overstates a pattern match and conflicts with the white paper's neutral label. | Migrate to SPOLIATION_PATTERN_MATCHED and legal_finding=false. | O |
| R16 | Major | MET_26_4 / 5 / 7 / 8 | Labels ending _PROVEN assert attribution or wrongdoing beyond their rule predicates. | Use neutral pattern-specific labels with alternatives and human-review status. | O |
| R17 | Major | MET_26_1 versus § 9.7 | Repository rule uses 4 hours while the paper gives a 48-hour example without clear configuration separation. | Identify the 48-hour case as illustrative and preserve rule-specific windows. | C |
| R18 | Major | MET_26 path fields | Cypher-like bounded-path strings are not demonstrated executable Spanner GQL specifications. | Compile/test against the selected runtime; do not infer correctness from the string. | O |
| R19 | Major | JUNC_28 versus § 13.1 | ROUTE_TO_DLQ missing-field behavior conflicts with a universal uniform VOID transformation. | Honor declared missingness/quarantine semantics and provenance. | O |
| R20 | Major | DOM_10 / DOM_13; § 9.6.1 | Messaging handles are assigned to DOM_10, which is Open_Source_Intelligence; DOM_13 covers Mobile_and_Ephemeral_Messaging. | Correct taxonomy examples and reproduce exact namespaces in Appendix G.2. | C |
| R21 | Major | DOM_8 / DOM_24 examples | Cloud trails and biometrics are used as though they exhaust these domain definitions. | Use canonical Identity_and_Access_Management and Physical_Security_and_IoT namespaces with examples scoped. | C |
| R22 | Major | Roadmap ACH-33 versus § 2.7 | Cloud Run/LangGraph/Appsmith and GKE/Ray designs are presented without a reconciled implementation profile. | Require a service-responsibility/runtime manifest. | O |
| R23 | Major | Roadmap ACH-35.2 | A confidential_compute flag and SEV-SNP guarantee are asserted without verified product/API configuration. | Verify the supported runtime and attestation path; withdraw “absolute secrecy.” | O |
| R24 | Critical | Roadmap ACH-36.3 | An LLM response saying zero rows is treated as proof of backend row-level access enforcement. | Test denial and audit events at the backend, including malicious tool requests. | O |
| R25 | Major | Roadmap ACH-33.2 | Prompt injection of a schema and successful tests are said to mathematically eliminate schema hallucination. | Validate generated queries against an enforced schema/allowlist; report bounded test coverage. | O |
| R26 | Major | Roadmap ACH-33.2 / ACH-34.1 | Human_OIDC_Token is passed as a generic database API credential, conflating identity and access-token purposes. | Specify verified audience/issuer and an authorized access-token/delegation flow for Google APIs. | O |
| R27 | Major | Roadmap and repository tree | Planned tests, coverage targets and deployments are presented as existing validation evidence. The inspected tree supplies specifications, not executable proof. | Label them prospective and require actual artifacts/results. | O |

## D ▩ Documentation, citation, and reproducibility defects

| ID | Severity | Affected location | Finding and consequence | Adjustment | Status |
|---|---|---|---|---|---|
| D01 | Major | References to Appendices A–F throughout | The promised appendices are absent from the supplied paper and inspected repository tree. | Supply full manifest, validation, parameter, proof, legal and retention appendices, with GitHub/source appendices added. | D |
| D02 | Major | § 3.4; § 10.4; throughout | No benchmark datasets, trained-model identifiers, fitted kernels, full agent manifests or measured error results substantiate deployment claims. | Mark unprovided items explicitly and define acceptance requirements. | O |
| D03 | Major | Bibliography item 10 | Condorcet is dated 1986 without an identified edition and linked to a Fishburn 1973 work. | Identify the original 1785 work and remove the mismatched link; require a specific reprint if intended. | C |
| D04 | Moderate | Bibliography item 9 | Black's edition/publisher metadata is not supported by the linked search query. | Retain title/year conservatively and flag edition verification. | O |
| D05 | Moderate | Bibliography items 7–8 and 11–13 | Incomplete or unverified primary metadata is presented as settled support. A retrieval failure alone does not prove a source fictitious. | Distinguish historical inspiration, verified source and outstanding metadata; use no unverified result as a premise. | Q |
| D06 | Major | Bibliography / central theorems | Quantum dynamics, Kraus-group and load-balancing inspirations are used without demonstrating support for forensic truth or performance claims. | Limit them to inspiration and cite directly relevant primary sources near technical claims. | C |
| D07 | Moderate | Equations throughout | Escaped underscores, missing multiplication/trace syntax, malformed indices, braces and alignment obscure mathematical meaning. | Repair LaTeX while retaining dollar delimiters, symbols and section style. | C |
| D08 | Moderate | § 11.3 table; headings; chapter labels | Merged table headings and duplicate/empty headings damage the document structure. | Repair tables and retain one Chapter 2 label, with all 205 numbered headings preserved. | C |
| D09 | Moderate | § 13.5 and reused symbols | Outcome/model/pattern indices and names such as G, Π, π, entropy and action are inconsistently typed or overloaded. | Provide a typed notation register; keep scalar model priors distinct from modality vectors. | C |
| D10 | Major | Throughout proof/reliability claims | Statements of mathematical derivation, empirical hypothesis, design choice and legal conclusion are not consistently distinguished. | Tag the paper as a research specification and separate proofs, proposed settings and open validation. | D |


# § R.5. GitHub Reconciliation

The most urgent specification changes are the raw-record certainty flags, inferred-event typing, authoritative-source collapse language, legally conclusive META labels, and the mismatch between backend enforcement and prompt-level tests. Full mappings appear in the revised paper's Appendix G.

Two additional roadmap details deserve direct implementation attention:

- ACH-33.2 calls schema injection into a prompt mathematical protection against nonexistent queries. A prompt is not an enforced schema validator; validate the generated operation before execution. [Roadmap milestone 07](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_07_Roadmap___07_MILESTONE.tsv)
- The same roadmap passes a `Human_OIDC_Token` into a general credential constructor. ID tokens and API access tokens have different purposes. Specify and verify the intended authentication, authorization and delegation flow rather than treating the token names as interchangeable. [Google Cloud token types](https://cloud.google.com/docs/authentication/token-types)

The repository snapshot is a reference baseline. Its open migration items remain distinguishable from the completed white-paper edits.

# § R.6. Verification and Its Limits

**Executed result ▩** The accompanying `ACHERON_v15_verification.py` passed all 30 tests. The examples are small synthetic constructions and finite probability models. They check the cited mathematical defects and several corrected identities; they do not measure forensic accuracy or run the ACHERON deployment.

| Verification family | Checks performed |
|---|---|
| Quantum/probability representation | Pure versus diagonal entropy; phase-insensitive diagonal update; normalized instruments; commutation without independence |
| Evidence and information | Fixed-factor permutation equivalence; duplicate-evidence inflation; uninformative missingness; realized entropy increase with positive expected information |
| Statistical aggregation | Variational identity and gap bias; Bernoulli covariance/MI relation; XOR higher-order dependence; heterogeneous-jury counterexample |
| History inference | HMM evidence and marginals by enumeration versus forward recursion; MAP versus max-product; terminal emission; global versus stepwise model mixture; alternative mass |
| Constraint and numerical semantics | Periodic-window failure; phase antisymmetry; time-cycle failure; finite-tolerance travel term; zero support; powered-likelihood normalization |
| Control and representation | EII multiplicative blind spot; action-offset invariance; 640 combinations of controller flags; persistent budget across cycles; finite encoding injectivity |

Run locally with:

```bash
python3 ACHERON_v15_verification.py
```

The script requires Python 3 and NumPy. Runtime versions and final document checks are recorded in the verification record below.

| Item | Result |
|---|---|
| Python / NumPy | 3.12.14 / 2.3.5 |
| Mathematical supplement | 30 tests passed |
| Numbered headings | 205/205 retained, same order, no duplicate IDs |
| Added appendices | A–H present |
| Cross-references | All explicit numbered paper references resolve |
| Formatting checks | Math-brace balance, display delimiters, code fences and table-column structure passed |
| Verification scope | Structural Markdown checks; no claim of a PDF or a specific external Markdown renderer being tested |
| Revised-paper SHA-256 | `60cc234f9bc3578ce03fb3797e4e6d7f28f5f0060b3258c9a06a3a4c61a9fc6d` |
| Verification-script SHA-256 | `7715d9dc1583deecf857ae0b4223eb5e4dbd5626c5490114677d00bc62a6c3de` |

A passing example is not a proof of every implementation property. Appendix D supplies narrow derivations; Appendix B defines the outstanding empirical and deployment tests.

# § R.7. Outstanding Work and Publication Position

The following remain open after the editorial corrections:

1. **Empirical calibration:** actual source kernels, proposition-specific labels, entity-resolution operating points, model adequacy and uncertainty under domain shift.
2. **Method comparison:** evidence that the Hexad, graph operations, proposed triage score, or optional quantum-like extension improves over simpler alternatives.
3. **Executable implementation:** repository migrations, valid service/API configuration, query compilation, backend authorization and retention behavior.
4. **Reproducibility:** complete software/model manifests, immutable releases where available, external-input snapshots and nondeterminism treatment.
5. **Use-specific legal review:** intended-use classification, operative amended legal text, data restrictions and evidentiary purpose.
6. **Bibliographic completion:** unresolved historical edition details and the unavailable primary reference explicitly flagged in the paper.

These gaps are visible in the revised paper rather than filled with invented numbers, deployments or results. The full v. 15 is suitable for further technical review as a research proposal; operational forensic claims require the additional evidence described above.

# § R.8. v. 16 Addendum

**Scope ▩** v. 16 (1 November 2026) aligns the paper with the forensic toolkit layer of the specification model, at [commit 54120b7](https://github.com/pequdev/acheron-model/tree/54120b780d81f09a5c82d1943ec85b4646725b3c). It adds principles and formal statements. It changes no existing identity, § number or $\Phi_{\mathrm{v15}}$ value, and adds no empirical claim or external source. The 199 findings above are unchanged; § R.7 remains open.

**Review ▩** The author reviewed each change on 1 November 2026. No formalist reviewer agent was available, so the formal statements rest on the proofs in Appendix D and on finite checks, not on an independent review. The changes are tracked in [ACHERON GitHub Issues](https://github.com/pequdev/acheron-model/issues) WP-46 to WP-52. § R.9 records a simulated four-persona review of these additions.

| Change | Paper sections | Ticket |
|---|---|---|
| Method, implementation, plan and execution distinct; producer recorded apart from origin; corrections supersede without removing dependence | § 2.0, § 2.5.1 | WP-46 |
| Reviewers and component identity in dependency accounting; three kinds of evidence; failed or declined extraction; "instrument" reserved for § 7.2 | § 2.4.3, § 2.5.4, § 6.1.1, § 13.1, § 13.5.5 | WP-46 |
| Kernel scope; statistics are neither scores nor likelihoods; deterministic only if replayable | § 2.5.2, § 9.7, § 13.2 | WP-47 |
| Disclosure through processing; reference sources as acquisitions and dependencies | § 2.1.1, § 6.1.2, § 9.4.4, E.4 | WP-48 |
| Revision record, execution manifest and control, verification reference, toolkit pointer | Front matter, A.1, A.3, B.1, G.5, H | WP-49 |
| Extraction channel and joint outcome; shared components; action set and re-extraction bound; repeated-extraction proposition | § 2.5.2, § 3.3.3, § 3.4, § 6.0, § 6.1.3, § 6.2.2, § 7.2, § 13.5.2, C, D.10 | WP-51 |
| Agents as extractors; modality-indexed tempering; ACHIRAL before extraction; extraction disagreement, unknown inputs, $\mathcal D_8$, $\mathcal D_{10}$ and controller rules | § 3.3.5, § 10, § 11.1.3, § 11.3, § 12, § 13.5, A.2, C | WP-52 |
| Corrections from the § R.9 review | § 2.1.1, § 2.4.3, § 2.5.2, § 2.5.4, § 9.7, § 10.1, § 11.3.0, § 12.0–§ 12.2, § 13.2, § 13.5, D.10 | WP-50 |

**Corrected inconsistencies ▩** v. 15 indexed agent tempering by the domain index $d$ while normalizing over modalities (§ 10.4, A.2); v. 16 introduces the modality index $\varsigma$ without changing any mapping value. § 7.2 and § 13.5.2 wrote $C_d(o\mid z)$ while § 2.5.2 wrote $C_d(o\mid z,\xi)$; v. 16 uses the latter and states when $\xi$ is suppressed. B.1 and the script named a file that does not exist; both now name `ACHERON_08_Whitepaper___03_VERIFICATION.py`.

**Verification record ▩**

| Item | Result |
|---|---|
| Python / NumPy | 3.12.14 / 2.3.5 |
| Mathematical supplement | 33 tests passed: the 30 v. 15 tests and 3 for Appendix D.10, extended for V16-01 and V16-02 |
| Section keys | All 236 v. 15 keys resolve; D.10 and G.5 added |
| Repository gate | `tools/check_migration.py` valid on branch `whitepaper-v16` |
| Revised-paper SHA-256 | `ad8bda374f608f2a241a3a048bb8bd75a5086aab7fe404c67f45b41d61f0df8f` |
| Verification-script SHA-256 | `c2e830ad7f0b7cfb3072f5b8f9ab47b8b8c6aa9a3eba6c205fa3cedac75517b7` |

As in § R.6, a passing finite example is not a proof of every implementation property or evidence of forensic performance.

# § R.9. v. 16 Simulated Review

**Review type ▩** A simulated four-persona review of the v. 16 additions, conducted through one AI-assisted analysis on 1 November 2026 after the author's review in § R.8. The personas are review-policy configurations $\Theta_k$ under § 10.4 and the $\Phi_{\mathrm{v15}}$ map of Appendix A.2. They are not independent experts, and no psychological trait is claimed or inferred.

**Configuration ▩** Declared endpoints for this review: discrepancy threshold $\theta_k=1-PCS_k$ on a unit impact scale ($\theta_{\min}=0$, $\theta_{\max}=1$); alternative-reading probability $p_{\mathrm{alt},k}=DPI_k$; shortcut-misreading test probability $p_{\mathrm{shortcut},k}=SRV_k$; counterexamples per statement $b_k=1+\lfloor4\,TTH_k\rfloor$; revision rate in cross-examination $\alpha_k=1-PRI_k$. $RAL$ only orders the passes, positive values first.

| Persona | $\mathbf\Pi_k=[DPI,PCS,TTH,PRI,SRV,RAL]$ | $\theta_k$ | $b_k$ | $\alpha_k$ | Review question |
|---|---|---|---|---|---|
| V1 — Information-theoretic formalist | $[0.10,\ 0.98,\ 0.60,\ 0.30,\ 0.10,\ -0.60]$ | 0.02 | 3 | 0.70 | Do D.10, the § 6.1.3 bound and the new notation say exactly what is proved? |
| V2 — Forensic-methods reviewer | $[0.40,\ 0.85,\ 0.40,\ 0.60,\ 0.30,\ -0.30]$ | 0.15 | 2 | 0.40 | Do kernel scope, evidence types and replay agree with evaluative forensic practice? |
| V3 — Governance and legal-use reviewer | $[0.60,\ 0.75,\ 0.30,\ 0.70,\ 0.70,\ 0.00]$ | 0.25 | 2 | 0.30 | Are disclosure, authority and fail-safe behavior unambiguous? |
| V4 — Adversarial reviewer | $[0.90,\ 0.60,\ 0.95,\ 0.20,\ 0.90,\ +0.50]$ | 0.40 | 4 | 0.80 | Can the new rules be gamed through retries, exclusions or timing? |

## Round 1 ▩ Findings

Severity follows § R.4. All 13 findings were corrected in the paper in the correction round below.

| ID | Severity | Persona | Location | Issue | Required adjustment |
|---|---|---|---|---|---|
| V16-01 | Major | V1 | D.10; § 2.4.3; § 10.1 | "Agreement … is not a further observation of the history" is too strong. In the D.10 noisy example a second execution raises the posterior from 0.740 to 0.793 and $I(\gamma;o)$ from 0.120 to 0.150 nats, below $I(\gamma;r)=0.193$. | Say that agreement is not an independent observation; its contribution enters through the joint kernel and is bounded by $I(\gamma;r)$. Use "independent corroboration" in § 2.4.3 and § 10.1. |
| V16-02 | Major | V1 | § 9.7 | "Adds no information beyond its source observation" holds for a statistic of an extracted observation, not for a statistic computed from raw bytes, which is itself an extraction and can add information that a lossy extraction misses. | Restrict the claim to statistics of an observation; state that a raw-artifact statistic is an extraction bounded by $I(\gamma;r)$ and joint with other extractions of the same artifact. |
| V16-03 | Major | V4 | § 12.1.2; § 13.2 | Retrying with alternative methods, or rerunning a stochastic extraction, permits choosing outputs by their content. | Retain every attempt, including failures, as part of one joint opportunity and its selection model; outputs are never chosen by content. |
| V16-04 | Major | V4 | § 12.2 | Excluding an out-of-scope extraction to permit release is a selection operation. | Permit exclusion only under a rule declared before the epoch and independent of the extraction's content; record it. |
| V16-05 | Major | V3, V4 | § 12.0; § 12.2 | An amendment during a running epoch enters only through $r$, which fires from completed epochs, so an epoch can commit on a superseded input. | Treat supersession of a used input as a mandatory-review condition under $g_6$. |
| V16-06 | Major | V3 | § 11.3.0 | `UNKNOWN` for a system-level control does not say how processing continues. | System-level controls ($\mathcal D_3$, $\mathcal D_7$–$\mathcal D_9$) treat `UNKNOWN` as failure; object-level `UNKNOWN` remains an explicit incomplete-analysis status (§ 2.7.4). |
| V16-07 | Moderate | V3 | § 2.1.1 | "Case boundary" is undefined, and whether transfer to a processor under agreement needs authority is ambiguous. | Define the boundary as the systems and processors under $\Lambda$ and the case region; state that transfer to such a processor also requires $\Lambda$. |
| V16-08 | Moderate | V1 | § 10.1; § 5.3.2 | An agent's own extraction, once in the common snapshot, is evaluated by that agent's model; self-generated observations are not an independent test of it. | Exclude self-extracted observations from that agent's model comparison or treat them in a stated joint model. |
| V16-09 | Moderate | V2 | § 2.5.2 | The relation between the latent outcome $z$ and the raw artifact $r$ is not stated, so the two constructions are not visibly the same model. | State $z$ as a latent summary of $r$ relevant to the opportunity, with $C_d(o\mid z,\xi)$ the induced kernel. |
| V16-10 | Moderate | V1 | § 6.1.3; § 6.2.2; § 12.2; A.2 | $r$ now denotes the raw artifact, the block count and the revision event in nearby text; $\mathcal D_k$ (modalities) resembles the Decalogue $\mathcal D_j$; the dependence of $\varsigma$ on the opportunity is implicit. | Keep existing identities but record the local definitions in § 13.5; consider renaming in a later version. |
| V16-11 | Minor | V2 | § 2.4.3 | D.10 covers one artifact; components shared across artifacts are the latent dependence of § 6.0. | Cite § 6.0 and § 3.3.3 alongside D.10. |
| V16-12 | Minor | V2 | § 13.2 | "Identically" excludes tolerance-based numerical reproduction without saying where it belongs. | State that tolerance-based reproduction is the third replay class of § 6.3.3, not a deterministic transformation. |
| V16-13 | Minor | V2 | § 2.5.4 | Absence of method-validity evidence is not invalidity; the permitted use in that state is not stated. | State that a method without validity evidence may support investigative proposals but not evaluative reporting. |

**Count ▩** 13 findings: 0 critical, 6 major, 4 moderate, 3 minor. They are perspectives of one analysis, not 13 independent assessments.

## Round 2 ▩ Cross-examination and resolution

| Challenge | Response considered | Resolution |
|---|---|---|
| V4: "Does D.10 make a second extraction worthless?" | V1: No. It bounds the gain by $I(\gamma;r)$; a noisy second execution adds information within that bound. | V16-01 rewords D.10; the bound stands. |
| V2: "Are raw-byte statistics common enough to make V16-02 major?" | V4: Byte-level entropy is a standard screen for encrypted or packed content. Treating it as uninformative understates it; treating it as independent of other extractions overstates it. | Major; § 9.7 cites both parts of D.10. |
| V4: "Should every `UNKNOWN` fail closed?" | V3: Only system-level controls. An object-level `UNKNOWN` is incomplete analysis and must stay visible rather than reject a history. | V16-06 limited to system-level controls. |
| V3: "Is excluding an out-of-scope extraction ever acceptable?" | V2, V4: Yes, by a rule fixed before the epoch that does not inspect the extraction's content. | V16-04. |

## Round 3 ▩ Simulated editorial decision

**Decision on the v. 16 additions ▩** Accept as a specification revision after correction of the six major findings. None invalidates a v. 15 result or the D.10 bound. Four concern selection and control rules in the controller (V16-03 to V16-06); two concern overstated wording in D.10 and § 9.7 (V16-01, V16-02). Moderate and minor findings may be corrected in the same round or kept open with their adjustments recorded.

The review applies v. 16's own principle to itself: a role configuration, a simulated review and a passing finite example are not validation evidence. The corrections below await the author's review.

## Correction round ▩ v. 16 text revised

| ID | Corrected text |
|---|---|
| V16-01 | D.10: a further execution can add information within $I(\gamma;r)$; agreement is not an independent observation and enters only through the joint kernel. § 2.4.3 and § 10.1 say "independent confirmation" and "independent corroboration". Test 32 checks that a second run raises information (0.120 to 0.150 nats) and the posterior (0.740 to 0.793). |
| V16-02 | § 9.7 and the D.10 corollary separate statistics of an observation from statistics of the raw artifact, which are extractions bounded by $I(\gamma;r)$. Test 33 checks a raw-artifact statistic that adds information to a constant observation. |
| V16-03 | § 12.1.2: every attempt, including failures and repeated stochastic runs, is retained in one joint opportunity and its selection model; outputs are never chosen by content. § 13.2 retains every realized output. |
| V16-04 | § 12.2: exclusion of an out-of-scope extraction only under a rule declared before the epoch and independent of the extraction's content. |
| V16-05 | § 12.0 and § 12.2: supersession of a used input blocks automated commitment and is a mandatory-review condition within $g_6$. |
| V16-06 | § 11.3.0: system-level controls treat `UNKNOWN` as failure; object-level `UNKNOWN` is incomplete analysis (§ 2.7.4). |
| V16-07 | § 2.1.1 defines the case boundary and requires $\Lambda$ for transfer to a processor inside it. |
| V16-08 | § 10.1: an agent's own extractions are excluded from its model comparison unless a stated joint model treats them. |
| V16-09 | § 2.5.2: $C_d(o\mid z,\xi)=\sum_rK_{\mathrm{ext}}(o\mid r,\xi)\,p(r\mid z,\xi)$ when $r$ depends on $\gamma$ only through $z$. |
| V16-10 | § 13.5 records the local meanings of $r$, $\mathcal D_k$ and $\varsigma$; no identity is renamed. |
| V16-11 | § 2.4.3 cites § 3.3.3 and § 6.0 alongside D.10. |
| V16-12 | § 13.2 places tolerance-based reproduction in the third replay class. |
| V16-13 | § 2.5.4: a method without validity evidence may support investigative proposals but not evaluative reporting. |

---


# § R.10. v. 17 Addendum

**Scope ▩** v. 17 (19 November 2026) states principles that open tickets and research left for the paper: replay classes, scores and retained outputs; how an extracted record becomes an event; default-deny disclosure and the limits of licence checks; person-level evaluation under a declared protocol; and the status of infrastructure configuration. It adds § 10.8 and four external sources (Appendix H). It changes no existing identity or § number. The findings in § R.4 and § R.9 are unchanged; § R.7 remains open, with item 3 now partly addressed by configuration that is not validation evidence (Appendix A.3).

**Review ▩** The author reviewed each change on 19 November 2026. No formalist reviewer agent was available; the formal statements rest on finite checks, not on an independent review. WP-57 followed the scientific-research procedure, and its evidence brief, with sources and access depth, is recorded on the ticket. The changes are tracked in [ACHERON GitHub Issues](https://github.com/pequdev/acheron-model/issues) WP-54 to WP-60. § R.11 records a simulated four-persona review.

| Change | Paper sections | Ticket |
|---|---|---|
| Three named replay classes; tolerance agreement is reproduction of an inference; engine confidences are release-scoped scores; retained-output references carry digest, location and retention class | § 2.5.2, § 6.3.3, § 13.2, A.1 | WP-54 |
| Event assertions need a reported statement with its span; mapped fields as inference or fixed-rule steps; date roles and day intervals; stated versus established authority | § 2.2.3, § 2.5.1, § 9.3.1, § 13.1 | WP-55 |
| Default-deny disclosure; processors need authority and region; network egress as part of the boundary; licence checks are neither clearance nor verification | § 2.1.1, § 2.1.2, § 2.5.4, § 9.4.4, § 13.6, E.4 | WP-56 |
| Person-level evaluation under a declared protocol; study design; amended AI Act dates and legal assessment; four sources | § 3.4, § 10.1.2, § 10.8, § 13.6, B.2, E.3, E.4, H | WP-57 |
| Configuration is not proof; no manifest supplied; partial infrastructure configuration mapped; legacy tiers assessed against Layers I–VII | § 2.1.2, A.1, A.3, G.4 | WP-58 |
| Tolerance relation, mapping channel and its information bound, day interval over offsets, person-level kernel; controller, agent and referee rules; register | § 6.3.3, § 9.3.1, § 10.1.2, § 10.6.3, § 10.8, § 11.3.0, § 12.2, § 13.1, § 13.5.2, C | WP-59 |
| Version record and corrections from the § R.11 review | Front matter, § 2.1.2, § 6.3.3, § 10.8, § 12.2, § 13.1, A.3, B.1 | WP-60 |

**Corrected inconsistency ▩** § 13.5.5 reserves "instrument" for the measurement operator of § 7.2. The v. 17 draft used it for a legal document in § 2.5.1 and for psychological tests in § 10.8; both now use other words.

**Contract anchors ▩** No § key changed, so the contract rows' `Paper_Sections` need no re-anchoring for v. 17. New anchors (§ 6.3.3 classes, § 10.8, § 13.1 mapping) enter the toolkit contract through `TKC_2` (WP-53).

**Verification record ▩**

| Item | Result |
|---|---|
| Python / NumPy | 3.12.14 / 2.3.5 |
| Mathematical supplement | 38 tests passed: the 33 v. 16 tests and 5 for v. 17, including test 38 for V17-01 |
| Section keys | All 238 v. 16 keys resolve; § 10.8 added |
| Repository gate | `tools/check_migration.py` valid on branch `whitepaper-v17` |
| Revised-paper SHA-256 | `b8ca427bf3ded8b0335305a29b51b1b42408bdd247d467443312da868ed0921b` |
| Verification-script SHA-256 | `29ef96b746f639d81e8109e0dfba1998c06430efa5fb5840d98fc455c1ab0c24` |

As in § R.6, a passing finite example is not a proof of every implementation property or evidence of forensic performance.

# § R.11. v. 17 Simulated Review

**Review type ▩** A simulated four-persona review of the v. 17 additions, conducted through one AI-assisted analysis on 19 November 2026 after the author's review in § R.10. The personas V1–V4 use the configurations and declared endpoints of § R.9 unchanged. They are review-policy settings, not independent experts, and no psychological trait is claimed or inferred.

## Round 1 ▩ Findings

Severity follows § R.4. All 9 findings were corrected in the paper in the correction round below.

| ID | Severity | Persona | Location | Issue | Required adjustment |
|---|---|---|---|---|---|
| V17-01 | Major | V1 | § 13.1 | The bound $I(\gamma;y)\le I(\gamma;o)$ is stated "for either kind of step", but a step that resolves references reads other records; then $\gamma\to r\to o\to y$ is not a Markov chain and the bound can fail. | Restrict the bound to steps that read only $o$; a step that reads other inputs is a joint extraction with them, and those inputs are dependencies. Add a counterexample test. |
| V17-02 | Major | V1, V2 | § 10.8 | $C(\hat s\mid s^\star,\xi)$ treats the reference rating as known, while raters disagree; rater error would be charged to the estimate. | State $s^\star$ as latent, observed by each rater through a kernel, estimated jointly with $C$. |
| V17-03 | Major | V3 | § 10.8 | The scope excludes persons who merely appear in a case, but not the use of case records about an evaluated person as evaluation sources. | Case records are not sources of an evaluation unless the protocol and its legal basis name them. |
| V17-04 | Moderate | V1 | § 6.3.3 | "Not transitive … therefore not a point mass" is a non sequitur; the point-mass conclusion follows from distinct outputs, non-transitivity from the absence of a partition. | Separate the two reasons. |
| V17-05 | Moderate | V3 | § 2.1.2 | Egress paths are platform-wide while $\Lambda$ is per case; the rule does not say whose authority covers a shared path. | A shared path needs authority covering every case whose material can reach it; a path no case material can reach is not a disclosure path. |
| V17-06 | Moderate | V4 | § 10.8 | An evaluator can revise the first judgement after seeing the estimate, so departure rates can be gamed. | Retain the first judgement unchanged; a revision is a new version; measure departures from the first. |
| V17-07 | Minor | V3 | § 12.2 | The controller excludes "a person-level estimate" from case epochs, while § 10.8 excludes every evaluation output. | Name every output of a person-level evaluation. |
| V17-08 | Minor | V1 | § 6.3.3 | $\sim_\varepsilon$ is defined with $\varepsilon_{\mathrm{rep}}$ in its condition. | Define $\varepsilon=\varepsilon_{\mathrm{rep}}$ explicitly. |
| V17-09 | Minor | V2 | A.3 | The ticket-by-ticket mapping is asserted without saying where it is recorded. | Say it is recorded in the specification repository. |

**Count ▩** 9 findings: 0 critical, 3 major, 3 moderate, 3 minor. They are perspectives of one analysis, not independent assessments.

## Round 2 ▩ Cross-examination and resolution

| Challenge | Response considered | Resolution |
|---|---|---|
| V4: "Does V17-01 undermine D.10?" | V1: No. D.10 concerns executions that read only $r$; a reference-reading step is a different channel with its own inputs. | V17-01 restricts the § 13.1 bound; D.10 stands. Test 38 shows a field that reads a reference record carrying information the observation lacks. |
| V2: "Is a latent reference rating overkill for a first construct?" | V1: Rater kappa of about .4–.6 in the evidence brief makes rater error comparable to the effect being measured. | Major; § 10.8 states the joint estimation. |
| V4: "Does V17-03 block lawful vetting that uses case records?" | V3: No. A protocol with a legal basis may name them; the default is exclusion. | V17-03 as worded. |

## Round 3 ▩ Simulated editorial decision

**Decision on the v. 17 additions ▩** Accept as a specification revision after correction of the three major findings. None invalidates a v. 16 result. One corrects an overstated bound (V17-01); two tighten the person-level evaluation rules (V17-02, V17-03). The review applies the paper's own principle to itself: a simulated review and passing finite examples are not validation evidence.

## Correction round ▩ v. 17 text revised

| ID | Corrected text |
|---|---|
| V17-01 | § 13.1: the bound holds for steps that read only $o$; a step that also reads other records or a reference source is a joint extraction whose inputs are dependencies (§ 6.1.2). Test 38. B.1 updated. |
| V17-02 | § 10.8: $s^\star$ is latent, observed by each rater through a kernel, and $C$ is estimated jointly with those kernels. |
| V17-03 | § 10.8: case records are not evaluation sources unless the protocol and its legal basis name them. |
| V17-04 | § 6.3.3: distinct outputs within the tolerance show the kernel is not a point mass; non-transitivity shows there is no partition. |
| V17-05 | § 2.1.2: authority for a shared path covers every case whose material can reach it; a path no case material can reach is not a disclosure path. |
| V17-06 | § 10.8: the first judgement is retained unchanged; revisions are new versions; departures are measured from the first. |
| V17-07 | § 12.2: no output of a person-level evaluation is an input of a case epoch or satisfies a release criterion. |
| V17-08 | § 6.3.3: $\varepsilon=\varepsilon_{\mathrm{rep}}$ stated in the display. |
| V17-09 | A.3: the mapping is recorded in the specification repository. |

---
