"""Modified Nodal Analysis (MNA) DC Circuit Solver for GSEB Virtual Physics Lab.

Models real electrical components with internal resistances, plug keys,
rheostat wiper division, ammeter/voltmeter loading, least count quantization,
zero error, and controlled scientific measurement uncertainty.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional, Tuple

ComponentType = Literal[
    "battery",
    "resistor",
    "rheostat",
    "ammeter",
    "voltmeter",
    "key",
]


@dataclass
class CircuitComponent:
    id: str
    type: ComponentType
    # Configurable parameters depending on type
    emf: float = 6.0                  # battery (V)
    internal_resistance: float = 0.5  # battery / ammeter / voltmeter (Ohm)
    resistance: float = 5.0           # resistor (Ohm)
    max_resistance: float = 20.0      # rheostat max (Ohm)
    wiper_position: float = 0.5       # rheostat 0.0 .. 1.0
    is_closed: bool = False           # key state
    least_count: float = 0.05         # ammeter (A) or voltmeter (V)
    zero_error: float = 0.0           # instrument zero error
    range_max: float = 5.0            # instrument max scale


@dataclass
class CircuitWire:
    id: str
    from_comp: str
    from_term: str
    to_comp: str
    to_term: str


@dataclass
class InstrumentReading:
    component_id: str
    type: str
    true_value: float
    observed_value: float
    corrected_value: float
    unit: str
    least_count: float
    zero_error: float
    reversed_polarity: bool = False
    out_of_range: bool = False


@dataclass
class CircuitSolveResult:
    node_voltages: Dict[str, float]
    terminal_to_node: Dict[str, int]
    branch_currents: Dict[str, float]
    instruments: Dict[str, InstrumentReading]
    short_circuit: bool = False
    short_circuit_current: float = 0.0
    total_circuit_current: float = 0.0
    is_open_circuit: bool = True
    warnings: List[str] = field(default_factory=list)


class _UnionFind:
    def __init__(self) -> None:
        self.parent: Dict[str, str] = {}

    def find(self, x: str) -> str:
        if x not in self.parent:
            self.parent[x] = x
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def _component_terminals(comp: CircuitComponent) -> List[str]:
    if comp.type in ("battery", "ammeter", "voltmeter"):
        return ["pos", "neg"]
    if comp.type in ("resistor", "key"):
        return ["a", "b"]
    if comp.type == "rheostat":
        return ["fixed_a", "fixed_b", "wiper"]
    return []


def _deterministic_jitter(seed_str: str, magnitude: float) -> float:
    """Controlled, repeatable micro-variation (<= 0.3% thermal/contact jitter)."""
    digest = hashlib.sha256(seed_str.encode("utf-8")).digest()
    # Map first 4 bytes to [-1.0, 1.0]
    val = int.from_bytes(digest[:4], "big") / 0xFFFFFFFF
    return (val * 2.0 - 1.0) * magnitude


def _quantize_to_least_count(value: float, least_count: float) -> float:
    if least_count <= 0:
        return value
    steps = round(value / least_count)
    # Avoid floating point artifacts like 0.30000000000000004
    decimals = max(0, -int(math.floor(math.log10(least_count))) + 1) if least_count < 1 else 2
    return round(steps * least_count, decimals)


def _solve_linear_system(A: List[List[float]], b: List[float]) -> Optional[List[float]]:
    """Gaussian elimination with partial pivoting for dense MNA matrix."""
    n = len(b)
    if n == 0:
        return []
    M = [row[:] + [b[i]] for i, row in enumerate(A)]

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[pivot_row][col]) < 1e-14:
            return None
        M[col], M[pivot_row] = M[pivot_row], M[col]

        pivot = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= pivot

        for r in range(n):
            if r != col and abs(M[r][col]) > 1e-16:
                factor = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= factor * M[col][j]

    return [M[i][n] for i in range(n)]


def solve_circuit(
    components: List[CircuitComponent],
    wires: List[CircuitWire],
    enable_noise: bool = True,
) -> CircuitSolveResult:
    """Solve DC circuit using Modified Nodal Analysis (MNA)."""
    uf = _UnionFind()
    comp_map: Dict[str, CircuitComponent] = {c.id: c for c in components}

    for comp in components:
        for t in _component_terminals(comp):
            uf.find(f"{comp.id}:{t}")

    for w in wires:
        k1 = f"{w.from_comp}:{w.from_term}"
        k2 = f"{w.to_comp}:{w.to_term}"
        if w.from_comp in comp_map and w.to_comp in comp_map:
            uf.union(k1, k2)

    # Map each union-find root to an integer node ID
    roots = sorted({uf.find(k) for k in uf.parent})
    # Pick ground node: prefer battery negative terminal if present
    ground_root: Optional[str] = None
    for comp in components:
        if comp.type == "battery":
            ground_root = uf.find(f"{comp.id}:neg")
            break
    if ground_root is None and roots:
        ground_root = roots[0]

    node_id_map: Dict[str, int] = {}
    non_ground_roots: List[str] = []
    for r in roots:
        if r == ground_root:
            node_id_map[r] = 0
        else:
            non_ground_roots.append(r)
            node_id_map[r] = len(non_ground_roots)

    terminal_to_node: Dict[str, int] = {
        k: node_id_map[uf.find(k)] for k in uf.parent
    }

    num_nodes = len(non_ground_roots)
    batteries = [c for c in components if c.type == "battery"]
    # Each battery introduces an internal node for its EMF source + internal resistance
    # Battery: neg --(EMF)--> internal_node --(r_int)--> pos
    num_v_sources = len(batteries)
    total_vars = num_nodes + num_v_sources + len(batteries)

    # Actually simpler: stamp battery with internal node!
    # Variable layout:
    # 0 .. num_nodes-1: circuit nodes 1..num_nodes (node 0 is ground)
    # num_nodes .. num_nodes + len(batteries) - 1: internal nodes of batteries
    # num_nodes + len(batteries) .. total_vars - 1: current through each ideal EMF source
    A = [[0.0] * total_vars for _ in range(total_vars)]
    b = [0.0] * total_vars

    def stamp_conductance(n1: int, n2: int, g: float) -> None:
        if n1 > 0:
            A[n1 - 1][n1 - 1] += g
            if n2 > 0:
                A[n1 - 1][n2 - 1] -= g
        if n2 > 0:
            A[n2 - 1][n2 - 1] += g
            if n1 > 0:
                A[n2 - 1][n1 - 1] -= g

    # Add tiny leakage conductance (1e-12 S) from every node to ground to guarantee
    # solvability even when components are floating/disconnected.
    for idx in range(num_nodes + len(batteries)):
        A[idx][idx] += 1e-12

    resistor_branches: List[Tuple[str, int, int, float]] = []

    for comp in components:
        if comp.type == "resistor":
            n1 = terminal_to_node[f"{comp.id}:a"]
            n2 = terminal_to_node[f"{comp.id}:b"]
            r = max(1e-4, comp.resistance)
            stamp_conductance(n1, n2, 1.0 / r)
            resistor_branches.append((comp.id, n1, n2, r))

        elif comp.type == "key":
            n1 = terminal_to_node[f"{comp.id}:a"]
            n2 = terminal_to_node[f"{comp.id}:b"]
            r = 0.01 if comp.is_closed else 1e9
            stamp_conductance(n1, n2, 1.0 / r)
            resistor_branches.append((comp.id, n1, n2, r))

        elif comp.type == "ammeter":
            n1 = terminal_to_node[f"{comp.id}:pos"]
            n2 = terminal_to_node[f"{comp.id}:neg"]
            r = max(1e-3, comp.internal_resistance if comp.internal_resistance > 0 else 0.05)
            stamp_conductance(n1, n2, 1.0 / r)
            resistor_branches.append((comp.id, n1, n2, r))

        elif comp.type == "voltmeter":
            n1 = terminal_to_node[f"{comp.id}:pos"]
            n2 = terminal_to_node[f"{comp.id}:neg"]
            r = max(1.0, comp.internal_resistance if comp.internal_resistance > 0 else 10000.0)
            stamp_conductance(n1, n2, 1.0 / r)
            resistor_branches.append((comp.id, n1, n2, r))

        elif comp.type == "rheostat":
            na = terminal_to_node[f"{comp.id}:fixed_a"]
            nw = terminal_to_node[f"{comp.id}:wiper"]
            nb = terminal_to_node[f"{comp.id}:fixed_b"]
            p = min(1.0, max(0.0, comp.wiper_position))
            r_total = max(0.1, comp.max_resistance)
            r_aw = max(0.02, r_total * p)
            r_wb = max(0.02, r_total * (1.0 - p))
            stamp_conductance(na, nw, 1.0 / r_aw)
            stamp_conductance(nw, nb, 1.0 / r_wb)
            resistor_branches.append((f"{comp.id}:aw", na, nw, r_aw))
            resistor_branches.append((f"{comp.id}:wb", nw, nb, r_wb))

    for idx, bat in enumerate(batteries):
        n_pos = terminal_to_node[f"{bat.id}:pos"]
        n_neg = terminal_to_node[f"{bat.id}:neg"]
        n_int = num_nodes + idx + 1  # 1-based node index for internal node
        i_var = num_nodes + len(batteries) + idx

        # Stamp ideal EMF: V(n_int) - V(n_neg) = bat.emf
        A[n_int - 1][i_var] += 1.0
        A[i_var][n_int - 1] += 1.0
        if n_neg > 0:
            A[n_neg - 1][i_var] -= 1.0
            A[i_var][n_neg - 1] -= 1.0
        b[i_var] = bat.emf

        # Stamp internal resistance between n_int and n_pos
        r_int = max(0.05, bat.internal_resistance)
        stamp_conductance(n_int, n_pos, 1.0 / r_int)

    sol = _solve_linear_system(A, b)
    node_voltages: Dict[str, float] = {"0": 0.0}
    if sol is not None:
        for i in range(1, num_nodes + 1):
            node_voltages[str(i)] = sol[i - 1]

    def get_v(node_idx: int) -> float:
        return node_voltages.get(str(node_idx), 0.0)

    branch_currents: Dict[str, float] = {}
    for bid, n1, n2, r in resistor_branches:
        v1 = get_v(n1)
        v2 = get_v(n2)
        branch_currents[bid] = (v1 - v2) / r

    # Total battery current
    total_bat_current = 0.0
    if sol is not None:
        for idx in range(len(batteries)):
            i_var = num_nodes + len(batteries) + idx
            # Current leaving positive terminal is -sol[i_var] (MNA convention)
            total_bat_current += abs(sol[i_var])

    short_circuit = total_bat_current > 8.0
    warnings: List[str] = []
    if short_circuit:
        warnings.append(
            f"SHORT CIRCUIT DETECTED! Battery current surged to {total_bat_current:.2f} A. "
            "Check for direct battery short or Ammeter connected in parallel."
        )

    instruments: Dict[str, InstrumentReading] = {}
    for comp in components:
        if comp.type == "ammeter":
            raw_i = branch_currents.get(comp.id, 0.0)
            reversed_pol = raw_i < -1e-4
            mag = abs(raw_i)
            if enable_noise and mag > 1e-4:
                jitter = _deterministic_jitter(
                    f"{comp.id}:{mag:.5f}:{len(wires)}", mag * 0.003
                )
                mag = max(0.0, mag + jitter)
            observed = _quantize_to_least_count(mag + comp.zero_error, comp.least_count)
            corrected = _quantize_to_least_count(observed - comp.zero_error, comp.least_count)
            out_of_range = mag > comp.range_max
            instruments[comp.id] = InstrumentReading(
                component_id=comp.id,
                type="ammeter",
                true_value=round(raw_i, 5),
                observed_value=observed,
                corrected_value=max(0.0, corrected),
                unit="A",
                least_count=comp.least_count,
                zero_error=comp.zero_error,
                reversed_polarity=reversed_pol,
                out_of_range=out_of_range,
            )

        elif comp.type == "voltmeter":
            n_pos = terminal_to_node[f"{comp.id}:pos"]
            n_neg = terminal_to_node[f"{comp.id}:neg"]
            raw_v = get_v(n_pos) - get_v(n_neg)
            reversed_pol = raw_v < -1e-4
            mag = abs(raw_v)
            if enable_noise and mag > 1e-4:
                jitter = _deterministic_jitter(
                    f"{comp.id}:{mag:.5f}:{len(wires)}", mag * 0.0025
                )
                mag = max(0.0, mag + jitter)
            observed = _quantize_to_least_count(mag + comp.zero_error, comp.least_count)
            corrected = _quantize_to_least_count(observed - comp.zero_error, comp.least_count)
            out_of_range = mag > comp.range_max
            instruments[comp.id] = InstrumentReading(
                component_id=comp.id,
                type="voltmeter",
                true_value=round(raw_v, 5),
                observed_value=observed,
                corrected_value=max(0.0, corrected),
                unit="V",
                least_count=comp.least_count,
                zero_error=comp.zero_error,
                reversed_polarity=reversed_pol,
                out_of_range=out_of_range,
            )

    is_open = total_bat_current < 1e-4
    return CircuitSolveResult(
        node_voltages=node_voltages,
        terminal_to_node=terminal_to_node,
        branch_currents=branch_currents,
        instruments=instruments,
        short_circuit=short_circuit,
        short_circuit_current=round(total_bat_current, 4),
        total_circuit_current=round(total_bat_current, 4),
        is_open_circuit=is_open,
        warnings=warnings,
    )
