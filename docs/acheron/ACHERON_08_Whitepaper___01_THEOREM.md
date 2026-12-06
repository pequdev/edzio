# ACHERON Whitepaper
## Forensic Active Interference Graph and Multimodal Contradiction Engine
Author: Maciej Piernikowski (v. 17)

#### GITHUB ▩ [WWW.GITHUB.COM/PEQUDEV](https://github.com/pequdev)
#### LINKEDIN ▩ [WWW.LINKEDIN.COM/IN/PIERNIKOWSKI](https://www.linkedin.com/in/piernikowski/)

**Revision ▩** 19 November 2026 (v. 17). Replay classes, scores and retained outputs; how an extracted record becomes an event; default-deny disclosure and the limits of licence checks; person-level evaluation under a declared protocol; and the status of infrastructure configuration, with their consequences for the formal apparatus, M.A.G.I. and A.D.O.N.A.I. § numbering, chapter organization and existing identities are unchanged; § 10.8 is new. The peer-review report records the changes and their review.

**Previous revision ▩** 1 November 2026 (v. 16). Alignment of v. 15 with the forensic toolkit layer of the specification model: processing records, repeated extraction and disclosure through processing; Appendices D.10 and G.5 were added.

**Status ▩** Research architecture and formal specification. The definitions and conditional propositions below are distinct from empirical findings. No forensic benchmark results, deployed-system certification, or proof of practical advantage is claimed. The accompanying peer-review report records the identified defects and their disposition.

