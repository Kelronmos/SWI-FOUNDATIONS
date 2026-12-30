"""S01-S27 suite registry and status model."""

SUITES = {
    "S01": ("Trust boundaries", "P01"),
    "S02": ("Governance invariants", "P01"),
    "S03": ("Authority separation", "P01"),
    "S04": ("Evidence collection", "P02"),
    "S05": ("Identity binding", "P02"),
    "S06": ("Device binding", "P02"),
    "S07": ("Policy binding", "P02"),
    "S08": ("Scope and time", "P02"),
    "S09": ("Human approval", "P02"),
    "S10": ("Admission", "P03"),
    "S11": ("Authorization", "P03"),
    "S12": ("Nonce replay protection", "P03"),
    "S13": ("Execution preconditions", "P03"),
    "S14": ("Execution isolation", "P03"),
    "S15": ("Consequence control", "P03"),
    "S16": ("Integrity", "P04"),
    "S17": ("Audit ledger", "P04"),
    "S18": ("Failure isolation", "P04"),
    "S19": ("Recovery", "P04"),
    "S20": ("Continuity", "P05"),
    "S21": ("S9 Ledger", "P05"),
    "S22": ("Privacy", "P05"),
    "S23": ("Child protection", "P05"),
    "S24": ("Commonsense", "P05"),
    "S25": ("Adversarial testing", "P05"),
    "S26": ("Independent verification", "P06"),
    "S27": ("Sealing", "P06"),
}


def suite_registry() -> dict[str, dict[str, str]]:
    return {
        suite_id: {"name": name, "phase": phase, "status": "NOT_RUN"}
        for suite_id, (name, phase) in SUITES.items()
    }
