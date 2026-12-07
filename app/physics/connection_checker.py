"""Intelligent Connection Checker for GSEB Class 12 Physics Practicals.

Diagnoses wiring mistakes (Ammeter in parallel, Voltmeter in series, short circuits,
open circuits, reversed polarity, missing components) and provides educational
explanations without auto-fixing the student's circuit.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional, Set

from .circuit_solver import CircuitComponent, CircuitWire, solve_circuit

Severity = Literal["error", "warning", "info"]


@dataclass
class ConnectionIssue:
    code: str
    severity: Severity
    title: str
    explanation: str
    how_to_fix: str
    affected_components: List[str] = field(default_factory=list)


@dataclass
class ConnectionCheckResult:
    is_valid: bool
    can_measure: bool
    status_label: str
    issues: List[ConnectionIssue] = field(default_factory=list)


def _connected_terminals(wires: List[CircuitWire]) -> Set[str]:
    s: Set[str] = set()
    for w in wires:
        s.add(f"{w.from_comp}:{w.from_term}")
        s.add(f"{w.to_comp}:{w.to_term}")
    return s


def check_ohms_law_connections(
    components: List[CircuitComponent],
    wires: List[CircuitWire],
) -> ConnectionCheckResult:
    """Validate an Ohm's Law circuit using topological + MNA electrical analysis."""
    issues: List[ConnectionIssue] = []
    by_type: Dict[str, List[CircuitComponent]] = {}
    for c in components:
        by_type.setdefault(c.type, []).append(c)

    required = ["battery", "resistor", "ammeter", "voltmeter", "rheostat", "key"]
    missing = [r for r in required if r not in by_type]
    if missing:
        names = ", ".join(m.capitalize() for m in missing)
        issues.append(
            ConnectionIssue(
                code="MISSING_COMPONENTS",
                severity="error",
                title=f"Missing Apparatus: {names}",
                explanation=(
                    "A complete Ohm's Law setup requires a DC Power Supply (Battery), "
                    "Unknown Resistance Wire, Rheostat, Ammeter, Voltmeter, and Plug Key."
                ),
                how_to_fix=f"Drag {names} from the Equipment Library onto the Workbench.",
                affected_components=[],
            )
        )
        return ConnectionCheckResult(
            is_valid=False,
            can_measure=False,
            status_label="Incomplete Setup",
            issues=issues,
        )

    bat = by_type["battery"][0]
    res = by_type["resistor"][0]
    amm = by_type["ammeter"][0]
    volt = by_type["voltmeter"][0]
    rheo = by_type["rheostat"][0]
    key = by_type["key"][0]

    # Solve with key temporarily closed to test topology even if student hasn't closed key yet
    closed_components = [
        CircuitComponent(
            **{**c.__dict__, "is_closed": True} if c.id == key.id else c.__dict__
        )
        for c in components
    ]
    sim_closed = solve_circuit(closed_components, wires, enable_noise=False)
    sim_actual = solve_circuit(components, wires, enable_noise=False)

    t2n = sim_closed.terminal_to_node
    wired = _connected_terminals(wires)

    # 1. Check short circuit first
    if sim_closed.short_circuit:
        # Check if ammeter is across battery or resistor
        amm_p, amm_n = t2n[f"{amm.id}:pos"], t2n[f"{amm.id}:neg"]
        bat_p, bat_n = t2n[f"{bat.id}:pos"], t2n[f"{bat.id}:neg"]
        if {amm_p, amm_n} == {bat_p, bat_n}:
            issues.append(
                ConnectionIssue(
                    code="AMMETER_IN_PARALLEL_BATTERY",
                    severity="error",
                    title="Short Circuit: Ammeter Connected Directly Across Battery",
                    explanation=(
                        "An Ammeter has a very low internal resistance (~0.05 Ω). "
                        "Connecting it in parallel across the battery creates a near-zero resistance path, "
                        "causing a dangerous current surge that can burn the meter."
                    ),
                    how_to_fix="Remove the parallel wire and connect the Ammeter in SERIES with the unknown resistor.",
                    affected_components=[amm.id, bat.id],
                )
            )
        else:
            issues.append(
                ConnectionIssue(
                    code="SHORT_CIRCUIT",
                    severity="error",
                    title="Short Circuit Detected",
                    explanation=(
                        f"Total current surged to {sim_closed.short_circuit_current:.2f} A because the battery "
                        "positive and negative terminals are connected through a very low-resistance path."
                    ),
                    how_to_fix="Ensure the Unknown Resistor and Rheostat are in the main loop and the Ammeter is not bypassing them.",
                    affected_components=[bat.id],
                )
            )

    # 2. Check Voltmeter is in parallel with Unknown Resistor
    v_nodes = {t2n[f"{volt.id}:pos"], t2n[f"{volt.id}:neg"]}
    r_nodes = {t2n[f"{res.id}:a"], t2n[f"{res.id}:b"]}

    if f"{volt.id}:pos" not in wired or f"{volt.id}:neg" not in wired:
        issues.append(
            ConnectionIssue(
                code="VOLTMETER_UNCONNECTED",
                severity="error",
                title="Voltmeter Not Connected",
                explanation="Both (+) and (-) terminals of the Voltmeter must be connected to measure potential difference.",
                how_to_fix="Connect Voltmeter (+) and (-) across the two ends of the Unknown Resistor.",
                affected_components=[volt.id, res.id],
            )
        )
    elif len(v_nodes) == 1:
        issues.append(
            ConnectionIssue(
                code="VOLTMETER_SHORTED",
                severity="error",
                title="Voltmeter Terminals Shorted",
                explanation="Both terminals of the Voltmeter are on the same electrical node, so it will always read 0 V.",
                how_to_fix="Connect Voltmeter (+) to one end of the Unknown Resistor and (-) to the other end.",
                affected_components=[volt.id],
            )
        )
    elif v_nodes != r_nodes:
        issues.append(
            ConnectionIssue(
                code="VOLTMETER_NOT_PARALLEL_TO_RESISTOR",
                severity="error",
                title="Voltmeter Must Be in Parallel with Unknown Resistor",
                explanation=(
                    "A Voltmeter has very high resistance (~10 kΩ) to measure potential difference (V) "
                    "across a component without drawing current. Right now it is not connected across the Unknown Resistor."
                ),
                how_to_fix="Connect Voltmeter (+) to the higher-potential end of the Unknown Resistor and (-) to the other end.",
                affected_components=[volt.id, res.id],
            )
        )

    # 3. Check Ammeter is in series and not in parallel with resistor
    amm_nodes = {t2n[f"{amm.id}:pos"], t2n[f"{amm.id}:neg"]}
    if f"{amm.id}:pos" not in wired or f"{amm.id}:neg" not in wired:
        issues.append(
            ConnectionIssue(
                code="AMMETER_UNCONNECTED",
                severity="error",
                title="Ammeter Not Connected",
                explanation="The Ammeter must be connected in series in the main loop to measure circuit current (I).",
                how_to_fix="Connect Ammeter (+) toward Battery (+) and Ammeter (-) toward the Unknown Resistor / Rheostat.",
                affected_components=[amm.id],
            )
        )
    elif amm_nodes == r_nodes and len(r_nodes) == 2:
        issues.append(
            ConnectionIssue(
                code="AMMETER_IN_PARALLEL_RESISTOR",
                severity="error",
                title="Ammeter Connected in Parallel Across Resistor",
                explanation=(
                    "Because an Ammeter has very low resistance (~0.05 Ω), connecting it in parallel "
                    "bypasses (shorts) the Unknown Resistor! Almost all current flows through the Ammeter instead of Rx."
                ),
                how_to_fix="Disconnect the Ammeter from across Rx and place it in SERIES in the main circuit loop.",
                affected_components=[amm.id, res.id],
            )
        )

    # 4. Check open circuit (when key is closed)
    if sim_closed.is_open_circuit and not any(i.code.endswith("UNCONNECTED") for i in issues):
        issues.append(
            ConnectionIssue(
                code="OPEN_CIRCUIT",
                severity="error",
                title="Open Circuit — No Closed Loop",
                explanation=(
                    "Even with the Plug Key closed, current cannot flow from Battery (+) back to Battery (-). "
                    "One or more wires are missing in the main series loop."
                ),
                how_to_fix="Trace the loop: Battery (+) -> Key -> Rheostat -> Ammeter -> Unknown Resistor -> Battery (-).",
                affected_components=[bat.id, key.id, rheo.id, res.id],
            )
        )

    # 5. Check Rheostat participation
    rheo_terms_wired = [
        t for t in ("fixed_a", "wiper", "fixed_b") if f"{rheo.id}:{t}" in wired
    ]
    if len(rheo_terms_wired) < 2:
        issues.append(
            ConnectionIssue(
                code="RHEOSTAT_BYPASSED",
                severity="warning",
                title="Rheostat Not Controlling Current",
                explanation=(
                    "A Rheostat needs at least two terminals connected (one lower Fixed terminal and the upper Wiper terminal) "
                    "to vary resistance and obtain multiple (V, I) readings."
                ),
                how_to_fix="Connect one lower Fixed terminal (A) and the upper Wiper terminal (C) of the Rheostat in series.",
                affected_components=[rheo.id],
            )
        )

    # 6. Check Polarity on Ammeter & Voltmeter (using closed-key simulation)
    if not sim_closed.is_open_circuit and not sim_closed.short_circuit:
        amm_reading = sim_closed.instruments.get(amm.id)
        if amm_reading and amm_reading.reversed_polarity:
            issues.append(
                ConnectionIssue(
                    code="AMMETER_REVERSED_POLARITY",
                    severity="warning",
                    title="Ammeter Polarity Reversed",
                    explanation=(
                        "Current is entering the (-) terminal of the Ammeter instead of (+). "
                        "In a real DC moving-coil ammeter, this deflects the needle backward and can damage it."
                    ),
                    how_to_fix="Swap the wires on Ammeter (+) and (-) so (+) faces Battery (+).",
                    affected_components=[amm.id],
                )
            )
        volt_reading = sim_closed.instruments.get(volt.id)
        if volt_reading and volt_reading.reversed_polarity:
            issues.append(
                ConnectionIssue(
                    code="VOLTMETER_REVERSED_POLARITY",
                    severity="warning",
                    title="Voltmeter Polarity Reversed",
                    explanation=(
                        "The Voltmeter (+) terminal is at a lower potential than (-). "
                        "In a real lab voltmeter, the pointer will deflect to the left of zero."
                    ),
                    how_to_fix="Swap the Voltmeter (+) and (-) leads so (+) connects to the Battery (+) side of Rx.",
                    affected_components=[volt.id],
                )
            )

    # 7. Check Key status (info only if circuit is otherwise valid)
    has_errors = any(i.severity == "error" for i in issues)
    if not has_errors and not key.is_closed:
        issues.append(
            ConnectionIssue(
                code="KEY_OPEN",
                severity="info",
                title="Plug Key is Open",
                explanation="Your circuit connections are valid! The Plug Key is currently open, so current is 0.00 A.",
                how_to_fix="Click the Plug Key (or toggle 'Key Closed' in Instrument Controls) to close the circuit and take readings.",
                affected_components=[key.id],
            )
        )

    can_measure = (not has_errors) and key.is_closed and (not sim_actual.short_circuit)
    if has_errors:
        status_label = "Connection Error"
    elif not key.is_closed:
        status_label = "Ready (Key Open)"
    elif any(i.severity == "warning" for i in issues):
        status_label = "Warning (Check Polarity/Rheostat)"
    else:
        status_label = "Circuit Valid & Live"

    return ConnectionCheckResult(
        is_valid=not has_errors,
        can_measure=can_measure,
        status_label=status_label,
        issues=issues,
    )