**Specification baseline ▩** [pequdev/acheron-model at 1d89275c141ba33e9a76904ce6e62fbf92ca9153](https://github.com/pequdev/acheron-model/tree/1d89275c141ba33e9a76904ce6e62fbf92ca9153). Repository tables supply operational names and proposed mappings; they are specifications, not independent scientific validation. Appendix G identifies the mappings that v. 15 supersedes and the repository changes still required. The forensic toolkit alignment of Appendix G.5 refers to [pequdev/acheron-model at 54120b780d81f09a5c82d1943ec85b4646725b3c](https://github.com/pequdev/acheron-model/tree/54120b780d81f09a5c82d1943ec85b4646725b3c).

**Inspirations:**

1. J. Barkley Rosser, *Gödel Theorems for Non-Constructive Logics*. [Publisher record](https://www.jstor.org/stable/2266293). Historical motivation; no inference from integer encoding to forensic undecidability.
2. Shmuel Nitzan and Jacob Paroush, *Optimal Decision Rules in Uncertain Dichotomous Choice Situations* (1982). [Publisher record](https://www.jstor.org/stable/2526438). Conditional binary-decision aggregation; assumptions are explicit in § 3.
3. Gunnar Taraldsen, Jarle Tufto, and Bo H. Lindqvist, *Improper priors and improper posteriors*. [Publisher record](https://onlinelibrary.wiley.com/doi/10.1111/sjos.12550). Background only; the finite operational model below uses proper priors.
4. Laura Cui, Thomas Schuster, Liang Mao, Hsin-Yuan Huang, and Fernando Brandao, *Random unitaries from Hamiltonian dynamics* (2025). [Author preprint](https://arxiv.org/abs/2510.08434). Quantum-dynamics inspiration; it supplies no theorem about forensic narratives.
5. Lawrence D. Brown, T. Tony Cai, and Anirban DasGupta, *Interval Estimation for a Binomial Proportion* (2001). [Publisher record](https://projecteuclid.org/journals/statistical-science/volume-16/issue-2/Interval-Estimation-for-a-Binomial-Proportion/10.1214/ss/1009213286.full). Background for interval reporting.
6. Alessia Cattabriga, Elisa Ercolessi, Riccardo Gozzi, and Erika Meucci, *Kraus operators and symmetric groups* (2021). [Author preprint](https://arxiv.org/abs/2102.00506). Operator-theoretic background; not evidence that phase cancellation diagnoses deception.
7. *Diffusive orthogonal load balancing for Euler–Lagrange simulations*. [Supplied publisher record](https://onlinelibrary.wiley.com/doi/full/10.1002/fld.5191). Engineering inspiration; bibliographic details require confirmation before publication.
8. *The Lifecycle of LLM-as-a-Judge for Large-Scale Recommendation Explanations*. [Supplied arXiv identifier](https://arxiv.org/abs/2608.18300). The primary page could not be retrieved during this review; no result from it is used as scientific support.
9. Duncan Black, *The Theory of Committees and Elections* (1958). Historical background; edition details should be checked against the copy cited.
10. Condorcet, *Essai sur l’application de l’analyse à la probabilité des décisions rendues à la pluralité des voix* (1785). The v. 14 year and Fishburn link were incorrect for the original work; any later reprint must be identified explicitly.
11. Bernard Grofman, *Judgmental competence of individuals and groups in a dichotomous choice situation: Is a majority of heads better than one?* (1978). Historical background; no unverified extension is used below.
12. Norman Schofield, *Is majority rule special?* (1972), in *Probability Models of Collective Decision Making*. Historical background; detailed edition metadata remains to be verified.
13. Philip D. Straffin Jr., *Majority rule and general decision rules* (1977). Historical background; detailed bibliographic verification remains outstanding.

Operational scientific and technical sources appear at the relevant claims and in Appendix H. An inspiration is not a supporting citation for an unrelated result.

---

Chapter 1: Ontology

# § 1. Abstract

## § 1.1. Problem Statement: Context-Blind Evidence Silos

Forensic investigations combine records with different provenance, clocks, extraction errors, access restrictions, and semantics. A data lake can preserve relations; its limitation here is that storage alone does not supply a validated model of those relations or of uncertainty. ACHERON proposes a common representation for evidence, competing factual hypotheses, and recorded analytical decisions.

The 28 domains are the repository’s operational taxonomy. They are neither 28 independent experiments nor a demonstrated critical dimension above which false explanations become impossible. Evidential value depends on discriminating observations, dependence, model adequacy, and acquisition quality.

## § 1.2. Thesis: The Investigative Record as Alternative Histories

At a fixed snapshot, let $\Gamma$ be a finite, explicitly bounded hypothesis space of case histories $\gamma=(g_0,\ldots,g_T)$. A configuration $g_t$ describes a joint state of relevant entities; a history is not restricted to one entity’s path through an evidence graph. The inferential object is a probability distribution over these alternatives.

The canonical classical representation is
$$
\mathcal H=\ell^2(\Gamma),\qquad
\rho_{\mathrm{cl}}=\sum_{\gamma\in\Gamma}q(\gamma)\,|\gamma\rangle\langle\gamma|,
\qquad \sum_\gamma q(\gamma)=1.
$$
A square-root amplitude representation
$$
|\psi_\phi\rangle=\sum_\gamma\sqrt{q(\gamma)}e^{i\phi_\gamma}|\gamma\rangle
$$
has the same diagonal probabilities but is a different density operator. Its phases are not identified by diagonal observations. They are optional experimental parameters, not measures of truth (§ 7).

The model describes uncertainty about factual histories. It neither puts an accused person into a physical superposition nor computes legal guilt.

## § 1.3. Measurement: Calibrated Observations and Conditional Order Independence

An observation $o_j$ updates a model using a normalized observation likelihood:
$$
p_k(\gamma\mid o_{1:n})=
\frac{p_k(\gamma)\,p_k(o_{1:n}\mid\gamma)}
{\sum_{\gamma'}p_k(\gamma')\,p_k(o_{1:n}\mid\gamma')}.
$$
Where observations are conditionally independent under that model, their likelihood factors may be multiplied in any order. Otherwise use a joint likelihood or the probability chain rule.

A diagonal instrument reproduces this update when its outcomes are exhaustive, mutually exclusive, and normalized (§ 7.2). This establishes order independence of the final exact posterior for a fixed model and the same observations. It does not establish independence of channels, order independence of adaptive acquisition, or identical streaming controller trajectories. Duplicate deliveries are not additional observations.

## § 1.4. Falsehood, Model Misfit, and Variational Free Energy

The system detects specified inconsistencies and evaluates competing explanations. Neither inconsistency nor low likelihood is equivalent to intentional falsehood: measurement error, clock error, mistaken identity, incomplete records, and model misspecification remain alternatives.

For a normalized generative model,
$$
F_k(q;o)=\mathbb E_q[\ln q(\gamma)-\ln p_k(o,\gamma)]
=D_{\mathrm{KL}}\!\left(q\Vert p_k(\gamma\mid o)\right)-\ln p_k(o).
$$
Thus $F_k\ge-\ln p_k(o)$. The difference of two such upper bounds is not automatically a bound on a log Bayes factor (§ 6.2.3). Free energy concerns model fit and approximation error; it is not a truth detector. [Blei, Kucukelbir, and McAuliffe](https://arxiv.org/html/1601.00670v9)

## § 1.5. Contradiction as Diagnostic Signal

A contradiction is a conflict between explicitly interpreted claims under stated background assumptions. ACHERON reports a bounded inconsistent subset, an infeasible temporal constraint set, or a discrepancy score with its scope and uncertainty.

The Topological Tension quantities measure sensitivity to authorized synthetic perturbations. They do not diagnose tampering. A preservation-related pattern is recorded as `SPOLIATION_PATTERN_MATCHED` with `legal_finding=false`; its legal meaning is outside the pattern matcher.

## § 1.6. Arithmetization, Incompleteness, and Exogenous Verification

Gödel coordinates provide a reproducible symbolic encoding. Encoding finite data does not make a domain theory consistent, arithmetic-interpreting, or complete. Gödel’s theorems constrain suitably strong formal theories; they do not prove that another modality resolves an evidentiary gap.

A.D.O.N.A.I. is an operationally separated verifier. It checks bounded computations, provenance, constraints, and escalation rules. It is not assumed to be a sound “stronger meta-system,” and a human reviewer is not an oracle. Independent checks and accountable review reduce particular failure risks without settling all questions of factual truth.

## § 1.7. ACHERON: System Contribution

The proposed contribution is an auditable architecture combining seven layers, a typed evidence graph, calibrated probabilistic models, explicit source dependencies, a six-persona analysis and stress-testing scheme, and a controller that abstains when its requirements are not met.

The universal SVO core is retained:
$$
\mathrm{SVO\_Core}=
\langle\mathrm{record\_id},\mathrm{source\_node},\mathrm{event\_action},
\mathrm{target\_node},\mathrm{primary\_timestamp},\mathrm{domain\_id}\rangle.
$$
Its extension distinguishes acquisition, event uncertainty, transaction history, authorization, source lineage, and interpretation versions (§ 9.3). Evidence rows, derived assertions, and synthetic tests have separate provenance classes.

Cross-domain evidence combination, model combination, and display-level source preference are separate operations (§ 5.3). No amplitude-addition rule silently changes their results.

## § 1.8. Admissibility Envelope

The architecture can produce material relevant to authentication, method reliability, disclosure, and human oversight. Those properties must be demonstrated in a deployment. Hashes establish a byte-comparison relationship; they do not establish the accuracy of the underlying assertion. Authentication does not resolve hearsay, relevance, expert reliability, privilege, or every admissibility question. [Federal Rules of Evidence, especially Rules 702, 703, and 902](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf)

Legal classification depends on intended use, operator, jurisdiction, and effective law. Synthetic agent configurations do not exempt the whole system from the EU AI Act’s prohibited-practice provisions. Appendix E sets out the legal-review boundaries.

## § 1.9. Thesis

ACHERON’s defensible thesis is that structured provenance, explicit uncertainty, competing hypotheses, and bounded adversarial testing can support more inspectable forensic reasoning. The hypothesis that this improves real investigations must be tested.

For a proper generative model, maximum-a-posteriori history selection is
$$
\gamma^\star\in\arg\min_{\gamma\in\Gamma_{\mathcal D}}S_k[\gamma],
\qquad S_k[\gamma]=-\ln p_k(o,\gamma).
$$
This selects a model-relative explanation. The output notation is $|\psi_{\mathrm{selected}}\rangle=|\gamma^\star\rangle$; the former $\psi_{\mathrm{truth}}$ is retired as a substantive label. The output includes alternatives, support assumptions, uncertainty, and unresolved questions.

---

# § 2. Infrastructure Concept

## § 2.0. Formal Layer Model, Flow Topology, and Custody Chain

Let $\mathbb L=\{L_{\mathrm I},\ldots,L_{\mathrm{VII}}\}$. The evidence-processing path is II → III → IV → V → VI; Layer I authorizes operations; Layer VII reads a fixed snapshot of VI and appends analytical records to VI. The complete runtime has feedback. It is not a DAG merely because its writes are append-only.

The provenance graph of immutable record versions must be acyclic: each derived version references pre-existing inputs. A runtime feedback loop and an acyclic derivation graph can coexist.

Processing distinguishes four things: a method, which states what an operation means and how it must be validated; an implementation of that method; a plan that applies a method and its implementations to a class of artifacts at a stated layer; and an execution, which applies an exact implementation release and configuration to exact input versions. A plan is not evidence that anything ran, that the method is valid, or that its output is admissible. An execution is identified exactly enough to be reproduced or, where it cannot replay, audited from its retained output.

Use canonical, length-delimited serialization and domain separation for each audit-chain entry:
$$
h_n=\mathrm H\!\left(\mathrm{tag}\Vert h_{n-1}\Vert
\mathrm{len}(\mathrm{enc}(R_n))\Vert\mathrm{enc}(R_n)\right).
$$
Concurrent writers use an explicit sequencer or a specified Merkle construction. Periodic independent anchoring bounds the unanchored interval; it does not eliminate it.

## § 2.1. Layer I – Limbus: Policy & Zero-Trust Control Plane

### § 2.1.1. Architectural Function

Limbus defines access boundaries, allowed acquisition actions, schema versions, retention classes, and the computational budgets used throughout an analysis epoch. Authorization is checked before retrieval as well as before extraction and output. The case boundary comprises the systems, and the processors acting for the case under agreement, that operate under $\Lambda$ within the case region. Sending case material, or a query whose content reveals investigative interest, beyond that boundary is a disclosure as well as a processing step. Disclosure of evidence content is denied by default; recorded authority under $\Lambda$ is the only exception. An agreement alone does not place a processor inside the boundary: the processor must also operate under $\Lambda$ and within the case region. Transfer to a processor inside the boundary also requires $\Lambda$ (§ 9.4.4).

### § 2.1.2. Infrastructure

The deployment may use Terraform, IAM workload identities, admission policy, and security monitoring. Pin software artifacts and configuration versions in a reproducibility manifest. Network egress is part of the case boundary. A path that permits general outbound traffic, for example to fetch software, is a disclosure path under § 2.1.1 whether or not case material has yet used it; it is restricted to declared destinations under $\Lambda$, and what it fetches is pinned in the manifest. A path shared by several cases needs authority covering each case whose material can reach it; a path that no case material can reach, such as one serving only a build stage that holds no case data, is not a disclosure path. Appendix A gives its required contents; a table naming a cloud service is not proof that the service has been deployed or validated, and configuration that provisions it is not proof that it meets this specification.

The repository roadmap describes Cloud Run/LangGraph and Appsmith components in addition to the paper’s proposed GKE/Ray design. A deployment must select and document one coherent execution profile rather than imply that these are already one implemented stack.

### § 2.1.3. Metamathematical Role

Separate system requirements $A_0$, conditional model assumptions $W_0$, and observed assertions $E$:
$$
A_0=\langle\Sigma_{\mathrm{SVO}},\Lambda,\mathcal I_{\mathrm{system}}\rangle,
\qquad W_0=\langle W_{\mathrm{hard}},W_{\mathrm{soft}}\rangle.
$$
A failed system check restricts processing. A violated observational expectation creates a discrepancy to explain; it does not erase the observation. Bounded algorithms return `PASS`, `FAIL`, or `UNKNOWN`. Finiteness establishes decidability for a specified finite problem, not acceptable runtime for every query.

### § 2.1.4. Legal Role

The authorization record contains issuer, jurisdiction, subject matter, purpose, scope, expiry, and review status. It is an auditable input to policy enforcement, not a machine-generated legal opinion. Retention exceptions and disclosure duties require documented human decisions; Appendix F distinguishes preservation from lawful disposition.

## § 2.2. Layer II – Porta Ingressus: Multi-Modal Ingestion & Custodial Transfer

### § 2.2.1. Architectural Function

Porta Ingressus receives bytes, verifies transfer integrity, and records source and collection context. Durable buffering absorbs bursts subject to finite capacity, quotas, backpressure, and failure handling. It cannot promise unlimited ingestion without backpressure.

### § 2.2.2. Infrastructure

Candidate components are regional Cloud Storage, Pub/Sub, Eventarc, Cloud Run, and batch hashing workers. Region choice follows the case’s lawful processing boundary. Versioning, holds, retention policies, and locked retention have different effects and are configured separately.

### § 2.2.3. Metamathematical Role

A raw artifact $r$ is an immutable byte object accompanied by a landing record. The extraction pipeline maps one artifact to zero or more structured assertions, preserving their input spans and provenance. An assertion that an event occurred requires a statement of that event reported in the artifact, with its span. The type of a document, its status as a draft or template, or the presence of a signature region does not by itself create an event assertion; it is a statement about the document.

The notation $\mathsf F_{\mathrm{ing}}$ names that pipeline. A categorical functor is claimed only if its source and target categories and its action on morphisms satisfy the required laws (§ 13.1). Assigning that name alone proves no semantic preservation.

### § 2.2.4. Legal Role: Custodial Transfer Record

At acquisition and landing, record
$$
\mathrm{Landing}(r)=
\langle\mathrm{artifact\_id},\mathrm{object\_generation},h_{\mathrm{sha}},h_{\mathrm{b3}},
t_{\mathrm{acq}},t_{\mathrm{land}},\mathrm{collector},\mathrm{method},\mathrm{verification}\rangle.
$$
SHA-256 is the primary interoperable digest; BLAKE3 may be an additional check. Two digests are not independent proof of source authenticity. Record failed checks and the provenance of the expected digests.

Acquisition time, event time, and database commit time are different facts. A signature authenticates the signer’s assertion under a trust policy; it does not establish that the event actually happened at its reported time.

## § 2.3. Layer III – Sanctorium: Evidentiary Sanitization & Privilege Filter

### § 2.3.1. Architectural Function

Sanctorium quarantines material pending a privilege or access decision and produces purpose-limited views. Detection models assist review; they cannot conclusively classify every privileged communication.

### § 2.3.2. Infrastructure

Confidential computing, attestation, key management, and sensitive-data inspection are implementation options with distinct threat models. The selected hardware, service, region, API behavior, and certificate scope must be verified together. Keys should be released through a validated attestation-aware mechanism, not through an assumed direct HSM-to-application path.

### § 2.3.3. Metamathematical Role

A masking channel is a stochastic or deterministic transformation
$$
K_{\mathrm{mask}}(\tilde r\mid r).
$$
It may preserve a case-scoped pseudonymous join key while suppressing content. It generally changes available information, derived graph topology, and posterior beliefs. No general identity $q(\cdot\mid\tilde r)=q(\cdot\mid r)$ is assumed.

Even if an inference program satisfies the Markov chain $r\to\tilde r\to\mu$, the resulting $I(\mu;r\mid\tilde r)=0$ means that $\mu$ uses only its supplied view. It does not mean the view reveals nothing about $r$. Deterministic tokens leak equality and frequency, and relational context can reveal identity.

### § 2.3.4. Legal Role

Pseudonymization is not anonymization and does not itself supply a lawful basis, an applicable special-category condition, or universal HIPAA/ECPA compliance. A Rule 502(d) order addresses waiver within its scope; it does not automatically authorize access to privileged material. Release decisions and their authority are separately recorded.

## § 2.4. Layer IV – Tribunal Decisionis: Topological Routing & Domain Allocation

### § 2.4.1. Architectural Function

Route each artifact or assertion to the applicable domain namespaces, possibly more than one. Preserve a common `source_group_id` when several rows derive from the same observation. An unresolved route is a classification status, not a new independent item of evidence.

### § 2.4.2. Infrastructure

Dataflow/Beam can perform schema routing, stateful processing, and windowed computation. Delivery, retry, deduplication, sink writes, and reprocessing are specified end to end. A bus or pipeline feature alone does not establish exactly-once inference.

### § 2.4.3. Metamathematical Role

A domain is a typed graph view $G_i$ and a collection of models and validation rules. The label `domain_id` does not construct a subtopos or establish statistical independence.

Dependency accounting records shared artifacts, collectors, extractors, reviewers, clocks, identity assumptions, and upstream datasets. An extractor's identity includes every component capable of shared error, and agreement between processes that share a component is not independent confirmation (§ 3.3.3, § 6.0, Appendix D.10). Dependence is present before a graph join discovers or represents it. Uncertain dependencies remain an explicit limitation.

### § 2.4.4. Legal Role

Domain membership can select a review checklist but does not determine admissibility. A business-ledger label does not establish every requirement of a business-record exception; a digital trace can implicate several evidentiary doctrines at once. Legal authority for a use is distinct from its technical routing.

## § 2.5. Layer V – Officium Processorum: Gödelian Arithmetization Engine

### § 2.5.1. Architectural Function

Versioned extractors convert text, speech, images, logs, and structured records into source-linked claims. Every claim identifies its supporting span or coordinates, extraction method, uncertainty, and any human amendment.

Who or what produced a record, whether an automated execution, a person or both, is recorded separately from its origin. A human correction is a new version of the same claim that supersedes the machine version without removing its dependence on that extraction; the superseded version remains (§ 2.6.1). A review that leaves a claim unchanged adds no observation; it changes the applicable kernel only where the reviewed process is calibrated as such (§ 2.5.2).

A claim about a legal document's own effect, such as the jurisdiction, authority or powers it names, records what the document states. Whether that authority existed, was valid or was exercised is a separate proposition with its own evidence; a legal determination of it belongs to a qualified person (§ 9.4.2).

### § 2.5.2. Infrastructure

Document, speech, vision, and specialist models may be deployed in controlled workers. Their task-specific validation must match the relevant population, acquisition conditions, language, and output granularity.

Let $z$ be a mutually exclusive latent outcome for a defined observation opportunity and let $C_d(o\mid z,\xi)$ be a normalized confusion kernel conditional on $\xi$, which comprises the relevant acquisition conditions and the identity and configuration of the extraction process. Then
$$
L_{d,o}(\gamma,\xi)=\sum_z C_d(o\mid z,\xi)\,p_d(z\mid\gamma,\xi),
\qquad \sum_oL_{d,o}(\gamma,\xi)=1.
$$
Multi-label events require a joint outcome model or separate, justified observation opportunities. Scalar WER, FMR, FNMR, or “confidence” is not a complete confusion kernel. Calibration uncertainty and model mismatch must remain visible. A kernel holds for the extraction process, configuration and validation population on which it was measured. It does not transfer to another release or configuration without evidence, and neither does a scoring rule defined on that process's outputs. An engine's own confidence is a score scoped to the release and configuration that produced it. Scores from different engines or releases are not on a common scale, and none is a kernel until it is calibrated on a validation population. A kernel is measured for the replay class of its extraction (§ 6.3.3): for an extraction that does not replay identically, it describes the distribution of outputs and is estimated over repeated executions as well as over artifacts.

Extraction is itself a normalized channel from the raw artifact to the recorded outcome,
$$
K_{\mathrm{ext}}(o\mid r,\xi),\qquad \sum_oK_{\mathrm{ext}}(o\mid r,\xi)=1,
$$
parallel to the masking channel of § 2.3.3. A deterministic extraction is the point-mass case $K_{\mathrm{ext}}(o\mid r,\xi)=\mathbb 1\{o=f_\xi(r)\}$; any other extraction is a stochastic channel whose realized output is the observation.

Executions $j=1,\ldots,n$ that read the same artifact form one observation opportunity with a joint outcome. If their errors are independent given $r$,
$$
p(o_1,\ldots,o_n\mid\gamma)=\sum_rp(r\mid\gamma)\prod_{j=1}^{n}K_{\mathrm{ext}}(o_j\mid r,\xi_j).
$$
Shared components violate that condition and require a joint kernel. Even when it holds, the outputs generally remain dependent given $\gamma$ through $r$, so the product of their separate likelihoods is not their joint likelihood. If $r$ depends on $\gamma$ only through the latent outcome $z$, the latent-label kernel is induced by the extraction channel, $C_d(o\mid z,\xi)=\sum_rK_{\mathrm{ext}}(o\mid r,\xi)\,p(r\mid z,\xi)$, so the two constructions describe one model. At the latent-label level, $C_d(o_1,\ldots,o_n\mid z,\xi)$ factorizes only if the extraction errors are conditionally independent given $z$. Appendix D.10 bounds what repeated extraction can add.

### § 2.5.3. Metamathematical Role

Canonical records receive finite integer tuples. Encode signed integers using
$$
\operatorname{zz}(t)=
\begin{cases}2t,&t\ge0,\\-2t-1,&t<0.\end{cases}
$$
A length- and version-aware prime encoding is
$$
G_{\mathrm{code}}(g,\nu)=2^\nu\,3^{|g|}
\prod_{j=1}^{|g|}p_{j+2}^{\,g_j+1},
$$
where $\nu$ encodes the schema/codebook pair and $p_j$ is the $j$th prime. This avoids negative exponents and trailing-zero ambiguities. Store the tuple and versions, not the enormous integer.

An encoding preserves syntax as specified; extraction remains lossy and fallible. Numeric codes have no intrinsic semantic metric. Phases are not assigned by this stage in the baseline.

### § 2.5.4. Legal Role

Version pinning and validation records support explanation and reproducibility. They do not alone establish reliable application to a particular case. The review packet includes unsupported fields, extractor failures, missing acquisition information, and limitations of the calibration sample.

Three kinds of evidence are kept apart: that an implementation behaves as specified, that a method is valid for a stated purpose, and that an execution is calibrated for a task and population. None follows from another. A method that is invalid for a stated purpose is not used for it. A method without validity evidence for a purpose may support investigative proposals for it but not evaluative reporting (§ 6.2.3).

A licence check records what an implementation's upstream declared, at a stated source and date. It is neither legal clearance to use the implementation for a purpose nor evidence that the implementation behaves as specified. A declaration can change or be wrong, and a use outside its terms is a question for the assessment of Appendix E.

## § 2.6. Layer VI – Terra Memoriae: Immutable Graph Ledger

### § 2.6.1. Architectural Function

Terra Memoriae stores immutable record versions and separately versioned analytical overlays. The byte-existence fact “this artifact was received” is distinct from the factual truth of assertions extracted from it.

Logical identifiers and physical primary keys are distinguished (§ 9.3.2). Corrections append successor versions and provenance links; ordinary analysis never overwrites the historical evidence row.

### § 2.6.2. Infrastructure

Spanner Graph is a candidate transactional graph store; Cloud Storage retains byte objects; BigQuery/BigLake provide analytical views. Consistent database reads do not automatically snapshot external objects, indexes, remote APIs, or model services. A run manifest identifies every such input.

### § 2.6.3. Metamathematical Role

Persist a model definition, its factors, the approximation family, and versioned results. A valid factor-graph representation has
$$
p_k(\gamma,o)=p_k(\gamma)\prod_{b=1}^{B}p_k(o_b\mid\gamma,o_{<b}),
$$
or a more structured latent-source equivalent (§ 6). The grouping is by observation provenance and dependence, not necessarily by domain.

A mean-field approximation $q=\prod_bq_b$ is an approximation. Overlapping marginal blocks cannot simply be added to a product state; they need compatibility conditions and a specified reconstruction or inference algorithm.

Factor storage can be small while exact inference is expensive. Complexity depends on state cardinalities, factor arity, and treewidth. MAP decoding, marginalization, and evidence evaluation are separate computations (§ 8.3). No universal linear-storage or polynomial-time claim is made for arbitrary case graphs.

### § 2.6.4. Legal Role

Application roles deny update/delete operations on protected evidence versions; separate administrative controls, backups, audit logs, signatures, and anchors detect or limit unauthorized changes. “Append-only” is an enforced policy under a threat model, not an absolute property of an ordinary mutable database.

A locked retention policy cannot be shortened or removed in the ordinary way. Its lifecycle must be planned before locking. Tombstones alone do not erase content in payloads, indexes, backups, or replicas. [Cloud Storage Bucket Lock](https://cloud.google.com/storage/docs/bucket-lock)

## § 2.7. Layer VII – Cocytus: Contradiction Engine & Arbitration

### § 2.7.1. Architectural Function

Cocytus runs model evaluation, contradiction analysis, controlled synthetic stress tests, and human-review routing against a fixed snapshot. Derived records identify their generating model and remain distinguishable from acquired evidence.

### § 2.7.2. Infrastructure

A deployment may choose bounded Cloud Run/LangGraph services or GKE/Ray workers according to validated workload needs. Hardware types and model names are implementation choices pinned in the manifest.

Binding the 34 illustrative agent parameters is $O(34)$. Loading weights, warming runtimes, retrieving data, and allocating caches have additional costs. This is not an end-to-end constant-time initialization guarantee.

### § 2.7.3. Orthogonal Workload Decomposition & Inter-Layer Isolation

The two engineering requirements are:
$$
\mathrm{I1}:\ \text{analysis preserves existing evidence versions and acquisition digests};
$$
$$
\mathrm{I2}:\ 
\Pr\{\mathrm{latency}_{\mathrm{ledger}}\le L_{\mathrm{SLO}}
\mid\text{specified load envelope}\}\ge1-\epsilon_{\mathrm{SLO}}.
$$
I2 is a measured service objective, not $\partial\mathrm{SLO}/\partial W_{\mathrm{reasoning}}=0$. Read traffic, quotas, networks, and logging can couple workloads even on separate compute pools.

Synthetic perturbations never enter the evidence namespace. Reproducible stress tests retain an access-controlled perturbation recipe and necessary synthetic inputs under their own retention policy; volatility alone is incompatible with durable replay.

### § 2.7.4. Metamathematical Role

Bounded satisfiability checks, likelihood evaluation, marginalization, search, and sensitivity estimation are ordinary algorithms with explicit limits. A.D.O.N.A.I. checks their outputs and execution conditions; it does not infer formal soundness from the architecture’s names.

Uncertainty, model disagreement, and sensitivity are distinct quantities. None is assumed to increase whenever a contradiction is found. Undefined metrics and exhausted search budgets result in an explicit incomplete-analysis state.

### § 2.7.5. Legal Role

The workbench supports interpretation, challenge, override, refusal, and halt, with logged authority and reasons. It exposes countervailing evidence and provenance without presenting a statistical score as an admissibility ruling. The legal scope and applicable obligations are deployment-specific (§ 11.4; Appendix E).

---

# § 3. Condorcet’s Jury Theorem & the Correlated Decision Region

## § 3.0. Setting and Indices

For a particular binary factual proposition $P$, let its reference label be $Y^\star\in\{0,1\}$. An eligible domain solver produces a vote $Y_i\in\{0,1\}$ or abstains. Define its correctness indicator
$$
X_i=\mathbb 1\{Y_i=Y^\star\},\qquad p_i=\Pr(X_i=1).
$$
The decision uses observable votes $\sum_iY_i$, not the unobserved correctness total $S_N=\sum_iX_i$. On labeled validation cases, $S_N$ determines majority accuracy. Ties are abstentions and are counted separately from errors.

$N=N(P)\le28$ is the number of eligible, evaluated voters for that proposition. The outcome index of an extractor does not automatically index the truth values of $P$. Agent index $k$, domain index $d$, outcome index $o$, and META-pattern index $m$ are separate.

## § 3.1. Positive Condorcet Regime

For independent Bernoulli correctness indicators, let $\bar p_N=N^{-1}\sum_ip_i>1/2$. Hoeffding’s inequality gives
$$
\Pr(S_N>N/2)\ge
1-\exp\!\left[-2N(\bar p_N-\tfrac12)^2\right].
$$
This is a lower bound on unconditional strict-majority correctness under the specified distribution. It is not a deployment accuracy estimate, nor accuracy conditional on non-abstention.

Asymptotic convergence requires, for example, a uniform competence margin $\bar p_N-1/2\ge\delta>0$. Merely having $\bar p_N>1/2$ for each $N$ is insufficient. Monotone improvement under arbitrary additions of heterogeneous voters is false. Even homogeneous voters require care with even jury sizes and tie handling. Appendix D proves the applicable bound and gives counterexamples to the broader claims.

Commuting likelihood operators do not imply independent correctness indicators.

## § 3.2. Sub-Threshold Regime and the Latent-Sign Problem

A homogeneous independent jury with competence $p<1/2$ becomes unreliable as it grows; this does not establish every finite-size inequality for heterogeneous or dependent juries.

More importantly, competence is a property of a solver on a defined distribution and task. A low observed validation accuracy can reflect class imbalance, label error, distribution shift, or an invertible decision rule. It cannot identify malicious intent.

### § 3.2.1. The Latent-Sign Problem

Without independently justified labels or identifiable structural assumptions, the direction of correctness cannot generally be inferred from votes alone. A solver and its label-inverted counterpart may fit the observed agreement pattern equally well.

Adjudicated case outcomes are useful but imperfect reference labels for particular factual propositions. Synthetic perturbations supply labels only for the injected properties. Neither court outcomes nor compliance with the Decalogue constitutes omniscient ground truth.

### § 3.2.2. The Optimal Rule Is Conditional Log-Evidence

For two explicit hypotheses $H_1,H_0$ with positive prior probabilities,
$$
\ln\frac{p(H_1\mid o)}{p(H_0\mid o)}
=
\ln\frac{p(H_1)}{p(H_0)}
+\ln\frac{p(o\mid H_1)}{p(o\mid H_0)}.
$$
If observations are conditionally independent under **both** hypotheses, the last term is $\sum_dw_d^\star$, where
$$
w_d^\star(o_d)=\ln\frac{p(o_d\mid H_1)}{p(o_d\mid H_0)}.
$$
For independent symmetric binary channels with known competence $p_i$, the observed vote contributes
$$
(2Y_i-1)\ln\frac{p_i}{1-p_i}.
$$
The sign comes from the vote, not from knowing whether it is correct. With asymmetric sensitivity and specificity, use the corresponding class-conditional likelihood ratio. The decision threshold also depends on prior odds and decision losses. [Nitzan and Paroush](https://www.jstor.org/stable/2526438)

A covariance matrix alone does not specify the joint likelihood of a binary vector. The expression $\Sigma^{-1}(p-\frac12\mathbf1)$ is at most a model-dependent linear scoring heuristic; it is not a general Bayesian correction for dependent evidence.

### § 3.2.3. Consequence for the Controller

The controller uses validation adequacy, task eligibility, calibration uncertainty, known dependence, and observed failures. It does not declare a production subgraph’s unobserved accuracy to be above or below one half.

An informative inverted classifier may be usable after independent validation. The controller abstains when the applicable likelihood or validation basis is absent. It never substitutes hard factual conclusions for an invalid probabilistic model.

## § 3.3. Correlated Decision Region

### § 3.3.1. Normal Approximation and Feasibility

The exact variance identity is
$$
\sigma^2=\sum_ip_i(1-p_i)+2\sum_{i<j}\operatorname{Cov}(X_i,X_j).
$$
If a suitable normal approximation is justified, a continuity-corrected expression is
$$
\Pr(S_N>N/2)\approx
1-\Phi_{\mathrm N}\!\left(
\frac{\lfloor N/2\rfloor+\frac12-\sum_ip_i}{\sigma}
\right).
$$
Finite $N=28$, strong dependence, multimodality, or near-degenerate variance can invalidate this approximation. Increasing variance need not monotonically decrease the exact majority probability across arbitrary joint distributions.

For $\mu_S-N/2=a>0$, Cantelli’s inequality provides the weaker but distribution-free bound
$$
\Pr(S_N>N/2)\ge\frac{a^2}{\sigma^2+a^2}.
$$
The covariance matrix must be positive semidefinite, satisfy Bernoulli pairwise bounds, and be jointly realizable. Pairwise feasibility and positive semidefiniteness alone do not establish a realizable joint binary model. Different persona descriptions do not prove negatively correlated errors.

### § 3.3.2. Exact Relation between Error Covariance and Mutual Information

For two Bernoulli variables,
$$
\operatorname{Cov}(X_i,X_j)=0
\iff X_i\perp X_j
\iff I(X_i;X_j)=0.
$$
Writing $c=\operatorname{Cov}(X_i,X_j)$, Pinsker’s inequality gives $I(X_i;X_j)\ge8c^2$ in nats. For nondegenerate fixed marginals and small $c$,
$$
I(X_i;X_j)=
\frac{c^2}{2p_i(1-p_i)p_j(1-p_j)}+O(c^3).
$$
These correct pairwise statements do not imply mutual independence of 28 variables or independence conditional on a hypothesis. An XOR construction has pairwise independence and nontrivial joint dependence (Appendix D).

Mutual information is unsigned. Covariance, acquisition provenance, and higher-order dependence require separate reporting. An arbitrary positive covariance increment is not assumed to be a valid stochastic model of an attack.

### § 3.3.3. Epistemic Interface Cut and its Storage Realization

The diagnostic
$$
Ec_{\mathrm{info}}(\pi)=
\sum_{(i,j)\in\operatorname{cut}(\pi)}I(X_i;X_j)
$$
can summarize estimated pairwise dependence across a partition $\pi$. Merging everything into one block makes the cut zero without making the observations independent. Consequently monotone cut minimization is not an evidential invariant.

The enforceable requirement is provenance coverage: known shared sources and dependencies must be represented and evaluated without double counting. Shared extraction components are among those dependencies: solvers whose observations pass through the same component can have correlated errors even when their sources differ. Where a computational partition is optimized, report the trade-off between inference error, block size, and cost.

$Ec_{\mathrm{phys}}$ measures database communication cost. A queryable dependency may be physically co-located, so queryability does not imply containment of one graph cut in another.

### § 3.3.4. The M.A.G.I. Primary Ensemble

Casper, Melchior, and Balthasar examine the same source inventory from different analytical perspectives. Their value is an empirical question measured by improvement over a single-model baseline, appropriate uncertainty estimates, and the ability to identify different failure modes.

Logging a dependency does not remove it. No guarantee of positive competence or zero hidden covariance follows from the role definitions or the graph schema.

### § 3.3.5. The M.A.G.I. ACHIRAL Adversary

ACHIRAL proposes perturbations within an explicit capability set $\Delta(\beta_{\mathrm{budget}})$. It can alter copies of allowed inputs, but never authoritative evidence, acquisition digests, or audit anchors. Allowed inputs include copies of raw artifacts before extraction (§ 10.0).

The test objective must be declared: prediction instability, a changed factual classification, constraint-detection failure, or a targeted retrieval failure. Maximizing surprise and maximizing a classification error are different objectives. The number of untouched domains alone does not imply that an attack will fail.

### § 3.3.6. Regime Switching and Exogenous Arbitration

An epoch moves from NOMINAL to ACTIVE when an unresolved issue can be investigated within its authorized budget. It escalates when required metrics are unknown, constraints have no modeled explanation, search is exhausted, or a result fails the release requirements.

The referee does not “repair” corrupted probabilities by projecting away inconvenient observations. It re-evaluates source reliability, acquisition error, alternative identities, and model assumptions while preserving the disputed items.

## § 3.4. Calibration and Error-Rate Disclosure

Separate extractor, proposition-classifier, entity-linkage, and end-to-end investigative evaluation. For labeled independent validation units,
$$
\hat p_i=\frac1n\sum_{j=1}^nX_{ij},\qquad
\hat\Sigma_{ii'}=\frac1{n-1}\sum_j(X_{ij}-\hat p_i)(X_{i'j}-\hat p_{i'}).
$$
Propositions from the same case are typically clustered. Partition data by case and source family before training or evaluation; use case-level resampling or an appropriate hierarchical model. Ordinary Wilson intervals apply to the specified binomial sampling setting, not automatically to correlated propositions. Competence $\hat p_i$ and covariance $\hat\Sigma$ are scoped to the extraction configuration under which the validation units were processed; a changed extraction component requires re-estimation or evidence that the estimates transfer.

Report class balance, sensitivity, specificity, predictive calibration, Brier/log scores where applicable, abstention and coverage, confidence intervals, error severity, and subgroup/acquisition-condition performance. Synthetic and real-case results are reported separately. Calibration of an LLM’s verbal confidence requires an explicit measurement procedure; token probabilities are not automatically probabilities of factual correctness.

Use frozen calibration and test sets. Tuning prompts, likelihoods, precision weights, thresholds, or attacks on the test set invalidates a held-out claim. Sequential drift monitoring needs a specified false-alarm policy; repeatedly comparing a new point estimate with an old interval is not such a policy. Appendix B defines the proposed evaluation protocol; no numerical deployment accuracy is supplied here. No accuracy is stated for a person-level estimate without the construct-specific study of § 10.8.

---

# § 4. Metamathematical Foundations

## § 4.0. Purpose and Scope

The operational substrate consists of typed records, explicit interpretation rules, normalized statistical models, and bounded computations. Metamathematics clarifies their limits but does not substitute for a specification or an experiment.

Keep the evidence set $E$, the formal claim language, model assumptions $W_0$, and processing rules $A_0$ distinct. A source can report $P$ without $P$ being asserted as an unquestionable axiom of the system.

## § 4.1. First Incompleteness Theorem ($G_1$): Scope and Domain Transversal

### § 4.1.1. Mathematical Premise

For an appropriate consistent, effectively axiomatized theory interpreting enough arithmetic, the Gödel–Rosser incompleteness result provides a sentence undecidable in that theory. A consistent effective extension sufficiently strong for the theorem has its own undecidable sentences.

The existence of integer-coded records does not establish these hypotheses. A finite relational database with bounded query semantics can be decidable without being an arithmetic theory to which the theorem applies.

### § 4.1.2. Forensic Adaptation: Four Support States

For a bounded, explicitly non-explosive claim-checking procedure, record two flags: support found for $P$ and support found for $\neg P$. They give four disjoint states:

| Positive support | Negative support | Record status |
| --- | --- | --- |
| Yes | No | Support for $P$ found |
| No | Yes | Support for $\neg P$ found |
| Yes | Yes | Conflicting support |
| No | No | Neither support found within the stated scope |

“No proof found within budget” is not a proof of formal independence. In a classical inconsistent theory both sides follow by explosion; ACHERON therefore does not treat all extracted claims as axioms of a single explosive deductive system.

Probabilistic status is separate: `supported_under_model`, `contradicted_under_model`, or `undetermined`, with a separate `conflict_present` flag. These labels do not mean mathematical proof or a legal finding.

### § 4.1.3. Systemic Modification: Typed Graph Joins

Let $G_i$ and $G_j$ be typed domain graphs. A validated shared anchor $A$ supplies type-preserving maps into each graph. Where exact anchor identification is justified, a pushout or an explicitly equivalent database join may combine them:
$$
G_{ij}=G_i\sqcup_A G_j,\qquad \mathsf F_{ij}:G_i\longrightarrow G_{ij}.
$$
Here $\mathsf F_{ij}$ is a graph morphism, not automatically a functor between topoi. For uncertain identity, preserve separate nodes and append a scored identity-hypothesis relation instead of identifying them.

A category of typed graphs and its morphisms can be specified. A presheaf representation additionally requires an explicit schema category and treatment of labels, attributes, and constraints. The finite property-graph instance is an object in such a category, not the whole topos. “Supported on `domain_id`” is insufficient to establish a subtopos.

In a topos, a subobject $P\hookrightarrow X$ has a classifier $\chi_P:X\to\Omega$; the type $1\to\Omega$ describes a closed truth value, not every predicate on an arbitrary object. No classifier-preserving inclusion is assumed here.

Adding a domain can resolve some questions, introduce conflict, or add no relevant information. Resolution is not guaranteed by Gödel’s theorem.

### § 4.1.4. Routing: Entropy Potential and Expected Information Gain

For proposition $P$ at snapshot $o$, let $h(q(P))$ be its binary entropy. A candidate acquisition $a$ is evaluated by
$$
\operatorname{EIG}(a;P)=
H_q(P\mid o)-\mathbb E_{q(o'\mid o,a)}H_q(P\mid o,o',a)
=I_q(P;O'\mid o,a).
$$
This identity uses one coherent predictive model and a specified target. A realized observation may increase entropy even though the expected change is nonnegative. Expected information gain is neither the current free-energy gradient nor arbitrary observation variance.

An optional routing heuristic smooths diagnostic values on an undirected, nonnegative weighted graph:
$$
P_{\mathrm{lazy}}=\tfrac12I+\tfrac12D^{-1}A.
$$
Give isolated vertices self-loops. For this reversible setting its eigenvalues lie in $[0,1]$. A directed graph can have complex eigenvalues; “stable on every graph” in that spectral sense is false. Smoothed values are routing features, not posterior entropies.

Termination comes from a global epoch budget, a deadline, finite candidate queues, and bounded per-query execution. A finite set of possible joins does not prevent cycling; a no-progress counter that resets after occasional gains does not by itself prevent livelock.

## § 4.2. Second Incompleteness Theorem ($G_2$): Limits of Self-Verification

### § 4.2.1. Mathematical Premise

Under the usual strength and derivability assumptions for the standard internal provability predicate, a consistent, effectively axiomatized arithmetic theory cannot prove its own formal consistency. These conditions and the meaning of the consistency sentence matter; the result is not a universal prohibition on software checking its own outputs.

### § 4.2.2. Forensic Adaptation: Certificates Require a Trust Model

No general identity
$$
\Pr(\operatorname{Consis}(S)\mid S\vdash\operatorname{Consis}(S))
=\Pr(\operatorname{Consis}(S))
$$
follows. Such a probability claim would need a distribution over systems and a model of how certificates are generated and checked.

Checksums, proof checking, invariant tests, and reproducibility checks can be informative about specified properties even when performed within a larger system. Their assurance depends on trusted components, failure modes, and independent evidence; they do not prove all-around correctness.

### § 4.2.3. Systemic Modification

A.D.O.N.A.I. uses a small, versioned checker and an access boundary separate from model-generation workers. The separation is organizational and computational. The paper does not assert a formal inclusion $S\subsetneq S_{\mathrm{meta}}$ as an established implementation fact.

Where feasible, inference workers produce checkable certificates: an identified inconsistent set, a temporal-feasibility result, a normalized-likelihood check, or a search bound. The verifier checks the supplied certificate against source versions and assumptions. Human review resolves operational responsibility, not the proof-theoretic regress.

## § 4.3. Arithmetization of Syntax: Graph-Based Gödel Coordinates

### § 4.3.1. Mathematical Premise

Unique factorization makes a correctly delimited prime-power encoding injective. Injective serialization supports unambiguous references and decoding; it does not assign truth values or semantic distances.

### § 4.3.2. Forensic Adaptation

Keep the raw byte artifact, extracted claim, and encoded claim separate. Extraction may omit a negation, confuse an identity, or misread a timestamp even when the resulting tuple is perfectly valid. Claim provenance includes the source span and extractor version so that those errors remain reviewable.

### § 4.3.3. Systemic Modification

Use the length- and version-aware $G_{\mathrm{code}}$ of § 2.5.3 with nonnegative coded components. Missing time is a typed missing value, not epoch zero. Negative epoch timestamps use a signed-integer encoding; uncertainty intervals and clock-source identifiers are retained independently.

The codebook is immutable by version, with explicit migration maps. Codes from different versions are not comparable solely because their numeric values match. Content digests establish byte identity; graph identifiers establish record identity; entity-linkage hypotheses assert possible real-world identity. These are three different relations.

For optional coordinate observables, use one scalar diagonal operator per component,
$$
\hat g_{t,j}|\gamma\rangle=g_{t,j}(\gamma)|\gamma\rangle.
$$
There is no need to materialize these operators in an operational graph database.

## § 4.4. Structural Paradox Diagnostics

### § 4.4.1. Mathematical Premise

Logical inconsistency, cyclic graph structure, and semantic disagreement are distinct. Self-reference does not necessarily create a paradox, and a cycle in a general property graph does not establish temporal impossibility.

The model uses explicit temporal constraints and a bounded satisfiability language. It does not require a Gödel sentence or a “strange loop” to detect an inconsistent record.

### § 4.4.2. Forensic Adaptation: Inconsistency and Temporal Infeasibility

Let $W$ be a fixed, satisfiable set of background assumptions and let $\operatorname{claims}(E)$ be their explicit interpretation. A minimal inconsistent subset is
$$
M\subseteq E,\quad
W\cup\operatorname{claims}(M)\models\bot,\quad
\forall M'\subsetneq M:\ 
W\cup\operatorname{claims}(M')\not\models\bot.
$$
“Minimal” means inclusion-minimal; “minimum” means smallest cardinality. They are not interchangeable. Reports identify $W$, the formalized claims, and whether minimality was verified.

For time variables, represent intervals and precedence as difference constraints. A negative cycle in the corresponding constraint graph proves infeasibility for that model. A cycle of strictly positive precedence delays is impossible; co-occurrence, reciprocal communications, and ownership cycles need different semantics.

Search limits bound input size, candidate subsets, solver time, and output count. Failure to find a bounded inconsistent subset is not a consistency certificate. Enumerating all minimal inconsistent or maximal consistent subsets can be exponential.

### § 4.4.3. Systemic Modification

Retain conflicting evidence and its provenance. Localize a discrepancy to the tested claims and assumptions; propose alternative explanations such as a mistaken identity link, a clock offset, incomplete logging, or a transcription error.

No identity links or phase scores are used to declare a minimal inconsistent subset without checking its formal claims. A preservation-pattern match records event intervals, alternative benign explanations, the applicable query window, and the authority-supplied trigger date. It does not infer intent.

---

# § 5. Multi-Model Bayesian Synthesis

## § 5.1. Single-Model Limitations and the Hexad

A single model can be misspecified, poorly calibrated, computationally approximated, or limited by missing data. Those problems have different diagnostics and remedies. They are not all forms of incompleteness.

### § 5.1.1. Misspecification

A model may assign low probability to real observations or high probability to an incorrect explanation. High likelihood alone does not make generated content a factual assertion supported by evidence.

A single model’s error rate can be estimated on a suitable labeled test set. An ensemble adds disagreement diagnostics but is not necessary for error estimation. Shared training, prompts, sources, and extractors can produce correlated errors across every agent.

### § 5.1.2. Incompleteness

The operational question is whether the current evidence and model support the requested inference. Gödel’s theorems do not show that a neural model is incomplete in the same sense as an arithmetic theory, nor that an ensemble remedies that incompleteness.

The architecture remains open to new evidence and revised assumptions because real investigations are partial and revisable. This design choice does not require a metamathematical proof.

### § 5.1.3. The Hexad and the Common Snapshot

M.A.G.I. comprises Casper, Melchior, and Balthasar; ACHIRAL comprises Samael, Asmodeus, and Lilith. These are software roles, not independently qualified experts or psychologically validated personalities.

A snapshot manifest fixes the evidence inventory, graph versions, authorized views, model artifacts, extraction outputs, retrieval-index version, parameters, random seeds, and relevant external responses. A common database timestamp is only one component.

Agents produce source-linked hypothesis proposals and, where a validated probabilistic model exists, model-relative probabilities:
$$
\mathcal G_k=(\mathcal V_k,\mathcal E_k,q_k),\qquad
q_k(e)=\sum_{\gamma:e\in\gamma}q_k(\gamma).
$$
An LLM-generated number is not accepted as a calibrated $q_k(e)$ without a defined estimation and validation procedure. Differences between runs may reflect randomness and infrastructure behavior as well as configuration.

## § 5.2. Measurement, Agreement, and Divergence

Evidence updates and model-output comparisons are separate operations. Repeated descriptions of the same source do not become new observations.

### § 5.2.1. Measurement

New observations update the model through their joint or conditional likelihood. Changes in extraction, identity hypotheses, prior assumptions, or model structure trigger a new versioned analysis, with the change distinguished from acquisition of new evidence.

A model’s posterior can be recomputed without changing the acquired bytes. The physical immutability of those bytes is an engineering property, not a consequence of a measurement operator.

### § 5.2.2. Agreement

Agreement means that agents propose compatible factual claims with aligned entity, event, time, and source semantics. Agreement on a shared source does not multiply evidential strength.

For exploratory retrieval, a nonperiodic similarity kernel can rank pairs:
$$
K_{AB}=
\exp\!\left[-\frac{d_t(A,B)^2}{2\sigma_t^2}\right]
\exp\!\left[-\frac{\|\bar e_A-\bar e_B\|^2}{2\sigma_e^2}\right],
$$
where $d_t$ is a declared distance between event-time intervals and $\bar e$ denotes a normalized embedding. Required hard windows and semantic compatibility are checked separately. $K_{AB}$ is a ranking score until calibrated for a specified inference task.

### § 5.2.3. Divergence

For normalized distributions on a common target space, model disagreement can be reported through Jensen–Shannon divergence:
$$
J_w(q_1,\ldots,q_K)=
H\!\left(\sum_kw_kq_k\right)-\sum_kw_kH(q_k).
$$
The first term is mixture uncertainty; the second is average within-model uncertainty. Disagreement does not automatically change either a particular agent’s entropy or its model weight. A dissenting model can be correct.

Sensitivity compares the same inference procedure before and after a specified perturbation (§ 11.2). It is not the distance between a truth-seeking output and an adversary’s unrelated narrative.

## § 5.3. Coverage, Bayesian Model Averaging, and Domain Survivorship

### § 5.3.1. Coverage

Every registered row must resolve to a domain namespace, but this is schema coverage, not completeness of evidence or hypotheses. The repository’s 28 namespaces are listed in Appendix G.

Shared blind spots are assessed on defined test distributions and reported as residual risk. They cannot be assumed to announce themselves through disagreement. Add an explicit “model set inadequate” outcome; do not pretend that an arbitrary residual category has a known probability unless it is modeled.

A union of formal theories may add consequences, add nothing, or become inconsistent. Strict enlargement of the decided set is not guaranteed.

### § 5.3.2. Bayesian Model Averaging Across Agents

For proper generative models $M_k$ defined on the same observations, with prior probabilities $\pi_k$ fixed independently of the evaluation observations,
$$
w_k=\frac{\pi_kp(o\mid M_k)}{\sum_{k'}\pi_{k'}p(o\mid M_{k'})},
\qquad
p_{\mathrm{synth}}(\gamma\mid o)=\sum_kw_kp_k(\gamma\mid o).
$$
If $F_k=-\ln p(o\mid M_k)+\epsilon_k$ with $\epsilon_k\ge0$, then
$$
\tilde w_k\propto\pi_ke^{-F_k}
=\pi_kp(o\mid M_k)e^{-\epsilon_k}.
$$
Unequal approximation gaps distort the weights. Convergence to a variational optimum does not imply $\epsilon_k=0$. Report these as approximate evidence weights unless their errors are controlled.

Prior model probabilities are not automatically competence odds $\hat p_k/(1-\hat p_k)$. If models are only predictive systems or LLM proposal generators, use a separately validated predictive mixture or decision procedure and name it accordingly; do not call it exact BMA. Shared-model clones must not gain total prior mass merely by being duplicated.

### § 5.3.3. Survivorship Across Domains

The repository’s source-precedence rules can select a preferred **displayed** attribute for a stated purpose. The score
$$
\omega_i\propto e^{-\lambda_{\mathrm{surv}}L_i}
$$
is a policy score unless its probabilistic interpretation is independently specified and validated.

Both original values remain accessible with their time and provenance. A registered address and an operating address may be different attributes rather than contradictory claims. No preferred display value is silently reused as certain evidence downstream.

If source reliability belongs in inference, represent it in the observation model. Such a reliability assumption necessarily influences inference and cannot simultaneously be described as having no evidential effect.

### § 5.3.4. Transversal and Granularity

A domain join can supply relevant observations or reveal dependencies already present. It does not create independence, quantum coherence, or new evidence merely by reorganizing rows.

Refinement is justified by target-specific expected information gain, validation requirements, or a known failure of the coarse approximation. A documented global budget limits repeated expansion. Coarse views preserve pointers to the full source inventory.

## § 5.4. Auditability and Legal Position

Each synthesis records inputs, model and approximation versions, source groups, likelihood assumptions, weights, diagnostics, numerical tolerances, and alternatives considered. Analytical output remains distinguishable from source evidence.

Synthetic material may be relevant to method validation or explanation, subject to the governing rules and court decisions. It is excluded from factual evidence about the investigated event by system policy. The categorical v. 14 assertion that all synthetic output is legally inadmissible is withdrawn.

---

# § 6. Variational Free Energy & Statistical Substrate

## § 6.0. Variational Free Energy

Fix an analysis snapshot and a model $M_k$ with proper joint distribution $p_k(o,\gamma)$ and positive evidence $p_k(o)$. Let $q_k(\gamma\mid\mu_k)$ be a normalized approximation supported where the joint is positive. Then
$$
F_k(q_k;o)=
\sum_\gamma q_k(\gamma)\ln\frac{q_k(\gamma)}{p_k(o,\gamma)}
=
D_{\mathrm{KL}}\!\left(q_k\Vert p_k(\gamma\mid o)\right)-\ln p_k(o).
$$
This identity separates approximation error from model evidence. Optimizing $\mu_k$ tightens the bound within the chosen family. It neither validates the model nor guarantees calibrated posterior uncertainty. Finite-sample, optimization, and model errors remain distinct. [Variational-inference review](https://arxiv.org/html/1601.00670v9)

A practical source-dependence model may use latent variables $z_b$ for source integrity, clock offset, extraction conditions, shared extraction components, or common provenance:
$$
p_k(o,\gamma,z)=
p_k(\gamma)\,p_k(z\mid\gamma)
\prod_{b=1}^{B}p_k(o_b\mid\gamma,z,o_{<b}).
$$
Each factor is normalized in its generated variable. A simpler conditional-independence factorization must be justified for the modeled variables. Integrating out a shared latent variable generally creates dependence. An extraction component used for several observations, such as a model release or a reference resource, is such a variable: its error mode is common to every output it produced.

### § 6.0.1. Amplitude Representation and Factorization

The classical embedding is $\rho_{\mathrm{cl}}=\operatorname{diag}(q_k)$. Its von Neumann entropy equals Shannon entropy:
$$
H(\rho_{\mathrm{cl}})=-\operatorname{Tr}(\rho_{\mathrm{cl}}\ln\rho_{\mathrm{cl}})
=-\sum_\gamma q_k(\gamma)\ln q_k(\gamma).
$$
The pure state $|\psi_\phi\rangle\langle\psi_\phi|$ has zero von Neumann entropy, even when its diagonal probabilities are uniform. It is therefore not the canonical uncertainty state used by the controller.

A product approximation requires a genuine partition into variables or blocks:
$$
q_k(\gamma)=\prod_bq_{k,b}(\gamma_b).
$$
Shared variables must not be independently copied into several factors without equality constraints and an inference rule. A full Cartesian product of domain histories is not automatically the physically compatible history space. Dense correlated blocks can be exponentially large; factorization does not eliminate this complexity.

## § 6.1. Markov Blanket Topology & Boundary Isolation

The observation interface provides a useful architecture analogy. A statistical Markov blanket is a conditional-independence property of a specified joint distribution, not a property guaranteed by network boundaries, tokenization, or terminology.

If a model asserts $\mu\perp\eta\mid(r,a)$, it must define the variables, time indexing, and factorization that imply it. Masking changes the available observations and can change the posterior. Security is assessed through an explicit threat model and information-flow controls.

### § 6.1.1. Sensory States ($r$)

Sensory inputs are acquired observations with provenance, acquisition context, and uncertainty. The modeled observation $o$ can be a structured transformation of $r$; it is not assumed to retain all information in the raw artifact.

Selection and missingness indicators accompany the observation. “No event found” differs from “no search authorized,” “source unavailable,” “extractor failed,” and “input not supported.”

### § 6.1.2. Active States ($a$)

Actions include authorized retrieval, requesting another observation, querying an existing source, refining an approximation, and requesting analyst review:
$$
a\in\mathcal A(\Lambda).
$$
Log the query, scope, selected sources, results and non-results, stopping reason, and authorized actor. Adaptive evidence selection can bias evaluation unless represented in the acquisition model or accounted for by the test design.

A query to an external reference source is an acquisition. Its answer is a source statement by the publisher at the time of the query, and the query itself is a disclosure (§ 2.1.1). Repeating a live query yields a new observation, not a re-extraction, and its answers share the publisher's dependence. A pinned copy of a reference source is acquired once and is an upstream dependency of every observation that consults it; a lookup in it is a deterministic transformation whose matched entries are explicit inputs. An unpinned copy counts as a live query.

Actions in this specification are information-acquisition or computational operations. They do not instruct external enforcement or autonomous action against a person.

### § 6.1.3. Expected Free Energy and Action Selection

The operational acquisition objective is defined directly:
$$
G(a;P)=
\lambda_c\,\operatorname{cost}(a)+
\lambda_r\,\operatorname{risk}(a)
-\lambda_I I_q(P;O'\mid o,a),
\qquad \lambda_c,\lambda_r,\lambda_I\ge0.
$$
Costs and risk scores are converted to declared common units by the coefficients. This is an expected-information-gain objective inspired by active inference; it is not asserted to be an exact decomposition of the v. 14 expression for arbitrary $p(o',\eta\mid a)$.

The minimization ranges over $\mathcal A(\Lambda)$ only. Authorization is a constraint, not a cost: no information gain or risk weighting admits an unauthorized action, including a disclosure to an external service.

If a candidate action is a further execution on an artifact $r$ already observed through $o$, and the execution reads only $r$, then $P\to R\to O'$ is a Markov chain conditional on $o$, and
$$
I_q(P;O'\mid o,a)\le I_q(P;R\mid o).
$$
A further execution is informative only to the extent that earlier ones left information in $r$ unextracted (Appendix D.10).

A preference-based expected-free-energy formulation is an optional extension requiring an explicit preferred-outcome distribution and derivation. Maximizing information gain alone does not guarantee legally complete exculpatory search. A separate review plan specifies balanced propositions and required countervailing searches. [Active inference and learning](https://www.fil.ion.ucl.ac.uk/~karl/Active%20inference%20and%20learning.pdf)

## § 6.2. Decomposition and Conditional Discrimination

Three different assumptions must not be conflated:

| Assumption | Meaning | What it does not imply |
| --- | --- | --- |
| H1: $q=\prod_bq_b$ | Chosen variational approximation | Independence in the true data-generating process |
| H2: $p(o\mid\gamma,z)=\prod_bp(o_b\mid\gamma,z)$ | Conditional observation independence in a model | Independence after marginalizing $\gamma,z$, or conditional only on a coarse proposition |
| H3: $p(o,\gamma)=\prod_bp_b(o_b,\gamma_b)$ on disjoint blocks | Complete joint factorization | Automatic validity for shared entities or correlated sources |

Under H1 and H3, free energy decomposes as a sum of block free energies. With shared latent variables the general expression instead retains their prior and entropy terms once:
$$
F_k(q;o)=D_{\mathrm{KL}}(q(\gamma)\Vert p_k(\gamma))
-\mathbb E_q\ln p_k(o\mid\gamma).
$$
Under H2 the expected log-likelihood contribution is additive, but this does not authorize repeatedly counting the common prior or posterior dependence.

### § 6.2.1. Conditional Log-Evidence and Proposition Evaluation

The general chain-rule decomposition is always available on positive-probability observations:
$$
\ln\mathrm{BF}_{10}(o)=
\sum_{j=1}^{n}
\ln\frac{p(o_j\mid o_{<j},H_1)}
{p(o_j\mid o_{<j},H_0)}.
$$
The total is independent of the chosen factorization order for one correctly specified joint distribution. Individual attributed contributions may change with the order. Replacing these conditional terms by unconditional per-domain terms requires independence under both $H_1$ and $H_0$.

If $H_0=\neg H_1$ is composite, it requires a model over its alternatives. An undefined “all other narratives” distribution is not a usable denominator. Report sensitivity to background information, nuisance parameters, and proposition formulation.

### § 6.2.2. Conditional Rejection of Alternative Narratives

There is no universal $D_{\mathrm{crit}}$ implied by the count 28 or by an undefined narrative “capacity.” Observationally indistinguishable hypotheses cannot be separated by any number of identical-information channels.

A valid conditional result can be stated for a fixed alternative $h$ and a specified reference-generating hypothesis $h^\star$. For $r$ held-out independent observation blocks, define
$$
Z_j(h)=\ln\frac{p(O_j\mid h^\star)}{p(O_j\mid h)}.
$$
Assume $Z_j\in[-b,b]$, $\mathbb E_{h^\star}Z_j\ge\kappa>0$, and proper prior odds $R_h=p(h)/p(h^\star)$. Then
$$
\Pr_{h^\star}\!\left\{\sum_{j=1}^{r}Z_j<r\kappa/2\right\}
\le e^{-r\kappa^2/(8b^2)},
$$
and outside that event,
$$
\frac{p(h\mid O_{1:r})}{p(h^\star\mid O_{1:r})}
\le R_he^{-r\kappa/2}.
$$
For $K_{\mathrm{alt}}$ fixed alternatives with $R_h\le R_{\max}$, a sufficient bound is
$$
r\ge
\max\!\left\{
\frac{2}{\kappa}\max\!\left(0,\ln\frac{R_{\max}}{\alpha}\right),
\frac{8b^2}{\kappa^2}\ln\frac{K_{\mathrm{alt}}}{\delta}
\right\}.
$$
Then all the stated posterior-odds bounds hold simultaneously with probability at least $1-\delta$ under $h^\star$. Appendix D provides the derivation.

This is a conditional theorem about a specified data-generating model and a fixed or independently selected hypothesis family. It supplies no numerical threshold for ACHERON without estimates and validation of its assumptions. If $\kappa=0$, dependence is uncontrolled, or the alternatives are selected using the test observations, this bound cannot be invoked as written. The block count $r$ here counts independent observation opportunities, not executions: several executions on one artifact form one block (§ 2.5.2).

A zero likelihood is a support failure of the model. It can arise from a zero prior, impossible modeled event, or incorrect observation specification as well as a confusion kernel. No finite validation dataset proves that an empirical error probability is exactly zero.

### § 6.2.3. Evidential Strength as a Likelihood Ratio

Let
$$
F_a=-\ln p(o\mid M_a)+\epsilon_a,\qquad
F_b=-\ln p(o\mid M_b)+\epsilon_b,\qquad \epsilon_a,\epsilon_b\ge0.
$$
Then the exact identity is
$$
\ln\mathrm{BF}_{a:b}=F_b-F_a+\epsilon_a-\epsilon_b.
$$
Consequently $F_b-F_a$ can overestimate or underestimate the log Bayes factor. If $0\le\epsilon_a\le B_a$ and $0\le\epsilon_b\le B_b$ are certified, then
$$
F_b-F_a-B_b\le\ln\mathrm{BF}_{a:b}\le F_b-F_a+B_a.
$$
Without such control, report an approximate score with its assumptions, not a guaranteed evidence bound.

A likelihood ratio measures relative support for explicitly stated propositions. It is not the probability of either proposition, of guilt, or of an individual’s mental state. Investigative anomaly scoring and evaluative forensic reporting have different scopes. [ENFSI evaluative-reporting guideline](https://enfsi.eu/wp-content/uploads/2016/09/m1_guideline.pdf)

### § 6.2.4. Counter-Active Inference and the Referee

ACHIRAL stress-tests the same model under declared perturbations. Its results reveal observed vulnerabilities within the searched attack set. A failed attack is not a proof of robustness outside that set.

The referee checks whether a perturbation was feasible, what changed, and whether the target metric changed. It does not equate an increase in surprise with a successful false explanation, or phase cancellation with support mismatch.

## § 6.3. Adaptive Sub-Graph Granularity & Auditability Bounds

Granularity changes computational resolution while preserving links to source records. Its approximation error must be considered when decisions depend on fine distinctions.

### § 6.3.1. Coarse Level ($\ell=0$, Macro-Entities)

For a declared coarse mapping $f:\Gamma\to\mathcal Z$,
$$
q_{\mathrm{coarse}}(z)=\sum_{\gamma:f(\gamma)=z}q(\gamma).
$$
This pushforward is a valid coarse distribution. It is a partial trace only where a suitable tensor-product subsystem decomposition actually exists.

A coarse view generally loses inferential information even if fine records remain stored. Access to those records permits recomputation, not an inverse to the coarse map.

### § 6.3.2. Fine Level ($\ell=1$, SVO Triplets)

Refinement fetches the relevant fine data, accounts for its provenance, and recomputes the specified target. Use expected information gain per incremental cost where estimable. Missing required evidence, incompatible time scales, or known aggregation error can require refinement independently of entropy.

If available information is insufficient to estimate a refinement’s value, record that uncertainty. High raw variance or missingness alone does not establish high expected information gain.

### § 6.3.3. Auditability Bounds

Record the coarse map, retained factors, removed details, approximation method, target metrics, and any search or marginalization bound. Exact and approximate results use different status fields.

Replay claims distinguish three classes: first, rechecking recorded outputs; second, recomputing identical outputs with the same deterministic environment; and third, reproducing statistical behavior across nondeterministic hardware or services, including agreement within a declared numerical tolerance. Each has a separate acceptance test. Only the second class makes a deterministic transformation (§ 13.2); agreement within a tolerance, however small, is reproduction of an inference. An execution that does not replay in the second class can be reviewed only in the first, against its retained output.

For a declared distance $d$ on outputs and tolerance $\varepsilon_{\mathrm{rep}}>0$, the relation
$$
o\sim_{\varepsilon}o'\iff d(o,o')\le\varepsilon,\qquad\varepsilon=\varepsilon_{\mathrm{rep}},
$$
is reflexive and symmetric but not transitive, so it does not partition the outputs into classes on which executions could be said to agree. Distinct outputs within the tolerance already show that $K_{\mathrm{ext}}$ is not a point mass; the kernel of such an execution is estimated over repeated executions (§ 2.5.2). A coarsening $c(o)$ into declared classes is a separate deterministic transformation only if $c$ is fixed before the executions; two outputs within tolerance can still fall in different classes. Preserved bytes and replay logs support review but cannot defeat every spoliation challenge.

---

# § 7. Quantum-like Interference & the Case State

## § 7.1. Epistemic Superposition and the Space of Case Histories

A snapshot fixes a finite hypothesis set $\Gamma$, its units, boundary conditions, observation set, and model versions. The Hilbert space $\mathcal H=\ell^2(\Gamma)$ is a mathematical encoding of that finite set. Its orthonormal basis vectors represent mutually exclusive candidate histories, not raw documents or separately counted observations.

For any density operator $\rho\succeq0$ with $\operatorname{Tr}\rho=1$,
$$
q(\gamma)=\langle\gamma|\rho|\gamma\rangle.
$$
The canonical operational representation is diagonal:
$$
\rho_{\mathrm{cl}}=\operatorname{diag}(q),\qquad
H_{\mathrm{vN}}(\rho_{\mathrm{cl}})
=-\operatorname{Tr}(\rho_{\mathrm{cl}}\ln\rho_{\mathrm{cl}})
=H(q).
$$
Here $H(q)=-\sum_\gamma q(\gamma)\ln q(\gamma)$, with $0\ln0=0$. By contrast,
$$
\rho_\psi=|\psi_\phi\rangle\langle\psi_\phi|
\quad\Longrightarrow\quad H_{\mathrm{vN}}(\rho_\psi)=0
$$
for every normalized pure state, including one with highly uncertain diagonal probabilities. The two density operators cannot be used interchangeably in entropy-based control. [Watrous, *The Theory of Quantum Information*](https://cs.uwaterloo.ca/~watrous/TQI/TQI.pdf)

An arbitrary dense density operator on $N_\Gamma=|\Gamma|$ histories requires $O(N_\Gamma^2)$ entries. A probability vector requires $O(N_\Gamma)$ entries. A factor graph can be smaller, but its inference cost depends on factor structure and induced width; merely asserting domain factorization does not establish tractability. No dense quantum simulator is required for the baseline.

## § 7.2. Domain Instruments and Order-Independent Partial Collapse

For an observation opportunity in domain $d$, let $\mathcal O_d$ be its exhaustive, mutually exclusive outcome set. After any required nuisance-variable treatment, specify
$$
L_{d,o}(\gamma)\ge0,\qquad
\sum_{o\in\mathcal O_d}L_{d,o}(\gamma)=1
\quad\text{for every }\gamma.
$$
A valid diagonal instrument is
$$
M_{d,o}=\sum_\gamma\sqrt{L_{d,o}(\gamma)}
|\gamma\rangle\langle\gamma|,\qquad
\sum_oM_{d,o}^{\dagger}M_{d,o}=I.
$$
Its outcome probability and selective update are
$$
p(o)=\operatorname{Tr}(M_{d,o}\rho M_{d,o}^{\dagger}),\qquad
\rho_{d,o}=
\frac{M_{d,o}\rho M_{d,o}^{\dagger}}{p(o)},
\quad p(o)>0.
$$
For $\rho_{\mathrm{cl}}$, this is ordinary Bayesian conditioning. If $p(o)=0$, the update is undefined: log a support failure and review the prior, observation, and model. Replacing zero by an undocumented numerical constant changes the model.

A calibrated latent-label construction is
$$
L_{d,o}(\gamma)=\sum_z C_d(o\mid z)\,p_d(z\mid\gamma),
\qquad \sum_o C_d(o\mid z)=1.
$$
The conditioning on $\xi$ of § 2.5.2 is suppressed here because it is fixed for each opportunity. Shared calibration or source parameters must remain in the joint model or be integrated jointly. Integrating them separately can remove dependence incorrectly. Missing, censored, and failed observations require explicit outcomes or an observation-selection model. Several executions on one artifact are one opportunity with a joint outcome (§ 2.5.2), not several opportunities.

All these diagonal operators commute. Nevertheless, for two opportunities,
$$
p(o,o')=\sum_\gamma q(\gamma)L_{d,o}(\gamma)L_{d',o'}(\gamma)
$$
under conditional independence need not equal $p(o)p(o')$. Commutation does not imply marginal or error independence. With dependent opportunities, substitute the correct joint or conditional likelihood.

A nonselective measurement on the diagonal representation leaves it unchanged:
$$
\sum_oM_{d,o}\rho_{\mathrm{cl}}M_{d,o}^{\dagger}
=\rho_{\mathrm{cl}}.
$$
Learning an actual outcome can raise or lower realized entropy. Only its expectation has the information identity
$$
H(\Gamma\mid o_{1:n})-
\mathbb E_{O'}H(\Gamma\mid o_{1:n},O')
=I(\Gamma;O'\mid o_{1:n})\ge0.
$$
No monotone-entropy claim is made for each observed update.

## § 7.3. Phase, Interference, and Coherence Windows

Phase-based operators are an optional research extension with a separate manifest, identified observables, and validation protocol. In the baseline, phases do not affect likelihoods, model weights, or legal reporting.

For two complex numbers,
$$
|a+b|^2=|a|^2+|b|^2+2|a||b|\cos(\phi_a-\phi_b).
$$
This identity alone does not justify adding amplitudes associated with separate evidence records. Orthogonal basis alternatives have zero cross terms in their norm; a coherent sum requires a declared common basis, transformation, normalization, and observable. A vanishing sum has no normalized state.

The v. 14 assignment $\Delta\phi_{AB}=\theta[1-\cos(\mathbf e_A,\mathbf e_B)]$ was symmetric, whereas a difference of scalar phases must be antisymmetric modulo $2\pi$ and satisfy cycle consistency. A semantic distance does not generally define such phase differences. Moreover, cosine dissimilarity is not generally a metric.

### § 7.3.1. Constructive Interference (Phase Agreement)

Operational “agreement” means compatible claims or mutually supportive likelihoods under a stated model. Candidate ranking may use
$$
K_{AB}=
\exp\!\left[-\frac{\Delta t_{\mathrm{int}}(A,B)^2}{2\sigma_t^2}\right]
\exp\!\left[-\frac{\|\bar{\mathbf e}_A-\bar{\mathbf e}_B\|^2}
{2\sigma_e^2}\right],
$$
where $\bar{\mathbf e}$ is a nonzero embedding normalized within one compatible embedding space, and $\Delta t_{\mathrm{int}}$ is the distance between declared time intervals. Both bandwidths are positive and versioned.

$K_{AB}\in(0,1]$ is a similarity score, not a probability of identity, consistency, or truth. Relation-specific temporal semantics and calibration are required before using it as evidence. Missing time or embeddings produce an explicitly unavailable component, not a fabricated zero-distance match.

A finite rule window is represented directly, for example
$$
W_m(A,B)=\mathbf1\{\Delta t_{\mathrm{int}}(A,B)\le w_m\}.
$$
The rule must specify whether interval overlap, possible occurrence, or guaranteed occurrence is intended. There is no universal equivalence between a positive cosine and a bounded time window.

### § 7.3.2. Destructive Interference and Decoherence (Contradiction)

A contradiction requires incompatible interpreted propositions or an infeasible constraint set. Negative cosine, low semantic similarity, or destructive amplitude interference is insufficient.

For example, $\cos(\pi\Delta t/(2w))=1$ at $\Delta t=4w$, outside the claimed window. Periodic phase alignment cannot implement a nonperiodic temporal cutoff. Adding a semantic phase term also shifts any time-based sign boundary.

Averaging random phases can remove off-diagonal elements:
$$
\mathbb E_\phi[\rho_\psi]=\operatorname{diag}(q)
$$
under appropriate independent uniform phases. It does not remove the diagonal probability assigned to a false history. “Decoherence” therefore cannot serve as a theorem of falsehood elimination.

The baseline reports conflicts with source spans, typed predicates, uncertainty, and the background theory used to establish inconsistency. Different addresses, names, or timestamps may be compatible when their roles, valid times, or clock offsets differ.

### § 7.3.3. Closure

The classical likelihood model supplies the production interpretation. The optional operator notation faithfully encodes that model when normalized as above.

A genuinely noncommutative extension would require contextual observations that identify its additional parameters, a comparison with classical alternatives, and held-out predictive improvement. Until those conditions are met, no quantum advantage, experimentally observed interference, or additional forensic evidential strength is claimed.

---

# § 8. Correspondence of Formalisms & the Forensic Action

## § 8.1. The Correspondence, Stated Precisely

The valid correspondence is between probability, negative log probability, and a diagonal operator encoding. It is not an identity between statistical mechanics, physical quantum dynamics, and forensic truth.

| Formalism | Defined object | Valid relation | Limitation |
|---|---|---|---|
| Bayesian inference | $p_k(\gamma\mid o)$ | Normalize the joint $p_k(o,\gamma)$ | Depends on model, prior, and observation mechanism |
| Variational inference | $q_k$, $F_k$ | $F_k+\ln p_k(o)=D_{\mathrm{KL}}(q_k\Vert p_k)$ | Optimization and approximation error remain |
| Forensic action | $S_k(\gamma;o)=-\ln p_k(o,\gamma)$ | Posterior is proportional to $e^{-S_k}$ | Joint density requires units for continuous observations |
| Diagonal operator encoding | $\rho_{\mathrm{cl}}$ | Diagonal instrument reproduces conditioning | Adds no identified phase information |
| MAP selection | $\gamma_k^\star\in\arg\min S_k$ | Selects a most probable discrete history | Does not calculate posterior uncertainty |
| Constraint checking | $\Gamma_{\mathcal D}$ | Excludes histories under justified hard assumptions | Does not determine legal admissibility |

The principle $\delta S=0$ characterizes stationary points only in an appropriate differentiable setting. It is neither a minimum theorem nor needed for discrete MAP inference. An arbitrary semantic graph is not a Hamiltonian system.

## § 8.2. Operational Mapping

A valid first-order illustrative state-space model is
$$
p_k(o_{0:T},g_{0:T})=
p_k(g_0)
\prod_{t=0}^{T}p_k(o_t\mid g_t)
\prod_{t=0}^{T-1}p_k(g_{t+1}\mid g_t).
$$
Each transition distribution sums to one over successor states, and each emission distribution integrates or sums to one over observations. This model is illustrative: real case histories may require non-Markov factors, asynchronous observations, persistent identities, and shared source variables.

Its action is
$$
S_k(\gamma;o)=
-\ln p_k(g_0)
-\sum_{t=0}^{T}\ln p_k(o_t\mid g_t)
-\sum_{t=0}^{T-1}\ln p_k(g_{t+1}\mid g_t).
$$
The initial prior and terminal emission are both necessary. Do not substitute $q_k(g_t\mid o_t)$ for an emission likelihood or interpret an edge confidence as a transition probability without a normalized model.

The same raw observation must not enter as both an emission and an independent transition score. Derived graph edges may express factors or proposals; their source dependencies determine whether they add information.

Inference uses the operation appropriate to its output:

| Output | Required operation |
|---|---|
| Evidence $p_k(o)$ | Sum or integrate over histories and nuisance variables |
| State/history marginals | Marginalization or a qualified approximation |
| MAP history | Max-product, Viterbi where applicable, or certified search |
| Top-$K$ alternatives | Ranked search with coverage or tail-mass information |
| Contradictory constraints | A solver for the specified logical or numerical theory |

The complexity of a sum-product calculation can differ greatly from that of a selected-path search. A small physical graph cut does not supply a bound on statistical treewidth.

## § 8.3. The Forensic Action and Closure of the Selection Problem

For a finite model with $Z_k(o)=\sum_\gamma e^{-S_k(\gamma;o)}>0$,
$$
p_k(\gamma\mid o)=\frac{e^{-S_k(\gamma;o)}}{Z_k(o)},\qquad
-\ln p_k(\gamma\mid o)=S_k(\gamma;o)+\ln Z_k(o).
$$
An additive constant independent of $\gamma$ does not change the MAP history. It does change an improperly defined normalized score based directly on the absolute value of $S_k$.

With justified history-level constraints, define
$$
\Gamma_{\mathcal D}
=\{\gamma\in\Gamma:C_j(\gamma)=1
\text{ for every applicable hard constraint }j\}.
$$
For a predeclared constrained prior, the prior itself must be normalized on its allowed support before computing model evidence. Alternatively, conditioning an already fitted posterior on a new event $\gamma\in\Gamma_{\mathcal D}$ produces a new conditional analysis and must be labeled as such. These operations cannot be exchanged silently in Bayes-factor calculations.

A feasible MAP exists when $\Gamma_{\mathcal D}$ is nonempty and contains a history of positive joint probability. Ties are reported. If all feasible histories have zero joint probability, or $\Gamma_{\mathcal D}=\varnothing$, there is no selected probabilistic history. The controller escalates; it does not manufacture a normalized projection.

For the diagonal representation, conditioning on feasibility can be written
$$
\Pi_{\mathcal D}=\sum_{\gamma\in\Gamma_{\mathcal D}}
|\gamma\rangle\langle\gamma|,\qquad
\rho_{\mathcal D}=
\frac{\Pi_{\mathcal D}\rho_{\mathrm{cl}}\Pi_{\mathcal D}}
{\operatorname{Tr}(\Pi_{\mathcal D}\rho_{\mathrm{cl}})},
$$
provided the denominator is positive. The resulting state generally remains mixed. Selecting $|\psi_{\mathrm{selected}}\rangle=|\gamma^\star\rangle$ for display does not erase posterior uncertainty or establish that $\gamma^\star$ is true.

For Bayesian model averaging, introduce a global model index:
$$
p(o,\gamma,k)=\pi_kp_k(o,\gamma),\qquad
S_{\mathrm{mix}}(\gamma;o)
=-\ln\sum_k\pi_ke^{-S_k(\gamma;o)}.
$$
The model index remains fixed across the entire history. Averaging transition kernels independently at each step usually defines a different model that can switch components between steps. Posterior BMA is
$$
p(\gamma\mid o)=\sum_kw_k(o)p_k(\gamma\mid o),\qquad
w_k(o)=\frac{\pi_kp_k(o)}{\sum_j\pi_jp_j(o)}.
$$
Both expressions agree for the same joint mixture. Every component must use the same observed information and compatible history interpretation.

Let $\gamma^\star$ be a MAP history and $\Delta S_\gamma=S(\gamma)-S(\gamma^\star)$. Then
$$
p(\gamma^\star\mid o)
=\left[1+\sum_{\gamma\ne\gamma^\star}e^{-\Delta S_\gamma}\right]^{-1}.
$$
A large gap to the runner-up alone does not establish concentration: many individually weaker alternatives can carry most of the mass. If $N_\Gamma$ is known and every gap is at least $\Delta$, then
$$
p(\gamma^\star\mid o)\ge
\frac{1}{1+(N_\Gamma-1)e^{-\Delta}}.
$$
A truncated search must disclose unresolved alternatives or a certified tail bound. A variationally selected distribution, a MAP history, and a legally accepted account are separate outputs.

---


Chapter 2: Architecture

# § 9. Active Interference Graph

## § 9.0. Overview

The Active Interference Graph (AIG) is the typed, bitemporal relational representation of evidence and analysis. Layer VI persists records and versions; Layer VII evaluates models against fixed snapshots. A graph instance, its schema category, and a probability distribution over possible histories are distinct objects.

The repository's MODEL, SCHEMA, TOPOLOGY, JUNCTION, ONTOLOGY, and META tables define proposed mappings and routing rules. Their mathematical interpretations are qualified by this revision; Appendix G records specific conflicts. A row's domain label does not by itself define a subtopos or an independent probabilistic subsystem.

## § 9.1. Semantic Substrate Topology

The graph separates observed artifacts, extracted assertions, and inferred hypotheses. A physical document's recorded existence does not make every statement in it true. Inference may reject an assertion while retaining its source and the fact that it was asserted.

### § 9.1.1. Nodes and Edges

Nodes $v\in\mathcal V$ represent typed entities or artifacts. Edges $e\in\mathcal E$ represent typed relationships, observations, or assertions. Gödel coordinates are nominal encodings; they are not Euclidean positions.

For a modeled event predicate $A_e(\gamma)$,
$$
q(e)=\sum_{\gamma\in\Gamma}\mathbf1\{A_e(\gamma)\}q(\gamma).
$$
This is an approximate marginal when $q$ is approximate. It is an exact posterior marginal only when $q=p(\gamma\mid o)$ or the marginal is otherwise computed exactly. Stored similarity scores, extractor scores, and policy rankings are separately typed fields and are not automatically marginals.

The graph can contain mutually incompatible assertions because they are assertions made by different sources. A hypothesis about what occurred selects or explains them through an observation model. The graph itself need not be an acyclic causal graph.

### § 9.1.2. Constructive and Destructive Edges

“Constructive” and “destructive” remain descriptive interface labels for support and conflict. Their machine-readable values identify the actual operation: likelihood contribution, similarity score, incompatible predicates, or constraint violation.

A conflict edge contains the compared assertions, source spans, valid-time interpretation, rule version, uncertainty, and alternative explanations. No phase calculation deletes a history or establishes a minimal inconsistent subset. Such exclusion requires an applicable constraint or a justified likelihood under § 8.

## § 9.2. Instruments and Graph Active Inference

Inference updates use the normalized instruments of § 7.2 or their equivalent classical likelihoods. Source groups and latent dependencies exist independently of whether the corresponding cross-domain edges have yet been materialized.

Acquisition and query actions are chosen from $\mathcal A(\Lambda)$ using a declared utility or the information objective of § 6.1.3. Balthasar's information-seeking policy still observes cost, authority, and stopping limits. Every action records what observations were selected, since adaptive selection can affect the inference model.

The same fixed evidence and joint model give the same exact posterior regardless of arithmetic factorization order. They need not give identical approximate optimization paths, streaming alerts, acquisition decisions, or human interventions.

## § 9.3. Universal Routing Schema, Physical Layout, and Precision

The original routing notation is retained:
$$
\begin{aligned}
\text{SVO\_Core}=\langle&
\text{record\_id},\text{source\_node},\text{event\_action},\\
&\text{target\_node},\text{primary\_timestamp},\text{domain\_id}\rangle.
\end{aligned}
$$
The custody extension remains:
$$
\begin{aligned}
\text{SVO\_Ext}=\langle&
\text{doc\_hash\_sha256},\text{doc\_hash\_blake3},
\text{gcs\_uri\_raw},\text{artifact\_id},\\
&\text{schema\_version},\text{codebook\_version},
\text{legal\_authority},\text{valid\_from},
\text{valid\_to},\text{facets}\rangle.
\end{aligned}
$$
A versioned envelope additionally requires `case_id`, `record_kind`, `source_observation_id`, `source_span_or_array_path`, `extraction_version`, `assertion_version`, `supersedes_id` where applicable, acquisition/landing/transaction times, event-time bounds, units, and configuration digests. `record_kind` distinguishes `evidence`, `derived_assertion`, `analytical_result`, and `synthetic`.

`record_id` identifies a versioned record in a case; it is not necessarily the leading column of a physical primary key. A nullable timestamp means unknown time. A `VOID` marker can record a specific missing expected observation, but it neither replaces every database null nor assigns a uniform posterior automatically.

### § 9.3.1. Bitemporality

Valid time describes when an asserted fact applies in the modeled world. Transaction or belief time describes when the system stored or accepted that assertion version. Event time, acquisition time, landing time, and transaction time are separately recorded; none substitutes for another.

A date stated in a source has a declared role, and the model declares the roles for each kind of event. An effective or validity date in a document is valid-time information about what the document establishes; it is not the time of the event the document reports, such as its adoption or signature. A date stated without a time of day is an interval covering that day in the stated or an unknown time zone, not an instant. For a local day starting at $t_D$ and a declared set $\mathcal Z_{\mathrm{tz}}$ of admissible offsets, the interval in a common time scale is
$$
\bigcup_{z\in\mathcal Z_{\mathrm{tz}}}[\,t_D-z,\ t_D+24\,\mathrm h-z\,);
$$
with a known offset it is one day long, and with offsets from $-12$ h to $+14$ h it is 50 h long.

Use event-time intervals and declared clock-error models where appropriate. Half-open validity intervals $[t_{\mathrm{from}},t_{\mathrm{to}})$ may have explicitly unbounded endpoints. Unknown time is not the Unix epoch.

Closing an assertion's current-view validity does not require overwriting a historical row. Append a superseding version or termination event and derive the current view. A late observation can revise analysis of an earlier event without altering the earlier committed artifact.

### § 9.3.2. Physical Layout

An illustrative Spanner layout uses node keys $(\text{case\_id},\text{shard\_id},\text{node\_id})$ and child adjacency keys $(\text{case\_id},\text{shard\_id},\text{node\_id},\text{record\_id})$. Here the child `node_id` is the storage representation of `source_node`. Interleaved child keys must have the parent's key columns as an identical ordered prefix. Target references include the target's case, shard, and node identifiers. [Spanner schema and data model](https://cloud.google.com/spanner/docs/schema-and-data-model)

Hash distribution can reduce sequential-key hotspots but may concentrate a high-degree node. Bucketed adjacency trades locality for write distribution. Co-location and the number of remote hops are workload-dependent properties to measure, not universal guarantees. Deletion behavior must respect retention and custody; blanket `ON DELETE CASCADE` is unsuitable for protected evidence.

BigQuery/BigLake layouts may partition on a chosen date and cluster on frequent query keys. Null or uncertain event times need a declared partition policy. Store graph assertions and model factors separately; a relational layout does not imply linear-cost exact inference.

### § 9.3.3. Precision

Use currency-tagged fixed-point quantities or an appropriate decimal type for money. BigQuery `BIGNUMERIC` and Spanner `NUMERIC` have different supported precision and ranges; a cross-service schema must validate conversions. [Spanner data types](https://cloud.google.com/spanner/docs/reference/standard-sql/data-types)

Represent integer epoch microseconds with range checks where suitable, together with resolution and uncertainty. Durations have time units; similarity, entropy, drift statistics, and probabilities are separate numerical types. They are not all epoch timestamps. Floating-point calculations use documented tolerances and stable log-sum-exp operations.

## § 9.4. Zero-Trust Master Data Management and Ingestion

### § 9.4.1. Tokenization

Deterministic keyed tokens can preserve authorized equality joins within a declared scope. Case-scoped keys reduce unintended cross-case linkage. Global equality, frequency, graph structure, and auxiliary information can still reveal identities.

Pseudonymization remains subject to applicable data-protection requirements. Masking may remove informative features and change the graph or posterior. Neither unchanged Gödel coordinates nor unchanged $q(e)$ follows from a masking operation. The masking mechanism and analysis permissions belong in the model and security manifest.

### § 9.4.2. Custody

At acquisition and landing, record artifact identifiers, byte lengths, canonical digest algorithms, timestamps with clock provenance, and transfer identities. Compare digests to test byte consistency; a matching digest does not establish original authenticity or factual accuracy.

Object retention can protect bytes during a configured period. A locked bucket retention policy cannot simply be shortened or removed at a later legal-hold expiry. The distinction between retention policy, hold, and lawful disposition is explicit in Appendix F. [Cloud Storage Bucket Lock](https://cloud.google.com/storage/docs/bucket-lock)

Any evidentiary certification is prepared by a qualified person for a stated purpose and jurisdiction. Authentication of a copy does not automatically establish relevance, hearsay exceptions, analytical reliability, or admissibility of every derivative.

### § 9.4.3. Streams

High-velocity sources include network telemetry (DOM_6), selected identity/access logs (DOM_8), and physical-security/IoT observations (DOM_24). Ingestion validates schema, authority, provenance, and event-time interpretation before inference.

Stable observation identity supports idempotent delivery. A repeated observation with the same identity contributes once. A conflicting payload under an existing identity is an integrity event, not a second independent observation. Re-extraction produces a new assertion version linked to the same source observation.

Exactly-once stream processing is not a blanket guarantee for external side effects. Transactions, durable deduplication, replay behavior, and sink semantics must be tested end to end. Watermarks bound an operational waiting policy; they cannot guarantee that arbitrarily late data will never arrive. [Dataflow exactly-once processing](https://cloud.google.com/dataflow/docs/concepts/exactly-once)

### § 9.4.4. Restricted Domains and Regions

Privilege, medical information, tax records, and protected tips require purpose-specific access and disclosure controls. Pseudonymized markers can remain sensitive or identifying. A restricted domain does not become unrestricted merely because its raw text remains inside an enclave.

Region selection must cover storage, computation, logs, backups, support access, network egress, and transfers of derived data. Sending material to an external service for processing is such a transfer, and the query alone can reveal protected information. A platform name or region pin alone is not a complete transfer assessment. Releases require recorded authority appropriate to the material; an FRE 502(d) non-waiver order is not a universal authorization to disclose privileged content.

## § 9.5. Spanner Property Graph and Workload Isolation

Bound each query by depth, result count, elapsed time, and resource budget. A bounded path depth alone may still admit exponentially many paths. Query syntax from the repository must be compiled and tested against the selected Spanner Graph version.

I1 preserves committed evidence during analytical epochs. I2 is a measured latency objective under a declared workload envelope (§ 2.7.3). Shared quotas, networks, control planes, and storage dependencies can defeat naive compute isolation.

Synthetic runs use isolated copies and a separate provenance class. Preserve the recipes, necessary inputs or references, seeds, software versions, and results required for replay. Volatile execution memory alone is insufficient. A replay may reproduce posterior arithmetic while producing a different controller history unless the event schedule and all relevant decisions are also fixed.

## § 9.6. AI Primitives: Vectorization, Divergence, and Identity Hypotheses

An embedding model creates vectors; approximate nearest-neighbor search retrieves candidates from them. Record model/version, preprocessing, dimensionality, distance convention, index parameters, and measured recall. Sublinear average behavior under an index is not a universal worst-case guarantee.

Cross-modal comparison extracts explicit claims, aligns their subjects and temporal meaning, and tests compatibility under a stated model. Divergence can reflect missing context or extraction errors. Deliberately different agent instructions do not guarantee anticorrelated errors or calibrated reliability.

### § 9.6.1. Identity Hypotheses

An IAM principal belongs to DOM_8; a mobile/ephemeral messaging handle generally belongs to DOM_13; DOM_10 is Open_Source_Intelligence. Cross-domain aliases are candidate relationships requiring calibrated entity-resolution evidence.

An identity overlay retains the original nodes and records support, alternatives, time scope, method, and uncertainty. Similarity above 0.95 is a repository proposal, not an established false-match operating point. Thresholds depend on base rates, candidate population, modality, and multiple comparisons.

Identity can persist beyond a short event window; accounts can be shared, transferred, or compromised. The hypotheses must allow these possibilities. A cryptographic hash of a biometric template does not permit ordinary approximate biometric matching.

Protected-source policy covers derived graph paths, metadata, and indirect linkage as well as direct similarity search. No promise of impossible reidentification follows from excluding DOM_28 embeddings. Biometric processing requires use-specific authorization and an assessment of the applicable legal regime (Appendix E).

## § 9.7. Adaptive Granularity and CEP Pattern Interdiction

Source confidence, extractor calibration, graph similarity, and posterior marginal probability have different meanings. A single scalar cannot replace a full outcome likelihood. It must not be counted again as an independent transition likelihood.

A descriptive statistic computed from a record, such as a character entropy or a language-model perplexity, is neither a score nor a likelihood. It is not the posterior entropy of § 4.1.4 or § 11.4 and is not by itself evidence of tampering. A statistic of an extracted observation adds no information about the history beyond that observation and may parameterize its model only within one joint model. A statistic computed from the raw artifact is itself an extraction: it can add information that other extractions miss, within the bound $I(\gamma;r)$, and it is joint with other extractions of the same artifact (Appendix D.10). A decision derived from a statistic, such as a threshold flag, is a separate inference with its own provenance.

Refinement follows § 6.3. Complex Event Processing (CEP) evaluates versioned predicates and time semantics over a declared stream snapshot. Matches remain revisable when late data, corrected extraction, or changed authority affects their interpretation.

An illustrative preservation-related rule examines a mailbox purge, sector overwrite, and repository force-push after a counsel-supplied trigger. A 48-hour window is an example configuration, not the repository default: MET_26_1 specifies a 4-hour window. A positive match is `SPOLIATION_PATTERN_MATCHED`, with `legal_finding=false` and alternative explanations. Whether preservation duties, loss, reasonable steps, replacement, prejudice, or intent are legally established requires separate evaluation.

---

# § 10. The Hexad: M.A.G.I. and M.A.G.I. ACHIRAL

## § 10.0. The Hexad as a Supervised Game

The Hexad is a proposed division of analytical roles. Diversity of roles can expose disagreements; it does not guarantee independent errors, complete hypothesis coverage, or superior accuracy. Models may share training data, tools, prompts, and blind spots.

For a fixed, authorized attack set $\Delta$ and defensive parameter set $\mathcal M$, one stress-test objective is
$$
V=\sup_{\delta\in\Delta}\inf_{\mu\in\mathcal M}
\mathcal L(o\oplus\delta,\mu).
$$
The loss $\mathcal L$ must specify the failure being tested: false-link acceptance, missed contradiction, calibration loss, excess resource use, or another measurable event. Variational free energy is one possible diagnostic, not a universal attack-success metric.

A perturbation may act on observations, as written, or on a copy of the raw artifact before extraction, with $o$ drawn from $K_{\mathrm{ext}}(\cdot\mid r\oplus\delta,\xi)$ (§ 2.5.2); the second form tests the extraction channel. The scenario declares which. Results of extraction-stage tests are validation material for the extraction model, never observations of the case.

A finite payoff matrix has a minimax value when players may randomize. Finite pure-strategy sets alone do not imply equality of max-min and min-max. Continuous strategies require additional compactness, continuity, and convexity/concavity conditions for the relevant theorem. The implemented search reports its achieved value and coverage, not an unproved equilibrium.

## § 10.1. M.A.G.I.: Multimodal Active Graph Interface

M.A.G.I. proposes explanations and information-gathering actions. A language-model agent is not automatically a normalized generative model over $\Gamma$. Only components with defined likelihoods, priors, and evidence estimation participate in probabilistic BMA. Other agents supply auditable proposals or critiques.

An agent that extracts claims from a source acts as an extraction channel $K_{\mathrm{ext}}$ (§ 2.5.2) and is bound by the same rules as any other extraction. Its claims enter inference as observations only with a calibrated kernel for its configuration; otherwise they remain proposals (§ 10.7). An agent that shares a model release or another component with an extraction shares its dependence, and agreement between them is not independent corroboration (Appendix D.10). Observations an agent extracted are excluded from that agent's own model comparison unless a stated joint model treats them (§ 5.3.2).

### § 10.1.1. Casper (The Empiricist)

Casper emphasizes machine-generated records, extraction quality, clocks, and provenance. It tests spoofing, compromised logging, duplicated sources, and alternative technical explanations. Telemetry priority is a proposal policy, not certainty that machine records are true.

### § 10.1.2. Melchior (The Hermeneut)

Melchior examines linguistic context, reference resolution, discourse, and alternative readings. It extracts source-grounded claims and distinguishes quotation, negation, speculation, and reported speech. Contextual interpretation does not establish credibility, intent, or a person's psychological traits. No agent estimates the traits of a person who appears in a case; evaluation of a person under a declared protocol is a separate use, bounded by § 10.8. When Melchior identifies a reported statement of an event, that identification is an extraction with its span (§ 2.2.3); mapping it to an event field is the channel $K_{\mathrm{map}}$ of § 13.1.

### § 10.1.3. Balthasar (The Dialecticist)

Balthasar seeks missing distinctions and counterexamples. It ranks lawful queries by expected information gain for the target proposition, subject to budget and balanced investigation requirements. Candidate actions range over $\mathcal A(\Lambda)$ only, and a further execution on an already observed artifact is valued with the bound of § 6.1.3. A uniform prior over a finite selected state space is a modeling choice; it is not absence of assumptions.

## § 10.2. Agreement, Divergence, and Transversal

Compute disagreement only between compatible outputs. For distributions on a common $\Gamma$, the weighted Jensen–Shannon quantity in § 5.2.3 separates ensemble disagreement from average within-model entropy. For textual proposals, use a distinct claim-comparison protocol.

An agreement among cloned or closely related agents is not independent corroboration. Transversal seeks additional relevant observations or a better model, with an explicit dependency record. It cannot cure formal undecidability merely by adding a domain.

## § 10.3. M.A.G.I. ACHIRAL: Counter-Active Inference

ACHIRAL works on synthetic copies under explicit capabilities and budgets. Attack scenarios identify what the adversary can alter, observe, or suppress and what independent channels remain protected.

A scenario may alter an observation while keeping an underlying physical history feasible. It cannot simultaneously alter protected raw bytes and claim their original digest is unchanged. Integrity attacks and physically plausible alternative histories are different test families.

Preserve unsuccessful attempts as well as successful ones to disclose search coverage. Do not infer a real individual's motives from a successful synthetic attack or feed synthetic records into evidential likelihoods.

## § 10.4. Agent Configuration Scheme: The Psychodynamic Tensor Model

The legacy name is retained, but $\mathbf\Pi_k$ is a six-component configuration vector, not a validated psychodynamic measurement or tensor field:
$$
\Theta_k=(\mathbf\Pi_k,\boldsymbol\pi_k),\qquad
\mathbf\Pi_k=[DPI,PCS,TTH,PRI,SRV,RAL]^\top.
$$
The first five entries lie in $[0,1]$ and $RAL\in[-1,1]$. The modality vector $\boldsymbol\pi_k$ is nonnegative and normalized over available modalities. It is distinct from the scalar model prior $\pi_k$. Modality is a property of an observation opportunity: $\varsigma$ denotes the modality declared by the method that produced its outcomes. The components of $\boldsymbol\pi_k$ are indexed by modality, not by domain; one domain can contain several modalities.

| Axis | Retained label | Operational meaning in this revision |
|---|---|---|
| DPI | Deflection policy | Fraction or priority of alternative-explanation proposals in a test policy |
| PCS | Consistency sensitivity | Sensitivity setting for declared discrepancy tests |
| TTH | Synthetic search-policy axis | Synthetic search-policy setting; no human trait inference |
| PRI | Prior rigidity | Registered prior-concentration or adaptation-policy parameter |
| SRV | System-1 regression setting | Synthetic shortcut-policy frequency in adversarial tests |
| RAL | Response-latency setting | Signed synthetic timing-policy setting within explicit bounds |

The axis abbreviations and the source's policy vocabulary are retained; no expanded psychological construct is assumed or validated. Appendix A defines a transparent proposed mapping $\Phi_{\mathrm{v15}}$ to test-policy parameters. The six profiles below are illustrative inherited values, not calibrated measurements or deployment defaults.

Modality weighting must remain probabilistically coherent. If a powered observation model is used,
$$
p_{k,d}(o\mid\gamma)=
\frac{p_d(o\mid\gamma)^{\tau_{k,\varsigma}}}
{\sum_{o'}p_d(o'\mid\gamma)^{\tau_{k,\varsigma}}},
\quad \tau_{k,\varsigma}>0,
$$
then the state-dependent normalizer is necessary. An unnormalized power likelihood instead defines a generalized updating rule and cannot silently support ordinary Bayes factors. A joint opportunity that combines modalities (§ 2.5.2) needs a declared rule; tempering its factors with different exponents defines a different model from tempering the joint outcome.

## § 10.5. M.A.G.I. Profiles

### § 10.5.1. Casper

$$
\mathbf\Pi_{\mathrm{Casper}}
=[0.05,\ 0.98,\ 0.02,\ 0.10,\ 0.05,\ 0.00]^\top.
$$
The proposed modality emphasis favors telemetry and structured records. Actual $\boldsymbol\pi_{\mathrm{Casper}}$, calibration model, and operating thresholds must be supplied by a validated manifest.

### § 10.5.2. Melchior

$$
\mathbf\Pi_{\mathrm{Melchior}}
=[0.15,\ 0.85,\ 0.20,\ 0.40,\ 0.25,\ -0.30]^\top.
$$
The proposed emphasis favors contextual and testimonial interpretation. This does not authorize a different definition of the target proposition or an incomparable observation set in BMA.

### § 10.5.3. Balthasar

$$
\mathbf\Pi_{\mathrm{Balthasar}}
=[0.10,\ 0.90,\ 0.10,\ 0.00,\ 0.10,\ 0.00]^\top.
$$
The proposed modality allocation is near-uniform over the modalities available in the particular case. $PRI=0$ can select a specified weak or uniform prior; it does not force maximum entropy after every observation. An information-seeking objective remains resource-bounded.

## § 10.6. M.A.G.I. ACHIRAL Profiles (Adversarial Counter-Priors)

### § 10.6.1. Samael (Telemetry Adversary)

$$
\mathbf\Pi_{\mathrm{Samael}}
=[0.85,\ 0.30,\ 0.90,\ 0.95,\ 0.80,\ +0.85]^\top.
$$
Samael tests altered or suppressed synthetic telemetry, timestamp errors, forged source metadata, and compromised acquisition assumptions in DOM_6/7/8/24. Which digests or channels remain protected is stated per scenario.

### § 10.6.2. Asmodeus (Narrative Adversary)

$$
\mathbf\Pi_{\mathrm{Asmodeus}}
=[0.95,\ 0.20,\ 0.95,\ 0.90,\ 0.95,\ -0.90]^\top.
$$
Asmodeus generates alternative synthetic messages, statements, and deletion timelines in DOM_4/13/17/26. These are test cases, not validated models of panic, deceit, or any identified person's behavior. CEP rules derived from them require independent evaluation.

### § 10.6.3. Lilith (Entropy Adversary)

$$
\mathbf\Pi_{\mathrm{Lilith}}
=[0.70,\ 0.10,\ 0.80,\ 1.00,\ 0.90,\ +1.00]^\top.
$$
Lilith tests decoy queries, redundant evidence, and misleading estimates of information gain. Redundant evidence includes repeated or multi-engine extraction of one artifact presented as independent observations (Appendix D.10), and agreement within a tolerance presented as identical replay (§ 6.3.3). $PRI=1$ means the configured endpoint of a finite parameter range. Literal immovability requires an explicitly frozen policy or zero-support prior, both separately declared; it does not follow from the number 1.

## § 10.7. Legal Position of Agent Outputs

Agent outputs are labeled analytical or synthetic records with provenance, limitations, and review status. Authentication of a system-generated output, expert reliance on it, and admissibility of its substantive content are separate questions.

Synthetic tests may be relevant to method validation while never being represented as observations of the investigated event. Reproducibility supports review; it is not by itself a sufficient showing of reliable application under FRE 702. Rules 703 and 902 do not supply automatic admission, and Rule 704(b) has a specific scope concerning criminal-case expert opinions on a defendant's mental state. [Federal Rules of Evidence](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf)

Every outward-facing conclusion identifies the proposition, model, data, uncertainty, limitations, and responsible reviewer. The system's design excludes automated legal conclusions; this is a product constraint, not a claim that every analytical phrase is prohibited by the same legal rule.

## § 10.8. Person-Level Evaluation Under a Declared Protocol

A deployment may evaluate persons who are lawfully evaluated under a declared protocol. The protocol fixes the purpose, the legal basis, the sources and tests, and the qualified evaluator before any data arrive (Appendix E.4). Records gathered for a case are not sources of an evaluation unless the protocol and its legal basis name them. A person who merely appears in a case is never the subject of such an evaluation, and no output of one enters the likelihoods of a case (§ 7.2).

Three kinds of output are distinguished by what carries the psychological statement.

1. **A consistency report** lists statements and records that cannot all be true, with competing explanations and the observation that would settle them (§ 4.4). It makes no psychological statement. A contradiction is not evidence of dishonesty.
2. **A test-based evaluation** administers a validated psychological test and applies its published scoring. The test carries the construct, and its validity evidence holds for the interpretation, use and population for which it was established. Correct scoring is evidence that the implementation behaves as specified, not that the interpretation is valid (§ 2.5.4). Coding of answers against anchored scales is a proposal to the qualified evaluator, with its source passages (§ 10.7).
3. **A model-based estimate** of a construct, such as the rating that trained raters would give a transcript on an anchored scale, is experimental and disabled by default. It reaches an evaluator only after a preregistered study has supplied validity evidence for that construct, use and population (§ 3.4, Appendix B.2). Each estimate carries its uncertainty, its validation scope and the passages it rests on.

For a model-based estimate, the evaluator records a judgement before seeing it and may depart from it, and the estimate is never the determining element of a decision about the person. The first judgement is retained unchanged; a revision after seeing the estimate is a new version (§ 2.5.1), and departures are measured from the first judgement. Agreement is assessed person by person against the agreement between independent qualified raters; matching average scores is not agreement, and consistency across repeated runs of a model is not validity evidence. A model shared between extraction and estimation makes their outputs dependent (Appendix D.10). The study fixes a withdrawal rule, including a margin for differences in error between groups of persons.

Formally, an estimate $\hat s$ of the reference rating $s^\star$ of a person enters an evaluation as an observation only through a kernel $C(\hat s\mid s^\star,\xi)$ calibrated on the study population; without one it is a proposal (§ 10.7). The reference rating is itself latent: each rater's rating observes it through the rater's own kernel, and the study estimates $C$ jointly with those kernels, so disagreement between raters is not counted as error of the estimate. Agreement is a property of the joint distribution of $(\hat s,s^\star)$ over persons, not of their marginals: equal mean ratings are compatible with no agreement or with reversed rankings. The estimate is not an observation of a case history, so it never appears in $p_k(o\mid\gamma)$.

Every kind of output excludes inference of emotions or intentions, estimates of a risk of offending or of deception, and any profile wider than the protocol's purpose. The agent configuration vector of § 10.4 is a software setting and never an estimate about a person.

---


# § 11. A.D.O.N.A.I.: Axiomatic Domain Optimization & Non-linear Arbitral Inference

## § 11.0. The Referee

A.D.O.N.A.I. is an isolated checker and controller for analytical runs. Its organizational separation and restricted permissions can improve assurance. They do not establish that it is a formally stronger, sound theory or an oracle for truth.

The referee evaluates declared model diagnostics, constraint checks, provenance status, budgets, and authorization. It has no evidence-overwrite permission and no in-run authority to change its own rules. A rule upgrade is a separate reviewed configuration event.

Its inputs include $H(q_U)$, ensemble disagreement, perturbation sensitivity, feasible-history information, and the uncertainty of those quantities. An undefined numerical gradient on a discrete graph is not an input. Optional differentiable optimizers may report their own explicitly defined gradient diagnostics.

## § 11.1. Nominal Regime: Bayesian Model Averaging and Survivorship

Nominal operation means that the selected procedure is operating within its validated scope, required diagnostics are available, and no higher-priority restriction applies. It does not require that every domain solve every proposition or that all unknown dependencies be known.

Competence estimates and covariance matrices inform the assessment but do not certify a generative model. Failure to find an inconsistency within a search budget is reported as `none_found_within_budget`, not as a proof that no inconsistency exists.

### § 11.1.1. Proposition Support Across Domains

For a defined proposition and its modeled alternative,
$$
\ln\frac{p(P\mid o)}{p(\neg P\mid o)}
=\ln\frac{p(P)}{p(\neg P)}
+\ln\frac{p(o\mid P)}{p(o\mid\neg P)}.
$$
Use conditional log factors or validated independent blocks as in § 6.2.1. A correctness covariance matrix alone is not a joint evidence likelihood and cannot repair arbitrary naive-Bayes dependence. Joining graphs records or models dependencies; it does not remove them.

A projector $\hat P=\sum_{\gamma:P(\gamma)}|\gamma\rangle\langle\gamma|$ gives $q(P)=\operatorname{Tr}(\hat P\rho_{\mathrm{cl}})$. Its reported interpretation depends on the quality and scope of $q$.

### § 11.1.2. Models Across Agents

Only compatible probabilistic components participate in
$$
p_{\mathrm{MAGI}}(\gamma\mid o)=\sum_kw_k(o)p_k(\gamma\mid o).
$$
Exact weights use model evidence. Weights proportional to $\pi_ke^{-F_k}$ are explicitly approximate unless the variational gaps vanish. Their sensitivity is disclosed, and a calibrated competence score is not automatically a model prior.

The referee may suspend use of an unvalidated aggregate while preserving its diagnostic record. It does not automatically invert a weak agent's votes or treat adversarial outputs as additional evidence.

### § 11.1.3. Conflicting Attribute Values Across Domains

The Epistemic Supremacy DAG supplies a rebuttable display preference:
$$
\omega_i=
\frac{\exp[-\lambda_{\mathrm{surv}}L_i]}
{\sum_{j\in\mathcal I}\exp[-\lambda_{\mathrm{surv}}L_j]},
\qquad \lambda_{\mathrm{surv}}\ge0.
$$
Here $\mathcal I$ contains sources asserting comparable values for the same attribute and valid-time scope. Ranks need a defined tie policy. Different attribute roles must first be distinguished.

Disagreement between executions on the same observation opportunity is not a conflict between sources. It is resolved in the observation model, through the joint kernel of § 2.5.2 or a recorded review, and does not enter $\mathcal I$, the display ranking, or the Decalogue as a case contradiction.

The canonical record retains every assertion and conflict. If reliability is used in a probabilistic model, it must instead appear explicitly in that model, where it does affect inference. A preferred display value is not silently fed back as new evidence.

### § 11.1.4. Logging in the Nominal Regime

Each result records the snapshot, source-observation identities, component models, approximation methods, calibration scope, model weights, display rankings, constraint versions, and evaluated guards. Log uncertainty and failed computations as well as successful values.

This record permits checking which premises produced an analytical result. It does not turn an approximate result into an exact one.

## § 11.2. Sub-Threshold Regime: Topological Tension

Retain $\mathbf T_U$ as the legacy name of a scalar sensitivity diagnostic; it is not a tensor merely because it summarizes a graph. For a fixed, nonempty set of comparable edge predicates $\mathcal E_U$, define
$$
T_e(\delta)=|q(e\mid o)-q(e\mid o\oplus\delta)|,\qquad
\mathbf T_U(\delta)=
\sqrt{\frac{1}{|\mathcal E_U|}\sum_{e\in\mathcal E_U}T_e(\delta)^2}.
$$
Thus $0\le\mathbf T_U\le1$. The fixed predicate set prevents an attack from changing the denominator by adding irrelevant edges. New predicates are reported separately. An empty comparison set yields `not_applicable`.

For a declared attack set,
$$
\mathbf T_U^\star(\beta_{\mathrm{budget}})
=\sup_{\delta\in\Delta(\beta_{\mathrm{budget}})}\mathbf T_U(\delta).
$$
The largest value found by a bounded search is a lower bound on this supremum, not a certified robustness upper bound. A perturbation maximizing free energy need not maximize $\mathbf T_U$; report the objective actually optimized.

Large sensitivity can reflect legitimate ambiguity, threshold behavior, model instability, or adversarial vulnerability. It does not prove missing evidence, fabrication, or proximity to a false narrative. A minimal inconsistent subset similarly demonstrates modeled inconsistency, not intent.

Optional graph curvature is a descriptive graph statistic unless a validation study establishes a relationship to the target failure. Its algorithm, weight convention, and measured runtime must be specified; no universal complexity or diagnostic-power claim is made.

## § 11.3. The Decalogue: A Typed Invariant System

### § 11.3.0. Framework

The Decalogue retains ten names but distinguishes history constraints, observation diagnostics, and system controls. Only justified history-level predicates define $\Gamma_{\mathcal D}$. Observed records may be noisy, incomplete, or contradictory; their existence is retained.

| Invariant | Type in v. 15 | Applicability | Failure response |
|---|---|---|---|
| $\mathcal D_1$ Temporal | Conditional history constraint / time diagnostic | Typed causal relations and clock model | Identify infeasible constraints or uncertain ordering |
| $\mathcal D_2$ Quantity | Conditional accounting/physical model | Defined system boundary, units, sources and sinks | Residual and model review; hard exclusion only when justified |
| $\mathcal D_3$ Custody | Artifact/system control | Protected artifact and custody reference | Quarantine affected processing; disclose the defect |
| $\mathcal D_4$ Non-bilocation | Conditional physical-identity constraint | One physical entity with known error bounds | Review identity and observations |
| $\mathcal D_5$ Dwell | Conditional motion model | Specified entity/transport class | Review feasibility and model assumptions |
| $\mathcal D_6$ Double entry | Accounting diagnostic / conditional constraint | Complete, aligned ledger scope | Flag imbalance without deleting the records |
| $\mathcal D_7$ Non-demolition | System control | All analytical processing | Stop affected processing on integrity failure |
| $\mathcal D_8$ Authority | System control | Jurisdiction, purpose, actor and action | Deny unauthorized action |
| $\mathcal D_9$ Privilege/protection | System control | Material-specific restrictions | Quarantine or deny disclosure |
| $\mathcal D_{10}$ Dependence accounting | Model/governance control | Known and estimated dependencies | Reject unsupported inference or require qualification |

These are not all hyperplanes or polyhedra. Euclidean motion bounds can define second-order cones; discrete integrity checks have a different structure. A finite operational check is decidable when its inputs and procedure are specified, but checking every possible history may still be computationally infeasible. A check whose required input failed extraction or was declined as unsupported returns `UNKNOWN` (§ 2.1.3), never `PASS`. So does a check that relies on an execution which does not replay and has no retained output. For system-level controls ($\mathcal D_3$, $\mathcal D_7$–$\mathcal D_9$) `UNKNOWN` is handled as failure; for object-level checks it is an explicit incomplete-analysis status (§ 2.7.4).

Satisfiability on an empty record does not imply satisfiability for an actual case. Adding hard predicates shrinks the feasible set at fixed $\Gamma$; posterior probabilities after renormalization can rise or fall. This is ordinary conditioning, not an incompleteness theorem or a guarantee that a former conclusion becomes its negation.

### § 11.3.1. Temporal Causality and Linearity ($\mathcal D_1$, conditional object-level)

For a genuinely causal relation $u\to v$ with minimum modeled delay $\ell_{uv}\ge0$, impose on latent event times
$$
t_v-t_u\ge\ell_{uv}.
$$
Observed timestamps constrain those latent times through intervals or clock likelihoods. A collection of interval and difference constraints is feasible only if it has a joint solution. Pairwise checks alone do not establish global feasibility.

Strictly positive-delay directed cycles are infeasible; zero-delay equivalence or noncausal graph cycles need not be. A temporal constraint system can be checked through its difference-constraint graph, where a negative cycle in the standard upper-bound encoding certifies infeasibility. Mere edge direction in the property graph is not proof of causality.

### § 11.3.2. Quantity Conservation ($\mathcal D_2$, conditional object-level)

For a defined boundary and quantity $Q$,
$$
\Delta\mathrm{stock}_Q
=Q_{\mathrm{in}}-Q_{\mathrm{out}}
+Q_{\mathrm{generated}}-Q_{\mathrm{consumed}}+\epsilon_Q.
$$
Specify units, observation coverage, transformations, uncertainty, and allowed residuals. Money can be created or extinguished through credit and other transactions; bytes can be copied; currencies require conversion conventions. Neither obeys an unconditional closed-system conservation law over arbitrary graph edges.

A residual can indicate missing records, measurement error, an incorrect boundary, or a substantive anomaly. Hard exclusion applies only to a validated latent-world constraint, not to the mere presence of an imbalanced observed record.

### § 11.3.3. Chain-of-Custody Integrity ($\mathcal D_3$, artifact/system-level)

Recompute declared digests against recorded acquisition and landing references. Verify signatures, sequencing, canonical serialization, and anchor references within the specified trust model.

A failed check blocks affected artifact use pending review. It does not assign zero probability to every possible factual history or reject the entire case automatically. A successful check establishes the checked byte/provenance relationship, not truth of the artifact's contents.

### § 11.3.4. Identity Uniqueness and Non-Bilocation ($\mathcal D_4$, conditional object-level)

For a single physical entity with positional tolerance $\varepsilon_{\mathrm{pos}}$ and speed bound $v_{\max}$,
$$
|t_2-t_1|\le\varepsilon_t
\quad\Longrightarrow\quad
d(p_1,p_2)\le v_{\max}\varepsilon_t+\varepsilon_{\mathrm{pos}}.
$$
This follows from $\mathcal D_5$. The earlier bound omitted the travel term and was not its stated finite-tolerance corollary.

The assumption of one physical entity must itself be supported. Shared accounts, cloned credentials, remote access, and uncertain identity links are not physical bilocation.

### § 11.3.5. Spatiotemporal Dwell Feasibility ($\mathcal D_5$, conditional object-level)

A specified trajectory model may require
$$
d(p(x,t_1),p(x,t_2))
\le v_{\max}(x)|t_2-t_1|+\varepsilon_{\mathrm{pos}}.
$$
The distance metric, coordinate system, transport class, clock error, and positional-error interpretation must be declared. Interval timestamps require a joint feasibility test rather than arbitrary midpoint substitution.

A violated bound challenges at least one modeled assumption or observation. It does not by itself identify which one is false.

### § 11.3.6. Double-Entry Financial Equilibrium ($\mathcal D_6$, accounting diagnostic)

For a complete journal in one declared accounting basis and currency,
$$
\sum_{j\in J}\mathrm{debit}_j-\sum_{j\in J}\mathrm{credit}_j=0
$$
up to documented rounding. Partial extracts, unmatched periods, differing recognition rules, and currency conversion can produce apparent imbalance.

Intercompany receivables and payables require reconciliation of entity scope, timing, currency, and adjustments. The observation that a ledger is unbalanced can itself be relevant evidence. It must not be removed by an unconditional hard filter.

### § 11.3.7. Non-Demolition Provenance ($\mathcal D_7$, system-level)

Analytical operations leave committed evidence bytes and historical versions unchanged. Enforce this with permissions, independent digest checks, append-only interfaces, and retention controls.

An instrument commutation test verifies an algebraic property; it does not verify storage immutability. Correlated beliefs may update when any informative observation arrives, including beliefs about an unmeasured domain. “Non-demolition” here refers to source preservation, not frozen marginal beliefs.

### § 11.3.8. Statutory and Regulatory Compliance ($\mathcal D_8$, system-level)

$\Lambda$ records the authorized actor, purpose, data scope, action, jurisdiction, duration, and applicable restrictions. The enforcement service checks these conditions at execution, including revocation. Disclosure made by processing, such as a query or upload to an external service, is an action under $\Lambda$ and is denied unless authorized.

Policy-as-code implements selected rules; it does not prove universal compliance. Applicable data protection, criminal-data rules, health privacy, transfer restrictions, preservation duties, and AI obligations require a use-specific assessment recorded in Appendix E's manifest.

### § 11.3.9. Privilege Quarantine and Data Protection ($\mathcal D_9$, system-level)

Privilege release, access to identifying data, and export of derived information are separate permissions. Use a documented review procedure appropriate to the jurisdiction and material. A non-waiver order, enclave attestation, or pseudonym alone is insufficient authorization.

Test enforcement against direct access, model-generated queries, logs, caches, backups, and derived-linkage attempts. A language model returning no rows is not evidence that the backend denied an unauthorized query.

### § 11.3.10. Epistemic Interface Cut Accounting ($\mathcal D_{10}$, system-level)

Record known shared sources, shared extraction components and reference snapshots, reviewers, derived-from relationships, identity hypotheses, and latent dependence assumptions. Audit both included and omitted dependencies and the sensitivity of conclusions to plausible alternatives.

$Ec_{\mathrm{info}}$ is a partition-dependent diagnostic, not a mandatory monotone invariant. Merging all domains can make a cross-partition sum zero without eliminating any dependence. Pairwise mutual information or covariance does not describe every higher-order dependence.

Physical placement supports query execution but does not imply containment of an epistemic cut. Verify that required factors can be retrieved and evaluated; do not infer statistical independence from co-location.

## § 11.4. Epistemic Indeterminacy Index and Human Oversight

The revised $EII_U$ is an explicitly proposed triage score, not a calibrated probability or universal indeterminacy measure. It avoids the original multiplicative blind spot and dependence on an arbitrary action offset.

Fix a local history projection $f_U:\Gamma\to\Gamma_U$ and its pushforward $q_U(u)=\sum_{\gamma:f_U(\gamma)=u}q(\gamma)$. For this available finite distribution on $N_U=|\Gamma_U|\ge1$ alternatives, define
$$
h_U=
\begin{cases}
H(q_U)/\ln N_U,&N_U>1,\\
0,&N_U=1,
\end{cases}
\qquad
a_U=1-\max_\gamma q_U(\gamma).
$$
Let $t_U\in[0,1]$ be a declared perturbation-sensitivity estimate. For compatible component distributions and weights $w$, define $j_U=J_w/H(w)$ when $H(w)>0$, and $j_U=0$ for a single effective component. This gives $j_U\in[0,1]$. Then
$$
EII_U=\max\{h_U,a_U,t_U,j_U\}
$$
over the applicable, available components. The report always includes the component vector. A required component that is unavailable or unreliable generates an explicit status flag; it is never silently replaced by zero.

The entropy denominator requires a declared complete support or an approximation with disclosed omitted mass. A finite search's maximum sensitivity is not a safety certificate. Consequently $EII_U$ cannot by itself authorize a determination. Separate gates cover model validity, provenance, authority, important unresolved alternatives, hard conflicts, and mandatory human review.

A small MAP action gap $\Delta S_U$ remains a diagnostic, with an explicit status when no runner-up is known. Posterior mass or certified tail bounds are preferable for concentration. $S_{\mathrm{ref}}=\min S$ is retired because it can vanish and changes under an irrelevant additive action constant.

The oversight packet shows source-grounded supporting and contrary observations, competing histories, assumptions, approximation limits, fragile predicates, and the controller's reason for escalation. Reviewers may request further authorized work, issue a reasoned analytical determination, or decline use. Legal decisions remain with the relevant human authority.

---

# § 12. Interaction Dynamics: The Referee's Control Flow

## § 12.0. Controller per Sub-Graph

For each scoped sub-graph $U$, the controller $\mathcal M_U$ operates on a versioned inference epoch. The epoch fixes its evidence snapshot, configuration, authority, transition budget $B_U\in\mathbb N$, deadline, and no-progress limit. A record amendment or re-extraction during the epoch does not change its snapshot. It blocks automated commitment of results that use the superseded input and enters analysis through the revision event $r$ (§ 12.2).

A single serialized decision evaluates guards against one consistent state. A critical authorization or integrity failure can stop affected processing from any running state. An external human stop has priority over analytical progress. No agent can bypass these gates.

## § 12.1. States

### § 12.1.1. Nominal

`NOMINAL` evaluates a candidate analytical result against release criteria. All required diagnostics must be available and within the procedure's validated scope. Validated scope includes the kernel scope of every extraction the result uses (§ 2.5.2).

A ready result may be recorded as an automated analytical result where policy permits. If human approval is mandatory, readiness routes to `ESCALATED`. An uncertain or incomplete result proceeds to authorized analysis or escalation; low entropy alone never triggers commitment.

### § 12.1.2. Active

`ACTIVE` performs bounded queries, refinement, alternative-model checks, or synthetic stress tests. Each completed step decrements the epoch budget, including steps that return to `NOMINAL`. A failed or unsupported extraction may be retried by an alternative authorized method; when none exists, the missing observation remains an unresolved reason. Every attempt, including failures and repeated runs of a stochastic extraction, is retained as part of one joint opportunity and its selection model; an output is never chosen by its content.

Progress is defined for the particular target, such as resolving an identified missing observation or improving a certified approximation bound. Entropy need not decrease after every informative observation. The no-progress counter resets only under its registered progress predicate; the total epoch budget never resets within an epoch.

### § 12.1.3. Escalated

`ESCALATED` closes automated work for the current epoch and presents the review packet. Waiting for a person has no guaranteed completion time.

An authorized continuation creates a new child epoch with a reason, revised scope if needed, and an explicitly approved budget. A reasoned human analytical determination is recorded with its author and uncertainty. A refusal or stop produces `HALTED` with a reason. None of these actions rewrites earlier results.

### § 12.1.4. Committed

`COMMITTED` means that a versioned analytical result has been recorded under the applicable release policy. It does not mean a legal judgment, verified truth, or admissibility ruling.

The result includes its evidence snapshot, model-relative status, alternatives, limitations, and review status. Synthetic observations are excluded from factual evidence; synthetic test results may be attached as method-validation material.

### § 12.1.5. Halted

`HALTED` records the reason work stopped: authority failure, integrity failure, declined use, human stop, or another registered critical condition. It is absorbing within the epoch.

New evidence does not automatically lift a human stop or restore revoked authority. Resumption requires a new authorized epoch and remediation of the relevant stop condition.

## § 12.2. Guards and Transitions

Guards are evaluated in the following priority order. Each effective guard is its raw condition conjoined with the negation of every earlier applicable guard, so transitions are mutually exclusive even when raw conditions overlap.

| Priority / label | Source | Condition | Destination / effect |
|---|---|---|---|
| 0 / $g_0$ | NOMINAL, ACTIVE, ESCALATED | Critical authority/integrity failure or human stop | HALTED; preserve record and reason |
| 1 / $g_5^{\mathrm{budget}}$ | NOMINAL, ACTIVE | Deadline, total budget, or applicable no-progress limit exhausted | ESCALATED |
| 2 / $g_6$ | NOMINAL, ACTIVE | Empty/zero-support model, required diagnostic failure, or mandatory immediate review | ESCALATED |
| 3 / $g_2$ | NOMINAL | All release criteria met and automated analytical release authorized | COMMITTED |
| 4 / $g_6^{\mathrm{review}}$ | NOMINAL | Result ready but human approval required | ESCALATED |
| 5 / $g_1$ | NOMINAL | Further analysis needed and a lawful feasible action exists | ACTIVE |
| 6 / $g_4$ | ACTIVE | Analysis complete; diagnostics ready for release evaluation | NOMINAL; budget unchanged except consumed step |
| 7 / $g_3$ | ACTIVE | Further lawful action exists and budget remains | ACTIVE; execute one bounded step |
| 8 / $g_5$ | NOMINAL, ACTIVE | No earlier guard applies | ESCALATED with unresolved reason |
| Human / $h_1$ | ESCALATED | Authorized continuation with new budget and reason | New child epoch starts ACTIVE |
| Human / $h_2$ | ESCALATED | Authorized, reasoned analytical determination; no critical failure | COMMITTED with human review status |
| Human / $h_3$ | ESCALATED | Decline use or stop | HALTED |
| Revision / $r$ | Completed epoch | New evidence/model version and valid authorization | New linked epoch; prior epoch retained |

A mandatory tie/ambiguity review is a registered policy condition within $g_6$, not a simultaneously competing automatic-release guard. An extraction used outside its kernel scope is a required-diagnostic failure under $g_6$ unless the result excludes it under a rule declared before the epoch that does not depend on the extraction's content, and states the limitation. Supersession of an input used by the epoch is a mandatory-review condition within $g_6$. An execution that does not replay identically and has no retained-output reference (§ 13.2) is a required-diagnostic failure under $g_6$. A field mapped by an inference step carries its kernel scope like any extraction. No output of a person-level evaluation (§ 10.8) is an input of a case epoch, and none satisfies a release criterion. A lawful feasible action under $g_1$ and $g_3$ lies in $\mathcal A(\Lambda)$; obtaining authority for a disclosure is never an automated step and reaches a person only through `ESCALATED`. Human controller events $h_i$ are distinct from human review of a record, which appends a successor version (§ 2.5.1) and enters through $r$. Diagnostic thresholds and approximation-quality requirements are recorded in Appendix C.

Human events are serialized with system events. Authorization is rechecked at commitment. If a stop and a determination are pending together, the stop takes priority. An epoch in `COMMITTED` or `HALTED` has no further internal transitions.

## § 12.3. Properties

**Determinism ▩** Given the same fully specified inputs, guard predicates, and event schedule, priority evaluation selects one transition. This says nothing about an unspecified language-model call or a different streaming schedule.

**Bounded automated work ▩** Every automatic evaluation or action consumes positive epoch budget and is itself time-bounded. Therefore an epoch performs finitely many automated steps before commitment, escalation, or halt. Alternating NOMINAL/ACTIVE does not reset the bound. Appendix D states the ranking argument.

**Preservation ▩** Analytical transitions append records and preserve historical evidence under I1. This property depends on enforced permissions and storage controls, not merely the state diagram.

**No unsupported release ▩** Missing required metrics, empty feasible support, unresolved mandatory review, or critical failures cannot take the automated commit branch under the stated guards.

**Human latency ▩** The controller bounds automated work. It does not guarantee that a human will decide, that new evidence will arrive, or that the entire investigation terminates.

## § 12.4. Logging and Legal Position

Log the pre-state, raw and effective guards, relevant metric values and uncertainty, chosen transition, remaining budget, snapshot, configuration, authority, and actor identity. Failed operations and unavailable values are first-class events.

Oversight includes the ability to understand limitations, inspect contrary evidence, correct mistaken inputs through versioned updates, and stop or decline use. Human involvement is substantive when the reviewer has time, information, competence, and authority; a click alone is not proof of effective oversight.

The legal assessment depends on intended use, jurisdiction, and current law. The controller implements proposed safeguards; it does not establish regulatory conformity or court acceptance.

---


# § 13. Domain Mapping Strategy: The Metamathematical Manifestation

## § 13.1. The Ingestion Mapping, Array Unrolling, and Epistemic Voids

Each repository domain specifies source types, fields, events, junction mappings, ontology classes, and analytical patterns. A versioned ingestion map preserves source references while producing typed assertions. Populating a field from an extracted claim creates a new assertion version. Its content reports what the source states, but its origin is the extraction: it is an inference unless every step that produced it replays identically (§ 6.3.3, § 13.2). A mapping step that applies a fixed rule to an extracted value, such as relocating or retyping it, is a deterministic transformation and adds no support beyond its input; a step that interprets, resolves references or selects among candidates is an inference with its own provenance. Formally, a field value $y$ is produced by the composed channel
$$
K_{\mathrm{field}}(y\mid r,\xi,\xi')=\sum_oK_{\mathrm{map}}(y\mid o,\xi')\,K_{\mathrm{ext}}(o\mid r,\xi),
$$
where a fixed-rule step is the point mass $K_{\mathrm{map}}(y\mid o,\xi')=\mathbb 1\{y=m(o)\}$. If the step reads only $o$, then $\gamma\to r\to o\to y$ is a Markov chain and $I(\gamma;y)\le I(\gamma;o)$ for either kind of step (Appendix D.10): such a mapping can only preserve or lose information about the history. A step that also reads other records or a reference source, as resolving references does, is a joint extraction with those inputs; its output can carry information that $o$ lacks, and those inputs are dependencies of the field (§ 6.1.2). It is called a functor only if source and target categories and preservation of identities/composition are actually defined.

Array unrolling produces one derived row per declared element, with a stable source observation and array path. It does not create independent measurements or independent tensor factors. Empty arrays, absent fields, explicit nulls, malformed input, failed or declined extraction, and unavailable sources are different states. A failed or declined extraction is never a negative observation and is not imputed; whether it is informative is a question for the selection model.

An Epistemic Void marker records an expected but unavailable observation:
$$
\text{VOID}=
\langle\text{expected\_field},\text{reason},\text{scope},
\text{source\_reference},\text{observation\_policy}\rangle.
$$
If absence is uninformative conditional on the current model, the posterior remains the prior for that component. A prior of 0.9 does not become 0.5 merely because no new measurement arrived. Informative missingness requires a selection model.

## § 13.2. Instruments, Masking, and Temporal Linearity

Repository fields are translated into normalized observation models or clearly labeled deterministic transformations. A transformation being deterministic does not make the transformed assertion certainly true. A transformation is labeled deterministic only if it replays identically from the same inputs under the pinned manifest, the second replay class of § 6.3.3; reproduction within a declared numerical tolerance belongs to the third class and is not a deterministic transformation. Otherwise it is treated as an inference and every realized output is retained, because a new run draws a new output from the extraction channel (§ 2.5.2). A reference to a retained output carries the output's content digest under the canonical serialization of § 2.0, the location of the retained copy, and the retention class that governs it (Appendix F). A location without a digest does not identify the output.

Masking is a declared channel $K_{\mathrm{mask}}(\tilde r\mid r,\Lambda)$, with a threat model and potential information loss. A program restricted to $\tilde r$ may satisfy a conditional-independence statement about its direct input while $\tilde r$ still reveals sensitive information. That statement is not a privacy proof.

Temporal constraints use typed relations and event-time uncertainty. Bidirectional communication and ownership cycles can be legitimate. Syntax, directionality, referential integrity, and temporal feasibility are independently checked.

## § 13.3. Epistemic Supremacy DAG and Identity Hypotheses

The ontology's hierarchy describes types or source-display preferences according to its declared role. Type subsumption, source reliability, legal authority, and posterior probability are not interchangeable ranks.

A public register can be authoritative for a defined filed fact while being incomplete, outdated, or uninformative about beneficial control. Attribute validity is specific to the assertion and period; permanent artifact retention does not make a company's address or ownership permanently current.

Identity hypotheses remain overlays until a justified resolution policy authorizes a versioned link. The model retains uncertainty, competing aliases, and source dependence. Category-theoretic language such as “cocone” is optional structural notation and does not itself supply identity evidence.

## § 13.4. Transversal, Counter-Active Inference, and Selection

Transversal retrieves relevant observations across domains under authority and budget. ACHIRAL examines declared synthetic failure cases. The referee evaluates the resulting diagnostics and model-relative alternatives.

Selection uses the normalized joint model and applicable constraints of § 8. Source records, display preferences, agent proposals, and selected histories remain distinguishable throughout. No repository META label upgrades a pattern match into a legal conclusion or a proof of intent.

## § 13.5. Global Notation Register

Natural logarithms are used throughout; entropies are in nats. Indices $d$, $k$, $j$, $m$, and $t$ denote domains, models/agents, observation blocks, pattern rules, and discrete history positions respectively. An index changes role only within an explicitly local definition. The modality index $\varsigma$ is distinct from the domain index $d$ and is a function of the observation opportunity. $r$ denotes a raw artifact in § 2.3, § 2.5.2, § 6.1 and Appendix D.10, the held-out block count in § 6.2.2, and the revision event in § 12.2. $\mathcal D_k$ in Appendix A.2 is a set of modalities, distinct from the Decalogue rules $\mathcal D_1,\ldots,\mathcal D_{10}$.

### § 13.5.1. State Space and Amplitudes

| Symbol | Meaning |
|---|---|
| $\Gamma$, $\gamma=(g_0,\ldots,g_T)$ | Declared finite history set and one joint-state history |
| $\Gamma_{\mathcal D}$ | Histories satisfying applicable hard constraints; not a legal-admissibility set |
| $\mathcal H=\ell^2(\Gamma)$ | Optional Hilbert-space encoding |
| $p_k(\gamma\mid o)$, $q_k(\gamma)$ | Exact model posterior and its stated approximation |
| $\rho_{\mathrm{cl}}=\operatorname{diag}(q)$ | Canonical classical case-state encoding |
| $\vert \psi_\phi\rangle$, $\rho_\psi$ | Optional pure amplitude encoding, distinct from $\rho_{\mathrm{cl}}$ |
| $H(q)$, $H_{\mathrm{vN}}(\rho)$ | Shannon and von Neumann entropy; equal for $\rho_{\mathrm{cl}}$ |
| $q(e)$, $q(v)$ | Marginals of explicitly modeled predicates |
| $\gamma^\star$, $\vert \psi_{\mathrm{selected}}\rangle$ | Selected MAP history and its display basis vector |
| $\Pi_{\mathcal D}$, $\hat P$ | Feasibility and proposition projectors |

### § 13.5.2. Inference and Measurement

| Symbol | Meaning |
|---|---|
| $o$, $O'$ | Observed data and a prospective observation |
| $C_d(o\mid z,\xi)$ | Calibrated conditional outcome kernel; $\xi$ comprises acquisition conditions and the extraction process and is suppressed where fixed |
| $L_{d,o}(\gamma)$ | Normalized observation likelihood |
| $M_{d,o}$, $E_{d,o}=M_{d,o}^{\dagger}M_{d,o}$ | Instrument operator and effect |
| $F_k$, $\epsilon_k$ | Variational free energy and nonnegative variational gap |
| $S_k(\gamma;o)$, $Z_k(o)$ | Negative log joint and model evidence |
| $\pi_k$, $w_k$, $\tilde w_k$ | Proper model prior, exact posterior weight, approximate weight |
| $\boldsymbol\pi_k$ | Modality configuration vector, distinct from scalar $\pi_k$ |
| $\varsigma$ | Declared modality of an observation opportunity; indexes $\boldsymbol\pi_k$ and $\tau_{k,\varsigma}$ |
| $\mathrm{BF}_{a:b}$ | Bayes factor for specified compatible model comparisons |
| $G(a;P)$ | Defined information/cost/risk action objective |
| $r$, $a$, $\eta$, $\mu$ | Raw sensory inputs, actions, latent external variables and internal variational parameters, as locally defined |
| $K_{\mathrm{mask}}$ | Masking channel with declared authority and information-loss semantics |
| $K_{\mathrm{ext}}$ | Extraction channel from a raw artifact to a recorded outcome; deterministic extraction is its point-mass case |
| $K_{\mathrm{map}}$, $K_{\mathrm{field}}$, $y$, $m$ | Mapping channel from an extracted outcome to a field value $y$, its composition with $K_{\mathrm{ext}}$, and a fixed mapping rule $m$ (§ 13.1) |
| $\sim_{\varepsilon}$, $\varepsilon_{\mathrm{rep}}$, $c$ | Tolerance relation on outputs, its declared tolerance, and a declared coarsening (§ 6.3.3) |
| $t_D$, $\mathcal Z_{\mathrm{tz}}$ | Start of a stated local day and the declared set of admissible time-zone offsets (§ 9.3.1) |
| $\hat s$, $s^\star$, $C(\hat s\mid s^\star,\xi)$ | Person-level estimate, reference rating, and its calibrated kernel (§ 10.8) |
| $J_w$ | Weighted Jensen–Shannon disagreement |
| $K_{AB}$, $W_m(A,B)$ | Similarity-ranking score and explicit temporal-window predicate |
| $\omega_i$, $\lambda_{\mathrm{surv}}$ | Source display-preference weights and strength |

### § 13.5.3. Structure, Arithmetization, and Agents

| Symbol | Meaning |
|---|---|
| $\mathcal G=(\mathcal V,\mathcal E)$, $U$ | Typed graph and scoped sub-graph |
| $\mathcal C_\Sigma$ | Optional category of instances of an explicitly defined schema |
| $\mathsf F_{ij}$ | Specified graph/schema mapping; a functor only with the required structure |
| $S_i$, $W_0$, $A_0$ | Formal theory where defined, conditional world assumptions, system rules |
| $G_1$, $G_2$ | Incompleteness theorems under their mathematical hypotheses |
| $g$, $G_{\mathrm{code}}(g,\nu)$ | Coordinate tuple and versioned integer encoding |
| $\nu$, $\operatorname{zz}(t)$ | Codebook/schema version code and signed-integer encoding |
| $Y_i$, $X_i$, $p_i$ | Observable binary vote, latent correctness, competence probability |
| $\hat\Sigma$, $Ec_{\mathrm{info}}$, $Ec_{\mathrm{phys}}$ | Estimated correctness covariance and distinct epistemic/physical cut diagnostics |
| $\Theta_k=(\mathbf\Pi_k,\boldsymbol\pi_k)$, $\Phi$ | Agent configuration and declared interpretation map |
| $\Delta$, $\delta$, $\beta_{\mathrm{budget}}$ | Authorized synthetic attack family, perturbation, and budget |
| $f:\Gamma\to\mathcal Z$ | Coarse representation map |

### § 13.5.4. Arbitration, Control, and Persistence

| Symbol | Meaning |
|---|---|
| $\mathcal D_1,\ldots,\mathcal D_{10}$ | Typed Decalogue rules |
| $\mathbf T_U$, $T_e$ | Scalar graph sensitivity and edge sensitivity |
| $\Delta S_U$ | MAP action gap with search-status qualification |
| $EII_U$, $(h_U,a_U,t_U,j_U)$ | Proposed triage score and its component diagnostics |
| $\mathcal M_U$, $B_U$, $c_U$ | Epoch controller, total transition budget, no-progress counter |
| $g_i$, $h_i$, $r$ | Prioritized automatic guards, human events, and versioned revision event |
| $\Lambda$, $\mathcal A(\Lambda)$ | Recorded authority and allowed action set |
| $T_{\mathrm{snap}}$ | Fixed evidence-snapshot identifier/time |
| $t_{\mathrm{event}},t_{\mathrm{acq}},t_{\mathrm{land}},t_{\mathrm{tx}}$ | Event, acquisition, landing, and transaction times |
| I1, I2 | Evidence preservation and measured performance-isolation requirement |

### § 13.5.5. Register Maintenance

Every new symbol requires a type, domain, units if applicable, and definition before use. Field names remain literal code identifiers; mathematical subscripts use LaTeX subscripting rather than escaped underscores. Model, schema, ontology, codebook, parameter, and legal-policy versions are distinct. “Instrument” denotes only the measurement operator of § 7.2. Processing methods and their implementations are not instruments; an extraction enters inference only through its kernel.

Retired semantic claims are not retained as aliases: $\psi_{\mathrm{truth}}$ is replaced by $\psi_{\mathrm{selected}}$; the pure-state entropy shortcut, phase-based truth elimination, universal $D_{\mathrm{crit}}$, and absolute-action normalization of $EII$ are removed.

## § 13.6. What the Framework Closes and What It Leaves Open

The revision specifies a coherent finite probabilistic baseline, normalized observation updates, explicit model averaging, qualified action selection, typed constraints, and a bounded controller. These definitions make implementation and criticism possible.

The empirical questions remain open: whether the source models are adequate; whether calibration transfers between cases; whether the Hexad improves results over simpler baselines; whether the proposed triage metrics improve human decisions; and whether an implementation meets latency, security, privacy, and reproducibility requirements. Whether a model-based person-level estimate adds anything over qualified raters is open for every construct (§ 10.8). Whether a deployment's boundary, egress paths and processor agreements conform to $\Lambda$, and whether an implementation may lawfully be used under its licence, are assessments of that deployment (Appendix E); this specification does not settle them.

The optional quantum-like extension has no demonstrated advantage over the classical baseline. Integer encoding does not supply a forensic application of incompleteness. The conditional concentration theorem requires assumptions that must be tested, not inferred from the number of domains.

Publication as a research proposal is distinguishable from use as a validated forensic method. Appendices A–H provide the specification, proof obligations, evaluation protocol, and repository alignment necessary for the next stage.

---

# Appendix A ▩ Reproducibility Manifest and Configuration Map

## A.1. Manifest contract

No deployment bill of materials or calibration dataset was supplied with v. 14 or found in the inspected repository files. None has been supplied since; infrastructure configuration for part of a deployment does not replace the manifest. The following is a required manifest schema. Unprovided values are explicitly `not_supplied`; they are not represented as pinned or validated artifacts.

| Group | Required content |
|---|---|
| Source | White-paper version, repository commit, schema/ontology/codebook/Decalogue versions |
| Scope | Case identifier, proposition definitions, candidate-history construction, snapshot and authority |
| Observation model | Outcome spaces, source groups, calibration datasets, kernels, nuisance variables, missingness model |
| Inference | Priors, factors, model evidence method, variational family, optimizer, stopping rule, numerical precision |
| Software | Repository revision, dependency lockfiles, container/model digests, query-engine versions |
| Models | Exact provider/model identifier, weights or immutable release identifier where available, prompts and tool schemas |
| Executions | Each execution's method, implementation release and configuration, component digests, input versions, reference copies consulted, and, for any execution that does not replay identically, the reference to its retained output (digest, location, retention class) |
| Randomness | Seeds, sampling settings, nondeterministic components, replay acceptance criteria |
| Hardware | Runtime profile, accelerator, firmware/attestation configuration, regions and quotas |
| Agents | $\Theta_k$, $\Phi$ version, modality policy, proposal constraints and comparison protocol |
| Control | Thresholds, budgets, deadlines, release policy and escalation criteria |
| Custody | Canonical serialization, digests/signatures, sequencing, anchors, retention and disposition policy |
| Evaluation | Dataset split IDs, provenance groups, reference-label procedure, metrics, intervals and failures |

A manifest validator rejects a claim of reproducible deployment when a required component is missing. A conceptual experiment may proceed with explicitly chosen synthetic values, identified as such.

## A.2. Proposed $\Phi_{\mathrm{v15}}$

This revision supplies a transparent experimental mapping. It is new specification, not a reconstruction of an implemented or validated v. 14 map.

For a finite latent configuration $\eta\in\mathcal E_\eta$, reference $\eta_0$, and declared nonnegative discrepancy $D$,
$$
p_k(\eta)=
\frac{\exp[-\lambda_{\max}PRI_kD(\eta,\eta_0)]}
{\sum_{\eta'}\exp[-\lambda_{\max}PRI_kD(\eta',\eta_0)]},
\quad 0<\lambda_{\max}<\infty.
$$
At $PRI=0$ this is uniform on the chosen finite support. At $PRI=1$ it remains updateable wherever support is positive. A frozen adversarial policy uses a separate `adaptation_enabled=false` flag.

A reproducible policy map can use the following deterministic transformations, with all endpoint parameters specified in the manifest:

| Output | Proposed transformation | Interpretation |
|---|---|---|
| Discrepancy threshold | $\theta_k=\theta_{\max}-(\theta_{\max}-\theta_{\min})PCS_k$ | Larger PCS flags smaller discrepancies |
| Alternative-proposal probability | $p_{\mathrm{alt},k}=DPI_k$ | Frequency within synthetic/proposal policy |
| Shortcut-test probability | $p_{\mathrm{shortcut},k}=SRV_k$ | Synthetic attack choice, not human behavior |
| Attack search breadth | $b_k=b_{\min}+\lfloor(b_{\max}-b_{\min})TTH_k\rfloor$ | Integer bounded candidate count |
| Synthetic response delay | $d_k=d_{\min}+(d_{\max}-d_{\min})(RAL_k+1)/2$ | Chosen operational meaning of the signed axis |
| Adaptation rate | $\alpha_k=\alpha_{\min}+(\alpha_{\max}-\alpha_{\min})(1-PRI_k)$ | Applies only when adaptation is enabled |
| Decoding temperature | $\tau_k=\tau_{\min}+(\tau_{\max}-\tau_{\min})DPI_k$ | Provider-supported range, independently logged |
| Seed | Explicit `seed_k` field | A seed is not derived from an unrecorded personality label |

For a modality-informed probabilistic experiment, set $\tau_{k,\varsigma}=\exp[c(\pi_{k,\varsigma}-1/|\mathcal D_k|)]$ with finite declared $c$, and use the normalized powered likelihood of § 10.4. $\mathcal D_k$ is the set of available modalities and $\pi_{k,\varsigma}$ is the component of $\boldsymbol\pi_k$ for modality $\varsigma$. This is one testable family, not a requirement to alter calibrated likelihoods in deployment.

None of these numerical mappings licenses psychological claims. Different mappings require a new version and comparative evaluation. The inherited profile vectors alone do not fully specify an agent.

## A.3. Runtime profiles

The paper's Ray/GKE proposal and the repository's Cloud Run/LangGraph/Appsmith roadmap are alternative or composable design candidates. A deployment must state which service owns inference, orchestration, policy enforcement, persistence, and human review.

Claims about confidential execution require a verified product configuration and attestation path. A roadmap field or proposed API flag is not implementation evidence. The snapshot inspected for v. 15 contained specifications and roadmap tables, not executable deployment code demonstrating these properties. Since then, infrastructure configuration for part of the foundation (identities, keys, network perimeter, storage and an empty graph database) has been written in a separate repository and mapped against this paper ticket by ticket in the specification repository. That configuration is not validation evidence: no run manifest, attestation record or acceptance test result has been supplied, and the mapping found requirements of this paper that parts of the plan do not yet meet. The roadmap organizes its work by the repository's legacy tables; the infrastructure it describes belongs to Layers I–VII and is assessed against them.

Stages whose outputs must replay, and stages that handle unmasked restricted material, run under the case's own control. A hosted service used for other stages operates within the case's authority and region, and its outputs are retained (§ 2.1.1, § 13.2).

---

# Appendix B ▩ Validation and Re-Audit Protocol

## B.1. Mathematical and implementation checks

The accompanying `ACHERON_08_Whitepaper___03_VERIFICATION.py` exercises small counterexamples and corrected finite-model identities. v. 16 keeps its v. 15 checks and adds the repeated-extraction checks of Appendix D.10; v. 17 adds checks for tolerance replay (§ 6.3.3), field mapping with and without other inputs (§ 13.1), date intervals (§ 9.3.1) and person-level agreement (§ 10.8). It is an executable supplement to the mathematical review, not an implementation test of the repository or an empirical forensic benchmark.

Required implementation checks include normalized likelihoods, zero-support handling, duplicate-observation idempotency, compatible BMA, exact-versus-approximate labeling, marginal/evidence computation on enumerably small cases, controller priorities, and preservation under synthetic runs.

A permutation test compares final exact posteriors for a fixed joint model and identical observation identities. It does not require identical adaptive query or controller trajectories.

## B.2. Empirical study design

Before claiming performance, preregister:

1. **Tasks:** entity resolution, assertion extraction, temporal inconsistency, calibrated proposition evaluation, and analyst decision support as separate endpoints.
2. **Reference standard:** documented source review, independent adjudication where practicable, disagreement handling, and an explicit distinction between known facts and disputed labels.
3. **Splits:** case-, source-, entity-, and time-aware separation that prevents shared documents or near-duplicates leaking between training and test sets.
4. **Baselines:** single-model analysis, calibrated classical factor models, rules-only checks, and simpler retrieval/analyst workflows under comparable information and budgets.
5. **Ablations:** dependency modeling, additional agent roles, entity overlays, adaptive querying, perturbation tests, and optional phase components.
6. **Metrics:** task-specific precision/recall and error rates, proper scoring rules, calibration curves, uncertainty intervals, abstention/coverage tradeoffs, resource use, and analyst error.
7. **Stress cases:** source copying, missing-not-at-random data, spoofed clocks, shared accounts, contradictory but authentic records, large alternative sets, and domain shift.
8. **Human study:** counterbalanced presentation, contrary-evidence visibility, automation bias, review burden, and reasoned overrides.
9. **Reporting:** all registered outcomes, failed runs, excluded cases with reasons, and limitations of generalization.

Competence and covariance are estimated from held-out, proposition-relevant labels. Use uncertainty methods appropriate to clustered cases; a per-record binomial interval can be misleading for dependent records.

A study for a model-based person-level estimate (§ 10.8) preregisters, for one construct and one protocol: the reference standard, normally independent qualified raters on the same material; a held-out cohort of persons; per-person agreement compared with the agreement between raters; whether the estimate adds to the human rating process alone, with an interval; calibration; errors, not only correlations, by group of persons; whether the cited passages support each rating; the rate at which evaluators depart from the estimate; and the withdrawal rule. The estimate is withdrawn for that construct if it adds nothing over the human rating process.

## B.3. Security and operational checks

Test backend authorization denial directly, including prompt-injected tool requests; inspect enforcement and audit events rather than judging a language model's answer. Verify isolation, duplicate sinks, late arrivals, restore/replay, and retention transitions against the selected runtime.

Measure latency and throughput under a stated workload envelope, including high-degree graph nodes and concurrent inference. Coverage percentages and successful demos do not substitute for these acceptance criteria.

No results from these prospective empirical or deployed-system tests are claimed in this paper.

---

# Appendix C ▩ Parameter Register

All operative parameters require value, units, scope, estimator or policy rationale, validation dataset/version, uncertainty, owner, and effective version. Missing mandatory values block the associated deployment claim.

| Parameter | Meaning / admissible form | Status in this revision |
|---|---|---|
| $D_{\mathrm{domains}}=28$ | Repository taxonomy count | Verified taxonomy; no independence or threshold implication |
| $C_d$, source-group models | Normalized calibrated outcome likelihoods, scoped to acquisition conditions, extraction process and validation population | Not supplied |
| $K_{\mathrm{ext}}$ | Extraction channels; joint where executions share an artifact or components | Not supplied |
| $K_{\mathrm{map}}$ | Mapping channels for inference steps; fixed-rule steps are point masses | Not supplied |
| $\varepsilon_{\mathrm{rep}}$, $d$ | Replay tolerance and output distance for third-class reproduction | Declared per execution; not supplied |
| $\mathcal Z_{\mathrm{tz}}$ | Admissible time-zone offsets for undated-zone statements | Declared per source; not supplied |
| $C(\hat s\mid s^\star,\xi)$ | Person-level estimate kernels | Not supplied; each requires its construct study (§ 10.8) |
| $\pi_k$ | Proper model prior probabilities | To be specified and sensitivity-tested |
| $\boldsymbol\pi_k$ | Modality configuration vectors, indexed by declared modality | Profiles describe emphasis; numerical vectors not supplied |
| $\lambda_{\max}$, $D(\eta,\eta_0)$ | Prior-family scale and discrepancy | Experimental manifest inputs |
| $\lambda_{\mathrm{surv}}\ge0$ | Display-ranking strength | Policy input; not evidential weight |
| $\sigma_t,\sigma_e>0$ | Similarity bandwidths | Require task-specific evaluation |
| $w_m$, $d_{\max}(m)$ | Pattern time window and query depth | Repository rule-specific; validate units and syntax |
| $\varepsilon_{\mathrm{clock}},\varepsilon_{\mathrm{pos}}$ | Clock and position error bounds/models | Domain/source-specific estimates required |
| $v_{\max}$, quantity residuals | Conditional physical/accounting assumptions | Applicable only with justified entity/system scope |
| $\tau_{\mathrm{est}},\tau_{\mathrm{ref}}$ | Model-relative support/refutation thresholds | Require $0\le\tau_{\mathrm{ref}}<\tau_{\mathrm{est}}\le1$ |
| $\theta$, $EII_{\mathrm{thresh}}$ | Gap and triage settings | Proposed, not empirically calibrated |
| $\beta_{\mathrm{budget}}$ | Synthetic attack capability/resource bound | Explicit scenario input |
| $B_U$, deadline, $c_{\max}$ | Total epoch work and no-progress limits | Required controller configuration |
| $\beta_{\mathrm{refine}}$ | Refinement benefit/cost threshold | Utility scale and budget must be specified |
| $L_{\mathrm{SLO}},\epsilon_{\mathrm{SLO}}$ | Latency and violation-rate target under load envelope | No measured value supplied |
| $b,\kappa,\alpha,\delta,R_{\max},K_{\mathrm{alt}}$ | Conditional concentration theorem inputs | No forensic estimates supplied |
| Embedding / ANN settings | Model space, distance, index recall, candidate cutoff | Versioned measurement required |
| Retention / anchor interval | Storage policy and maximum unanchored exposure | Authority- and platform-specific |

A reference to an appendix is not a substitute for actual calibration data. Numerical examples in the verification script are synthetic checks, never inferred operating defaults.

---

# Appendix D ▩ Conditional Propositions and Counterexamples

## D.1. Instrument normalization and order

For normalized $L_{d,o}$,
$$
\sum_oM_{d,o}^{\dagger}M_{d,o}
=\sum_\gamma\left[\sum_oL_{d,o}(\gamma)\right]
|\gamma\rangle\langle\gamma|=I.
$$
For a diagonal prior and conditionally independent observations, any sequence of positive-probability updates yields
$$
q_{\mathrm{final}}(\gamma)
=\frac{q_0(\gamma)\prod_jL_j(\gamma)}
{\sum_{\gamma'}q_0(\gamma')\prod_jL_j(\gamma')}.
$$
Multiplication is commutative, so the final distribution is order-independent. Neither marginal independence nor identical adaptive decisions follows.

## D.2. Free-energy identity and model comparison

Expanding the posterior inside KL gives
$$
D_{\mathrm{KL}}(q\Vert p_k(\gamma\mid o))
=\sum_\gamma q(\gamma)\ln\frac{q(\gamma)}{p_k(o,\gamma)}
+\ln p_k(o).
$$
This proves $F_k=-\ln p_k(o)+\epsilon_k$, $\epsilon_k\ge0$, under support and normalization conditions. Subtracting two identities gives the exact expression in § 6.2.3.

For example, with equal model evidences but gaps $\epsilon_a=0$, $\epsilon_b=2$, $F_b-F_a=2$ although the true log Bayes factor is zero. Exchanging the gaps reverses the error. A difference of upper bounds has no universal one-sided guarantee.

## D.3. Conditional evidence accumulation

Assume $b,\kappa,R_{\max}>0$, $\alpha,\delta\in(0,1)$, and $K_{\mathrm{alt}}\ge1$. Under § 6.2.2, let $\mu_r=\sum_j\mathbb E Z_j\ge r\kappa$. Hoeffding's inequality for independent $Z_j\in[-b,b]$ gives
$$
\Pr\{\textstyle\sum_jZ_j<r\kappa/2\}
\le\exp\!\left[-\frac{2(r\kappa/2)^2}{r(2b)^2}\right]
=\exp[-r\kappa^2/(8b^2)].
$$
Bayes' rule gives posterior odds $R_h\exp[-\sum_jZ_j]$. The first bound in § 6.2.2 makes these odds at most $\alpha$ on the good event. A union bound over the fixed $K_{\mathrm{alt}}$ alternatives gives the stated failure probability.

The assumptions exclude unrestricted adaptive fitting on the test blocks. An observationally equivalent alternative has $\kappa=0$ and is a direct counterexample to a universal finite domain threshold.

## D.4. Bernoulli dependence

For Bernoulli variables with fixed nondegenerate marginals $p_i,p_j$, their joint table is determined by covariance $c$:
$$
\begin{array}{c|cc}
&X_j=1&X_j=0\\ \hline
X_i=1&p_ip_j+c&p_i(1-p_j)-c\\
X_i=0&(1-p_i)p_j-c&(1-p_i)(1-p_j)+c
\end{array}.
$$
Thus $c=0$ if and only if the pair is independent. The total variation distance from the product table is $2|c|$, so Pinsker's inequality gives $I(X_i;X_j)\ge8c^2$ in nats. The local Taylor expansion is
$$
I(X_i;X_j)=
\frac{c^2}{2p_i(1-p_i)p_j(1-p_j)}+O(c^3).
$$
This does not identify joint independence of a family. If $X_1,X_2$ are independent fair bits and $X_3=X_1\oplus X_2$, every pair is independent while the triple is dependent.

## D.5. Conditional jury rule and limitations

Under binary hypotheses with prior odds $\Omega_0$ and independent symmetric-error voters of known competence $p_i$,
$$
\ln\frac{p(H_1\mid Y)}{p(H_0\mid Y)}
=\ln\Omega_0+\sum_i(2Y_i-1)\ln\frac{p_i}{1-p_i}.
$$
For independent correctness indicators, Hoeffding also gives $\Pr(S_N\le N/2)\le\exp[-2N(\bar p_N-1/2)^2]$ when $\bar p_N>1/2$, proving the strict-majority bound in § 3.1.

This is a conditional likelihood derivation, not a rule for arbitrary asymmetric classifiers or unknown competence. A below-chance voter has a negative weight only under the validated error model.

Adding two independent 0.51-competence voters to a single 0.99-competence voter reduces unweighted three-person majority accuracy to
$$
0.99[1-(0.49)^2]+0.01(0.51)^2=0.754902.
$$
Hence heterogeneous above-chance competence does not imply monotone improvement with every added voter. Pairwise covariance estimates alone do not establish the required likelihood model.

## D.6. Action, marginalization, and alternatives

For a normalized joint, summing $e^{-S}$ produces model evidence; maximizing it produces a MAP history. These are different algebraic operations. A terminal emission omitted from the action can change both the posterior and MAP result.

If one best history has weight 1 and 100 alternatives each have weight 0.1, the runner-up gap is $\ln10$, yet the best history's posterior probability is $1/11$. The gap does not certify concentration without accounting for alternative mass.

## D.7. Constraint semantics

The old temporal test permits all edges of a three-cycle with equal timestamps whenever its tolerance is positive. It is therefore not equivalent to acyclicity. Positive minimum-delay inequalities on that cycle instead sum to an impossibility.

For $\mathcal D_5$, replacing $|t_2-t_1|$ by its bound $\varepsilon_t$ yields $v_{\max}\varepsilon_t+\varepsilon_{\mathrm{pos}}$. Dropping the first term invalidates the claimed finite-tolerance corollary.

## D.8. Controller termination

Let $R_n=B_U-n$ be the remaining automatic-transition budget after $n$ charged steps. Each step decreases $R_n$ by at least one; $R_n$ is a nonnegative integer while work continues. Once exhausted, the budget guard escalates. Each step also has a finite timeout.

Therefore the epoch executes at most its allowed finite number of automatic steps, plus a bounded terminal transition. Human waiting and explicitly authorized child epochs are outside this single-epoch bound. Entropy descent and a finite graph are not needed for this argument.

## D.9. Arithmetization

For the encoding in § 4.3.3,
$$
G_{\mathrm{code}}(g,\nu)=2^\nu3^{|g|}
\prod_{j=1}^{|g|}p_{j+2}^{g_j+1},
$$
where $p_n$ is the $n$th prime, unique factorization recovers version, length, and every coordinate. The signed-time map $\operatorname{zz}(t)=2t$ for $t\ge0$ and $-2t-1$ otherwise is injective.

This is an encoding result. It does not prove that the encoded database is a sufficiently strong formal arithmetic theory, or that a forensic proposition is undecidable in it.

## D.10. Repeated extraction

Let $\gamma\to r\to o$ be a Markov chain with $o=(o_1,\ldots,o_n)$: each $o_j$ is drawn from $K_{\mathrm{ext}}(\cdot\mid r,\xi_j)$, and the executions' randomness does not depend on $\gamma$ given $r$. By the chain rule,
$$
I(\gamma;r)+I(\gamma;o\mid r)=I(\gamma;r,o)=I(\gamma;o)+I(\gamma;r\mid o).
$$
The Markov property gives $I(\gamma;o\mid r)=0$, and $I(\gamma;r\mid o)\ge0$, so
$$
I(\gamma;o_1,\ldots,o_n)\le I(\gamma;r)
$$
for every $n$. The same argument applies to any proposition $P=P(\gamma)$ and, conditional on earlier observations $o$, to a new execution $O'$ that reads only $r$: $I(P;O'\mid o)\le I(P;R\mid o)$. No number of executions on one artifact supplies more information about the history than the artifact carries. A further execution can still add information within that bound by reducing extraction error. Agreement between executions is therefore not an independent observation; its contribution enters only through the joint kernel.

For a deterministic statistic $s$ of an observation, $(o,s(o))$ is an invertible function of $o$, so
$$
I(\gamma;o,s(o))=I(\gamma;o).
$$
A statistic adds no information about $\gamma$ beyond its source observation. A statistic $s(r)$ of the raw artifact is instead an execution on $r$ and falls under the first part of this proposition. A statistic of an observation may parameterize the observation model, for instance as part of $\xi$, within one joint model; it is never a separate likelihood factor.

For a counterexample to the product rule, let $\gamma\in\{0,1\}$ with $p(\gamma=1)=1/2$ and $\Pr(r=\gamma)=0.8$, and let two identical deterministic extractors return $o_1=o_2=r$. After $o_1=o_2=1$ the exact posterior is $p(\gamma=1\mid r=1)=0.8$, while multiplying the two single-extraction likelihoods gives $0.8^2/(0.8^2+0.2^2)\approx0.941$. With independent extraction errors $\Pr(o_j\ne r)=0.1$, the exact posterior is $0.650/0.820\approx0.793$ and the product rule gives $0.74^2/(0.74^2+0.26^2)\approx0.890$. In both cases the product rule reports more support than the artifact itself provides.

---


# Appendix E ▩ Jurisdiction and Legal-Use Manifest

## E.1. Scope

This appendix defines documentation required for a proposed use. It is not a determination that a particular deployment is lawful, compliant, or admissible. Record the jurisdiction, proceeding, intended user, intended purpose, affected people, data categories, and applicable law version.

The original blanket statements about admissibility and exemption are withdrawn. The revised architecture supports review through provenance, uncertainty reporting, and controlled access.

## E.2. United States evidentiary use

FRE 702 addresses expert qualification, helpfulness, sufficient basis, reliable methods, and reliable application under the rule's standard. Rule 703 concerns the expert's basis; it does not automatically admit that basis. Rules 902(13)/(14) concern specified authentication routes, with required certification and notice procedures. Authentication does not decide all other evidentiary objections. Rule 502(d) concerns non-waiver; Rule 704(b) addresses a particular criminal-case expert-opinion issue. [Federal Rules of Evidence](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf)

For an analytical output, prepare a use-specific account of its purpose, source materials, method, error evidence, limitations, and responsible reviewer. Synthetic tests are labeled method-evaluation material. Their possible relevance does not transform them into observations of the investigated event.

FRCP 37(e) has prerequisites concerning preservation, loss, reasonable steps, and inability to restore or replace electronically stored information, with different consequences tied to prejudice or intent. A deletion-pattern match establishes none of these elements by itself. The preservation-trigger timestamp is supplied and justified independently of the pattern matcher. [Federal Rules of Civil Procedure, Rule 37(e)](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-civil-procedure.pdf)

## E.3. European Union intended-use assessment

Assess the actual system use rather than the names of its synthetic agents. The AI Act's prohibited-practice provisions include particular forms of criminal-risk assessment and emotion inference; naming internal hyperparameters is not a blanket exemption from the Act. [Commission AI Act Explorer, Article 5](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-5)

The published Annex III includes specified law-enforcement evidence-reliability and justice uses. Applicability depends on intended use and the relevant classification rules. It cannot be inferred merely from calling the system “forensic.” [Annex III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)

Article 26(10)'s published biometric provisions concern a specified post-remote identification context, with conditions and exceptions; they are not a universal rule for every similarity comparison. Record the applicable biometric purpose and authorization separately. [Article 26](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26)

**Version qualification ▩** Regulation (EU) 2026/1744 of 8 July 2026 (Digital Omnibus on AI) amended the Act, including its application dates; as amended, Article 113 applies the obligations for Annex III high-risk systems from 2 December 2027. The Commission's consolidated pages, consulted on 19 November 2026, mark the amended provisions. A deployment manifest obtains the operative legal text and dates before use; this paper supplies no unconditional compliance or effective-date claim. [Regulation (EU) 2026/1744](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601744); [Article 6](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6)

Person-level evaluation (§ 10.8) needs its own assessment. Under Article 6(3), an Annex III system that profiles natural persons is always high-risk; Annex III covers the evaluation of candidates and workers (point 4) and the assessment of personality traits in law enforcement (point 6(d)). Article 5 prohibits social scoring on inferred personality characteristics in the circumstances it defines, crime-risk assessment based solely on profiling or personality traits, and emotion recognition in workplaces and education outside medical or safety reasons; emotion recognition is defined by its use of biometric data (Article 3(39)). Under the GDPR, a score that plays a determining role in another party's decision about a person can itself be an automated decision ([CJEU C-634/21, paragraph 50](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62021CJ0634)). [Article 5](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-5); [Annex III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)

Assess the applicable personal-data regime, including whether law-enforcement processing falls under a distinct national implementation of EU requirements. Record legal basis, sensitive/criminal-data conditions, minimization, transfer controls, retention/erasure handling, impact assessment, and meaningful human review where required. These are assessment fields, not a certification that pseudonymization satisfies them.

## E.4. Decision record

| Field | Required recorded decision |
|---|---|
| Authorized activity | Acquisition, processing, linkage, disclosure, or deployment scope |
| Disclosure through processing | External services that receive case material or queries, network paths that permit outbound traffic, the authority for each, and any processor agreement and region |
| Data conditions | Privilege, health, biometrics, criminal data, protected-source restrictions |
| Person-level evaluation | Protocol, legal basis and subjects' status, tests and their licences, qualified evaluator, high-risk classification, and the validation study for any model-based estimate |
| Applicable regime | Jurisdiction, authoritative text/version, intended-use classification |
| Human responsibility | Qualified reviewer and release/stop authority |
| Evidence use | Authentication purpose, analytical purpose, limitations and disclosure |
| Review date | Recheck trigger for law, purpose, dataset, model, or deployment change |

---

# Appendix F ▩ Retention, Legal Hold, and Disposition

Separate immutable evidence retention, litigation or investigative holds, privacy-driven restrictions, analytical-cache expiry, and final disposition. They can have different authorities and durations.

1. **Classify before locking.** Assign artifact class, retention duration, hold conditions, access restrictions, and lawful disposition authority. Test the policy before an irreversible lock.
2. **Preserve versions.** Append corrections and supersession records. Preserve the original acquisition relationship and relevant provenance.
3. **Apply holds explicitly.** A hold can prevent deletion beyond an ordinary schedule. Hold release does not override an unexpired locked retention policy.
4. **Review disposition eligibility.** Check every active hold, retention minimum, applicable right or exception, and required approval.
5. **Execute scoped disposition.** Address raw objects, replicas, backups, indices, embeddings, caches, exports, and derived identifying links according to the authorized plan.
6. **Record the result.** A tombstone records a decision or deletion event; it is not proof that all recoverable copies were erased. Identify residual copies and their expiry or access conditions.

A locked Cloud Storage retention policy cannot be reduced or removed as if it were an ordinary editable setting. Select durations with this constraint in mind. Database permissions and application append-only conventions are different controls and require their own threat model. [Cloud Storage retention locking](https://cloud.google.com/storage/docs/bucket-lock)

---

# Appendix G ▩ GitHub Specification Alignment

## G.1. Reviewed baseline and limits

The reference repository is [pequdev/acheron-model](https://github.com/pequdev/acheron-model), with all file links below requested at commit [1d89275c141ba33e9a76904ce6e62fbf92ca9153](https://github.com/pequdev/acheron-model/commit/1d89275c141ba33e9a76904ce6e62fbf92ca9153), dated 5 September 2026. The returned tree contains 191 files: 190 TSV files and one Markdown white paper.

The review read the repository white paper, domain registry and legend, all six Formalism tables and its FILTER table, two roadmap tables, and selected topology, ontology, junction, and META tables: 16 files in total. This is a focused specification audit, not a row-by-row audit of all 190 tables. No executable implementation, tests, deployment artifacts, or separate Appendices A–F appeared in that tree.

The supplied attachment remains the revision source. Repository statements that repeat its claims are not independent supporting evidence. This document states the corrected specification; the table below identifies repository work needed to adopt it.

## G.2. Canonical domain taxonomy

The exact IDs and namespaces are retained from the [domain registry](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_00_Model___00_DOMAINS.tsv). Their number is organizational, not a statistical independence assumption.

| ID | Exact repository namespace |
|---|---|
| `DOM_1` | `Corporate_and_Governance_Records` |
| `DOM_2` | `Transactional_and_Legal_Contracts` |
| `DOM_3` | `Regulatory_and_Compliance_Intelligence` |
| `DOM_4` | `Unstructured_Communications` |
| `DOM_5` | `Financial_and_Operational_Records` |
| `DOM_6` | `Network_and_Technical_Telemetry` |
| `DOM_7` | `System_and_Endpoint_Data` |
| `DOM_8` | `Identity_and_Access_Management` |
| `DOM_9` | `Multimedia_and_Spatial_Evidence` |
| `DOM_10` | `Open_Source_Intelligence` |
| `DOM_11` | `Cryptographic_and_Blockchain_Records` |
| `DOM_12` | `Supply_Chain_and_Trade_Logistics` |
| `DOM_13` | `Mobile_and_Ephemeral_Messaging` |
| `DOM_14` | `Personnel_and_Human_Capital_Records` |
| `DOM_15` | `Cyber_Threat_Intelligence` |
| `DOM_16` | `Litigation_and_Court_Proceedings` |
| `DOM_17` | `Witness_Testimonies_and_Depositions` |
| `DOM_18` | `Internal_Legal_and_Strategy_Memos` |
| `DOM_19` | `Public_Commercial_Registers` |
| `DOM_20` | `Healthcare_and_Medical_Records` |
| `DOM_21` | `ERP_and_Accounting_Data` |
| `DOM_22` | `Sanctions_and_Watchlist_Reference` |
| `DOM_23` | `Insurance_and_Maritime_Underwriting` |
| `DOM_24` | `Physical_Security_and_IoT` |
| `DOM_25` | `PKI_and_Certificate_Logs` |
| `DOM_26` | `Infrastructure_as_Code_and_DevOps` |
| `DOM_27` | `Cross_Border_Tax_and_Regulatory` |
| `DOM_28` | `Whistleblower_and_Zero_Knowledge_Tips` |

## G.3. Formalism-table migration

| Repository specification | Finding | v. 15 replacement / required migration |
|---|---|---|
| [MODEL](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_06_Formalism___00_MODEL.tsv) | Node eigenstates, domain subtopoi, and event operators asserted without construction | Whole-history basis; typed graph/schema mapping; normalized observation model |
| [SCHEMA](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_06_Formalism___01_SCHEMA.tsv) | Nested fields equated with tensor structure; nullability with maximum entropy; DLP with blanket isolation | Provenance-preserving unrolling, explicit missingness, masking threat model |
| [TOPOLOGY](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_06_Formalism___02_TOPOLOGY.tsv) | Deterministic ingestion treated as certain fact; directionality as physical causality | Separate observation existence, assertion reliability, edge type and causal assumptions |
| [JUNCTION](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_06_Formalism___03_JUNCTION.tsv) | Unrolling, masking and mutation flags given unsupported probabilistic meanings | Explicit transformation semantics and dependency-preserving source IDs |
| [ONTOLOGY](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_06_Formalism___04_ONTOLOGY.tsv) | Hierarchy ranks used as BMA weights; similarity and windows treated as truth/decoherence | Separate type hierarchy, display policy, reliability model, identity hypothesis and validity |
| [META](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_06_Formalism___05_META.tsv) | Path bounds and violated constraints given unproved thermodynamic/information interpretations | Bounded computation and explicit logical/statistical diagnostics |
| [FILTER](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_06_Formalism____FILTER.tsv) | Storage types, versions, retention, keys and legal requirements broadly labeled non-relevant | Distinguish mathematical, operational, security and legal relevance; retain all needed manifest fields |

## G.4. Concrete row-level findings

| Repository location | Observed issue | Required adjustment |
|---|---|---|
| [TOP_24_1–TOP_24_9](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_02_Topology___24_TOPOLOGY.tsv) | `Immutable_Fact_1.0` conflates protected record with factual certainty | Separate immutability flag from calibrated observation model |
| TOP_24_4, same table | `PHYSICAL_DIGITAL_CONTRADICTION` classified as deterministic ingestion | Type as derived assertion; identify comparison rule and uncertainty |
| TOP_24 rows, same table | `CASCADE` deletion alongside protection/retention settings | Validate per-table deletion semantics against custody and retention policy |
| [ONT_19_1_1 and related rows](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_04_Ontology___19_ONTOLOGY.tsv) | Similarity greater than 0.95 used for identity resolution | Candidate generation plus validated false-match operating point and alternatives |
| ONT_19 rows, same table | `PERMANENT_IMMUTABLE` conflates retention and attribute validity | Separate artifact retention from valid-time assertions |
| ONT_19_1_5, same table | Registry value described as collapsing unverified alternatives into facts | Preserve competing assertions and proposition-specific reliability |
| ONT_19_2_1 / ONT_19_2_2, same table | Personnel source described as mathematically overriding public filings | Attribute- and time-specific conflict handling; no universal dominance |
| [MET_26_1](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_05_Meta___26_META.tsv) | `AUTOMATED_SPOLIATION_VERIFIED`; 4-hour predicate versus the paper's 48-hour example | `SPOLIATION_PATTERN_MATCHED`; explicit configurable window and `legal_finding=false` |
| MET_26_4 / 5 / 7 / 8, same table | Labels ending `_PROVEN` imply established attribution or wrongdoing | Neutral pattern-specific labels, supporting observations and alternative explanations |
| MET_26 rows, same table | `-[*1..3]->` path expressions and execution fields not executable validation | Compile and test against the chosen graph/query runtime |
| [JUNC_28 table](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_03_Junction___28_JUNCTION.tsv) | Protected-source routing includes missing-field handling such as `ROUTE_TO_DLQ` | Preserve declared missingness semantics and quarantine provenance; avoid universal uniform-void rule |
| [Roadmap milestone 01](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_07_Roadmap___01_MILESTONE.tsv) | Planned infrastructure tasks are not deployment results | Provide executable configuration, runtime manifest and verification evidence. Configuration for part of the foundation now exists (Appendix A.3); the manifest and verification evidence remain outstanding |
| [Roadmap milestone 07, ACH-33 / ACH-35.2 / ACH-36.3](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_07_Roadmap___07_MILESTONE.tsv) | Cloud Run/LangGraph architecture, proposed confidential-compute flag, and prompt-level access test need reconciliation | Select runtime profile; verify supported attestation configuration; test backend denials directly |
| [Repository v. 14 white paper](https://github.com/pequdev/acheron-model/blob/1d89275c141ba33e9a76904ce6e62fbf92ca9153/ACHERON_08_Whitepaper___01_THEOREM.md) | Repeats foundational claims and references absent appendices | Adopt this revision with the accompanying issue report after repository review |
| Roadmap ACH-33.2 / ACH-34.1, same table | OIDC identity token treated as a generic database API credential; prompt schema described as a proof against invalid queries | Separate identity verification from scoped access-token/delegation flow; enforce schema validation before execution |


ID tokens identify a principal to an intended audience; access tokens authorize calls to Google APIs. The deployment must specify a supported, scoped delegation flow and validate the relevant token type rather than pass an arbitrary OIDC token to database clients. [Google Cloud token types](https://cloud.google.com/docs/authentication/token-types)

Existing identifiers should be migrated through versioned aliases where downstream consumers depend on them. A neutral label changes presentation; validation of the underlying rule remains necessary.

## G.5. Forensic toolkit layer

At [commit 54120b7](https://github.com/pequdev/acheron-model/tree/54120b780d81f09a5c82d1943ec85b4646725b3c), the repository adds a forensic toolkit layer: registries of methods and implementations, per-domain processing plans, declared output fields, and versioned contracts for missingness, lineage and record semantics that coexist with their predecessors. The model declares their vocabularies and identifiers; this paper states the principles they implement (§ 2.0, § 2.1.1, § 2.4.3, § 2.5, § 6.1.2, § 9.7, § 13.1, § 13.2, Appendix D.10).

The layer is a specification and a processing plan. A listed implementation is not thereby selected, verified or cleared for use; a plan is not an execution; and the tables establish no method validity or task calibration. Plans selected for a pilot use synthetic inputs only. Coverage and vocabularies are documented in the repository's [toolkit documentation](https://github.com/pequdev/acheron-model/blob/54120b780d81f09a5c82d1943ec85b4646725b3c/docs/toolkit/README.md), not restated here.

| Repository location | Observed issue | Required adjustment |
|---|---|---|
| [`ART_13_*` artifact rows](https://github.com/pequdev/acheron-model/blob/54120b780d81f09a5c82d1943ec85b4646725b3c/ACHERON_00_Model___00_ARTIFACTS.tsv) | Namespace `Mobile_Forensics_and_Ephemeral_Messaging` differs from the canonical `Mobile_and_Ephemeral_Messaging` of G.2 | Use the canonical namespace or a versioned alias |

---

# Appendix H ▩ Scientific and Technical Source Register

Sources were checked on 10 September 2026. Historical inspirations remain separately identified at the front of the paper. Primary sources support only the claims within their scope. v. 16 adds no external source: its additions rest on the definitions and proofs in this paper and on the repository specification cited in G.5. v. 17 adds the four sources marked below, checked on 19 November 2026 for § 10.8 and Appendix E.

| Source | Role in this revision |
|---|---|
| [Blei, Kucukelbir & McAuliffe, Variational Inference: A Review for Statisticians](https://arxiv.org/html/1601.00670v9) | Variational objective, ELBO/evidence relation, approximation limitations |
| [Watrous, The Theory of Quantum Information](https://cs.uwaterloo.ca/~watrous/TQI/TQI.pdf) | Density operators, instruments, entropy and quantum/classical distinction |
| [Friston et al., Active inference and learning](https://www.fil.ion.ucl.ac.uk/~karl/Active%20inference%20and%20learning.pdf) | Background for information-directed action; the paper defines its own explicit objective |
| [Nitzan & Paroush, Optimal Decision Rules in Uncertain Dichotomous Choice Situations](https://www.jstor.org/stable/2526438) | Historical binary-decision aggregation; operational assumptions and derivation are stated here |
| [ENFSI evaluative-reporting guideline](https://enfsi.eu/wp-content/uploads/2016/09/m1_guideline.pdf) | Competing propositions and evaluative likelihood-ratio interpretation |
| [Spanner schema and data model](https://cloud.google.com/spanner/docs/schema-and-data-model) | Parent/child key requirements and physical-layout qualifications |
| [Spanner data types](https://cloud.google.com/spanner/docs/reference/standard-sql/data-types) | Platform-specific numerical representations |
| [Dataflow exactly-once processing](https://cloud.google.com/dataflow/docs/concepts/exactly-once) | Processing semantics and external-effect qualifications |
| [Cloud Storage Bucket Lock](https://cloud.google.com/storage/docs/bucket-lock) | Locked-retention behavior |
| [Federal Rules of Evidence](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf) | Evidentiary-rule distinctions; no blanket admissibility conclusion |
| [Federal Rules of Civil Procedure](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-civil-procedure.pdf) | Preservation-related Rule 37(e) scope |
| [Commission AI Act Explorer](https://ai-act-service-desk.ec.europa.eu/en/ai-act-explorer) | Intended-use provisions and explicit amendment-status qualification in Appendix E |
| [Regulation (EU) 2026/1744](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601744) (v. 17) | Amended AI Act application dates in Appendix E.3 |
| [CJEU C-634/21, OQ v Land Hessen](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62021CJ0634) (v. 17) | A determining score as an automated decision; § 10.8 and Appendix E.3 |
| [Peters & Matz, Large language models can infer psychological dispositions of social media users](https://doi.org/10.1093/pnasnexus/pgae231) (v. 17) | Modest validity of model-inferred traits, error differences between groups, and run-to-run consistency without validity; § 10.8 |
| [AERA, APA & NCME, Standards for Educational and Psychological Testing](https://www.testingstandards.net/open-access-files.html) (v. 17) | Validity of an interpretation for a stated use and population; § 10.8 |
| [GitHub specification snapshot](https://github.com/pequdev/acheron-model/tree/1d89275c141ba33e9a76904ce6e62fbf92ca9153) | ACHERON-specific terminology, domain taxonomy and proposed mappings |

The proofs in Appendix D and the accompanying finite counterexamples establish the narrow mathematical statements given there. They do not establish empirical performance, security certification, legal conformity, or scientific priority.

---

