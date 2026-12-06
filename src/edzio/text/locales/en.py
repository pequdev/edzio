# src/edzio/text/locales/en.py: English pack for B2B digital-health copy (BRO-207, S3 study). Rates per
# 1,000 words. "outcome_num" counts outcome claims carrying a number, "outcome_vague" those without; their ratio is
# the evidence density of a vendor's copy. Features describe copy, never authors (whitepaper § 10.8).
import re

FEATURES = {
    "we":            r"\b(we|our|ours|us)\b",
    "you":           r"\b(you|your|yours)\b",
    "imperative":    r"^(discover|learn|find|get|book|request|contact|download|explore|join|see|read|talk|start|watch)\b|\b(find out|get in touch|learn more|read more|book a demo|request a demo)\b",
    "regulatory":    r"\b(iso ?\d{4,5}|iec ?\d{4,5}(-\d)?|mdr|ivdr|fda|510\(k\)|de novo|ce[- ]mark\w*|hipaa|gdpr|cpra|samd|class (i{1,3}|iia|iib)|notified body|regulated|compliance|compliant|qms|dhf|technical file)\b",
    "outcome_num":   r"\b\d+([.,]\d+)?\s?(%|percent|x|fold)\s+(\w+\s){0,3}(improv\w*|reduc\w*|increas\w*|higher|lower|better|fewer|adherence|engagement|retention|outcomes?)\b",
    "outcome_vague": r"\b(improv\w*|better|enhanc\w*|optimi[sz]\w*|transform\w*|empower\w*)\s+(\w+\s){0,2}(outcomes?|adherence|engagement|experience|lives|care|health)\b",
    "patient":       r"\b(patient[- ]cent(red|ered)|patients?|caregivers?|people living with|quality of life|human[- ]cent(red|ered))\b",
    "clinical":      r"\b(clinic\w*|therap\w*|disease|chronic|diagnos\w*|treatment|medication|adherence|rpm|remote patient monitoring|epro|ecoa|dtx|digital therapeutic\w*)\b",
    "hedge":         r"\b(may|might|can help|could|potentially|aims? to|designed to|helps?)\b",
    "superlative":   r"\b(leading|best|unique|unrivall?ed|world[- ]class|state[- ]of[- ]the[- ]art|cutting[- ]edge|innovative|seamless\w*|end[- ]to[- ]end|trusted)\b",
    "scale":         r"\b\d[\d,.]*\+?\s?(million|thousand|countries|programs?|programmes?|projects?|professionals|employees|people|years|clients|partners|therapy areas|patients)\b",
    "tech":          r"\b(platform|cloud|sdk|api|integration\w*|interoperab\w*|fhir|hl7|ehr|emr|ble|bluetooth|connected|iot|ai|machine learning|data)\b",
}
FUNCTION_WORDS = ("the of and to a in for is on that with as by at from it this be are or an we our you your "
                  "which can will has have not but all their its more into also through how what so than these "
                  "they who been was were each other most such any both while about".split())
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
SENT = re.compile(r"[.!?…]+\s+|\n+")
JARGON = ("samd dtx rpm epro ecoa ehr emr fhir hl7 dhf qms capa ifu udi ble sdk api kpi roi mdr ivdr hipaa gdpr "
          "cpra eudamed pmcf pms hcp hcps kol mlr omnichannel interoperability pharmacovigilance").split()
