"""Exact graph-consistent pairing of two conformers (ADR-0098, decision 2).

Two structures of one molecule share a bond graph. ``pair_rmsd`` finds the atom mapping that is a
graph automorphism, and the proper rotation, that minimise the RMSD over every atom, hydrogens
included. A mapping that is not an automorphism never exists in the search, so no hydrogen of a
t-butyl group crosses to another methyl, a Cp ring turns as one, and a ring flip stays consistent.

The method is the exact hierarchical node assignment (HNA) of J. M. Vasquez-Perez, J. Chem. Theory
Comput. 2026, 22 (12), 6118-6127, DOI 10.1021/acs.jctc.6c00545, written from the published
pseudocode of its SI 3 (S1 to S3 and Figure S1) alone. No code of that work, of iRMSD or CREST
(P. Pracht, J. Chem. Inf. Model. 2025, 65 (9), 4501-4511, DOI 10.1021/acs.jcim.4c02143), of
FlashRMSD or of Molcomp was read (the iRMSD program is only ever run, as a test-only oracle in an
isolated venv, and its files are never opened). The fit is
Kabsch's (W. Kabsch, Acta Cryst. A 1976, 32, 922-923, DOI 10.1107/S0567739476001873), proper
rotations only: a structure and its mirror image do not superimpose.

How the pseudocode is realised here:

* S1 (``_refine``): atoms are partitioned by element and refined by the multiset of their
  neighbours' parts until stable. The paper compares neighbour *sets*; a multiset is a strictly
  finer comparison that also separates atoms of different degree, so every mapping it admits is
  still an automorphism. The two structures share the graph, so both are refined together as two
  copies and a part holds the same number of atoms of each.
* S2 (``_Node``): the assignment tree, built lazily and once per graph. A node is a group of
  coupled unassigned parts. It fixes one atom of its smallest part and tries every image of it;
  each choice refines to the atoms it forces, and the parts left over fall into independent child
  groups. Parts are coupled when assigning an atom in one splits the other.
* S3 (``_solve``): depth-first search of that tree for the exact minimum of the summed squared
  distances. Independent children add; only a chain of dependent choices multiplies.
* Figure S1 (``_best_for_start``): alternate Kabsch alignment with the assignment until the mapping
  repeats, at most 50 times. Eta departs from the paper here: the random initial rotations are
  replaced by deterministic ones, so a run reproduces. The starts are the identity, two Kabsch
  fits under the identity mapping (all atoms, then the heavy atoms), the four proper
  principal-axis sign sets, and, when two principal moments lie within 1 %, turns of 30 degree
  steps about the unique axis (every 90 degree and every order-3, 5 and 6 turn lies on that grid).
  An alternation from one start can stop in a local minimum above the exact one (measured on
  ethane, mesitylene and Cp models), so a final stage scores a 3-D rotation grid of icosahedral
  directions with the cheap ``forced_rms`` bound and takes its 3 best distinct mappings through
  the full alternation. The identity mapping is always a candidate too.

The one exception to "every atom, hydrogens included" is the free rotor (ADR-0098, decision 8; TJ
b', 12-08): the H of a contact-free CH3, NH3 or SiH3 leave the comparison (``free_rotor_hydrogens``,
``RotorFreeGraph``), because a methyl at a different angle is the same conformer. ADR-0105 (TJ
Q-K5 B, 12-10) extends it to a CF3 or CCl3, whose X leave the comparison unless an X has an atom
more than three bonds away closer than the sum of their van der Waals radii (RDKit's Bondi-type
radii; A. Bondi, J. Phys. Chem. 1964, 68, 441-451, DOI 10.1021/j100785a001) in any structure.

There is no parity restriction (ADR-0098, Q-RT2 A): swapping the two hydrogens of a diastereotopic
CH2 gives the same point set, so it is the same structure.

Uncertain contacts (ADR-0098, decision 5) become singleton parts, through ``uncertain_atoms``: the
uncertain atom is paired with itself only, which can split a class and never merge two. ``B`` and
``B_H`` are arguments, never defaults. Slice 08 measured them as the largest change of any bonded
contact (perceiver cutoff, H one bond) between the saddle, the reference and every ensemble
member, over the four stored blocks.

* **Rule:** the largest ``|d_member - d_reference|`` over every pair bonded (perceiver cutoff, H one
  bond) in the reference or in any member; B over heavy-heavy pairs, B_H over H-heavy pairs.
* **B = 0.3063 A:** Ru TS_cis, atom pair [1, 3] (a heavy-atom contact; this block's forming pair is
  1-95, not this one), member 15, d from 1.4776 A (reference, min) to 1.7839 A (member, max).
* **B_H = 0.2487 A:** Ru TS_trans, atom pair [94, 97], member 7, d from 1.0796 A (reference, max)
  down to 0.8309 A (member, min).

Source: ``docs/prd/v0.10.4/pairing_measure/measure.py spread`` (values copied from its JSON). The
other blocks' B and B_H are in ``docs/prd/v0.10.4/DEDUP_BODY_08.md`` with their source rows.
"""

import math
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from eta_rxncat.core.selectivity_models import (
    DedupMergeRecord,
    DedupPairingRecord,
    RotorRefusalRecord,
)
from eta_rxncat.thermo._geometry import inertia_tensor
from eta_rxncat.thermo.masses import atomic_masses_amu

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.intp]

MAX_ITERATIONS = 50
"""Figure S1's alternation stops here and returns the best mapping seen (``capped``)."""

MAX_TREE_NODES = 10_000
"""The assignment tree stops growing here and raises ``PairingError``.

A well-refined partition keeps the tree small (17 to 109 nodes on the four stored blocks, guarded
and unguarded; slice 09's proof gives the measuring command); a tree this big means the partition
was not refined, so it fails fast and clearly instead of enumerating.
"""

MAX_ASSIGN_OPTIONS = 200_000
"""One ``assign`` call evaluates at most this many tree options, then raises ``PairingError``.

The same blocks need 34 to 242 options per ``assign``.
"""

DEDUP_RULE = 2
"""The dedup rule a stored stage's key carries as ``dedup.rule`` (ADR-0098): 1 was the
automorphism table (ADR-0044, ADR-0096), 2 is this pairing. A stage whose stored content
depends on a dedup carries it only when a dedup could compare two structures."""

DISPLACEMENT_MAX_ANGSTROM = 0.781
"""D, the largest single-atom displacement two structures may have and still be one (ADR-0098,
decision 3). TJ's word (Q-D6 A, "A: 0.781 Å (Rec)", kept by b', 12-08): the midpoint of the gap
between the two measured ends. Slice 10's page records the ends and the frame cases; slice 11's
page re-measured them under the rotor rule. Every dedup site passes this constant."""

DISPLACEMENT_SAME_END_ANGSTROM = 0.507
"""The lower end of that gap under the rotor rule (ADR-0098, decision 3): CPA TS-1-major, pair
41/53, atom 82 (slice 11's page). NHC's own end falls to 0.426 Å under the rule, and 0.507 Å is the
end over all four blocks. A merge whose displacement passes it is ``in_gap``: it lies between the
duplicates measured and the first real difference, and slice 06 stops on it."""

GUARD_HEAVY_SPREAD_ANGSTROM = 0.3063
"""B (ADR-0098, decision 5): the largest change of any heavy-heavy contact over the four stored
blocks (Ru TS_cis, pair 1/3). Measured by slice 08; its page (DEDUP_BODY_08.md, section 2) gives
every block's value."""

GUARD_H_SPREAD_ANGSTROM = 0.2487
"""B_H (ADR-0098, decision 5): the largest change of any H-heavy contact over the same blocks (Ru
TS_trans, pair 94/97). Measured by slice 08, in the same section."""

NEAR_DEGENERATE = 0.01
"""Two principal moments within this relative gap add the 90 degree starts."""

PERCEIVER_MARGIN = 0.45
"""``mapping.report.perceive_bonds`` bonds a pair closer than the covalent-radius sum + 0.45 A."""

PREFILTER_MOMENT_TOLERANCE_REL = 0.061
"""The principal-moment pre-filter's tolerance (ADR-0106, decision 2; TJ Q-K2 "A + C", 12-10).

Two structures whose relative principal-moment difference exceeds it are not the same structure,
and no pairing is computed. The basis is measured, not chosen: resolve's PM-D1 (12-10) took the
largest difference over every merged pair of the v0.10.4 stored blocks (2,041 sampler merges and 40
ensemble merges), 0.030616 (NHC sampler), and doubled it: 2 x 0.030616 = 0.061231, written 0.061.
It changes only through a new ADR with a re-measure; it is not a plan option and enters no key."""


def prefilter_moment_floor(masses_amu: FloatArray, rmsd_max_angstrom: float) -> float:
    """Return the small-moment floor (amu A^2) of one pair: W / (1 - sqrt(1 - 0.061))^2.

    A component whose larger moment is below it does not count toward a skip (ADR-0106, slice 06).
    With this floor the filter never skips a pair the pairing would call the same, for any
    structure. The bound, for two structures the pairing merges at the site's RMSD r:

    * The pairing maps each atom onto one of its own element (``is_automorphism``) and rotates
      properly, neither of which changes a principal moment. After that fit the residuals e_i
      satisfy sum |e_i|^2 <= N r^2 (unit-mass RMSD over the N = ``graph.keep`` atoms) and
      |e_i| < D (``DISPLACEMENT_MAX_ANGSTROM``) for every atom.
    * For a unit axis v, v.T I v is the squared length of the vector of sqrt(m_i) times each atom's
      offset from the centre of mass, perpendicular to v. That vector is linear in the
      coordinates, so by the triangle inequality its length changes by at most sqrt(W), where
      W = sum m_i |e_i|^2 bounds the mass-weighted residual (re-centring only lowers it). By the
      min-max theorem the same holds for every sorted principal moment:
      |sqrt(I_k^a) - sqrt(I_k^b)| <= sqrt(W), the first-order term included.
    * W is taken at its worst case under both limits: the residual on the heaviest atoms first,
      each up to D^2, until N r^2 is used. Displacement concentrated on heavy atoms is covered.
    * Then with I = max(I_k^a, I_k^b) the relative difference is at most
      1 - (1 - sqrt(W / I))^2, which is at most 0.061 whenever I >= W / (1 - sqrt(1 - 0.061))^2,
      about 1,042 W. A component at or above the floor cannot pass the tolerance for a merged
      pair, and one below it does not count.

    ``masses_amu`` are the pairing's own atoms' masses and r is the RMSD the site compares with, so
    the floor is per pair. It is a worst case, so it is large: 12,396 amu A^2 for I-C#C-C#C-I and
    1,563 for butane's 8 kept atoms (its methyl H are free rotors) at r = 0.125 A. The filter
    skips only where a moment is that large and differs by more than 0.061; on a smaller structure
    it skips nothing. It can only make the filter skip less. The one thing it does not cover is
    floating-point rounding in the moments (about 1e-12 relative), at a pair exactly on the bound.
    """
    budget = len(masses_amu) * rmsd_max_angstrom**2
    worst = 0.0
    for mass in sorted((float(m) for m in masses_amu), reverse=True):
        share = min(DISPLACEMENT_MAX_ANGSTROM**2, budget)
        worst += mass * share
        budget -= share
        if budget <= 0.0:
            break
    return worst / (1.0 - math.sqrt(1.0 - PREFILTER_MOMENT_TOLERANCE_REL)) ** 2


class PairingError(Exception):
    """The pairing could not be completed (an internal inconsistency, never a verdict)."""


@dataclass(frozen=True)
class PairResult:
    """The best pairing of two structures.

    ``mapping[i]`` is the atom of ``other_xyz`` placed at atom ``i`` of the reference; it is a
    graph automorphism. ``rmsd`` and ``max_displacement`` are after the best proper rotation of
    that mapping, over every atom; ``max_displacement`` belongs to atom ``moved_atom``.
    ``iterations`` is the alternation count of the best start; ``starts`` counts every alternation
    the search began (the deterministic starts and the refined grid candidates), ``steps_total``
    their steps summed and ``steps_max`` the longest one (the cap is ``MAX_ITERATIONS``), which
    ADR-0098 decision 7 records per run.
    """

    rmsd: float
    max_displacement: float
    moved_atom: int
    mapping: tuple[int, ...]
    start: str
    iterations: int
    capped: bool
    starts: int = 0
    steps_total: int = 0
    steps_max: int = 0


@dataclass(frozen=True)
class UncertainEvent:
    """One reason an atom pair or an H was made a singleton part (reported on the page)."""

    kind: Literal["heavy_pair", "h_gap"]
    atoms: tuple[int, ...]
    value: float
    threshold: float
    bonded: bool


@dataclass(frozen=True)
class UncertainAtoms:
    """The atoms the fail-safe guard makes singleton parts, with each event behind them."""

    atoms: frozenset[int] = frozenset()
    events: tuple[UncertainEvent, ...] = field(default_factory=tuple)

    def union(self, other: "UncertainAtoms") -> "UncertainAtoms":
        """Return the guard of two structures together (the ensemble's guard is their union)."""
        return UncertainAtoms(self.atoms | other.atoms, self.events + other.events)


# ---------------------------------------------------------------------------------------------
# S1: refinement of the partition


def _refine(
    adj: Sequence[Sequence[int]],
    left: list[int],
    right: list[int],
    dirty_left: Iterable[int],
    dirty_right: Iterable[int],
) -> tuple[bool, set[int]]:
    """Refine two colourings of one graph to a self-consistent partition (S1), in place.

    A part is a colour; it holds atoms of both copies. Atoms of one part whose neighbour colours
    differ are split into new parts, until nothing splits. Only parts next to a changed atom are
    re-examined. Returns ``(consistent, split_colours)``: not consistent when a split would leave a
    part with different atom counts on the two sides, so no automorphism extends the choice.
    """
    members: dict[int, tuple[list[int], list[int]]] = defaultdict(lambda: ([], []))
    for atom, colour in enumerate(left):
        members[colour][0].append(atom)
    for atom, colour in enumerate(right):
        members[colour][1].append(atom)
    next_colour = max(max(left, default=0), max(right, default=0)) + 1
    queue = {left[a] for a in dirty_left} | {right[a] for a in dirty_right}
    split: set[int] = set()
    while queue:
        colour = queue.pop()
        atoms_l, atoms_r = members[colour]
        if len(atoms_l) + len(atoms_r) <= 2:
            continue
        groups: dict[tuple[int, ...], tuple[list[int], list[int]]] = {}
        for atom in atoms_l:
            sig = tuple(sorted(left[w] for w in adj[atom]))
            groups.setdefault(sig, ([], []))[0].append(atom)
        for atom in atoms_r:
            sig = tuple(sorted(right[w] for w in adj[atom]))
            groups.setdefault(sig, ([], []))[1].append(atom)
        if len(groups) == 1:
            continue
        ordered = [groups[sig] for sig in sorted(groups)]
        if any(len(g_l) != len(g_r) for g_l, g_r in ordered):
            return False, split
        split.add(colour)
        members[colour] = ordered[0]
        for g_l, g_r in ordered[1:]:
            new = next_colour
            next_colour += 1
            members[new] = (g_l, g_r)
            for atom in g_l:
                left[atom] = new
                queue.update(left[w] for w in adj[atom])
            for atom in g_r:
                right[atom] = new
                queue.update(right[w] for w in adj[atom])
    return True, split


# ---------------------------------------------------------------------------------------------
# S2: the assignment tree


@dataclass
class _Option:
    """One choice in a node: the pairs it forces, and the independent groups left to assign."""

    rows: IntArray
    cols: IntArray
    children: tuple["_Node", ...]


@dataclass
class _Cell:
    left: tuple[int, ...]
    right: tuple[int, ...]


class _Node:
    """A group of coupled unassigned parts, expanded on first use and then kept (S2)."""

    __slots__ = ("cells", "colours", "options")

    def __init__(self, cells: tuple[_Cell, ...], left: list[int], right: list[int]) -> None:
        """Store the refined partition and the root of the assignment tree."""
        self.cells = cells
        self.colours: tuple[list[int], list[int]] | None = (left, right)
        self.options: list[_Option] | None = None


class PairingGraph:
    """The reference graph's refined partition and assignment tree, built once and reused.

    Build it with ``PairingGraph.build``; ``pair_rmsd`` takes it with two coordinate sets.
    """

    def __init__(
        self,
        symbols: Sequence[str],
        adjacency: tuple[tuple[int, ...], ...],
        edges: frozenset[tuple[int, int]],
        left: list[int],
        right: list[int],
        singletons: frozenset[int],
    ) -> None:
        """Store the refined partition and the root of the assignment tree."""
        self.symbols = tuple(symbols)
        self.n_atoms = len(symbols)
        self._adj = adjacency
        self._edges = edges
        self.singletons = singletons
        self._nodes: dict[tuple[tuple[tuple[int, ...], tuple[int, ...]], ...], _Node] = {}
        by_colour: dict[int, list[int]] = defaultdict(list)
        for atom, colour in enumerate(left):
            by_colour[colour].append(atom)
        self.classes: tuple[tuple[int, ...], ...] = tuple(
            sorted(tuple(atoms) for atoms in by_colour.values())
        )
        forced = [atoms[0] for atoms in self.classes if len(atoms) == 1]
        cells = [_Cell(atoms, atoms) for atoms in self.classes if len(atoms) > 1]
        children = self._components(cells, left, right)
        rows = np.asarray(forced, dtype=np.intp)
        self._root = _Option(rows, rows.copy(), children)

    @classmethod
    def build(
        cls,
        symbols: Sequence[str],
        bonds: Sequence[tuple[int, int]],
        singletons: Iterable[int] = (),
    ) -> "PairingGraph":
        """Partition the atoms of a bond graph (S1) and prepare its assignment tree (S2).

        Atoms are labelled by element; charge, spin and bond orders do not enter. Each atom of
        ``singletons`` is made a part of its own, so it can only pair with itself.
        """
        n = len(symbols)
        adj: list[set[int]] = [set() for _ in range(n)]
        for i, j in bonds:
            if i != j:
                adj[i].add(j)
                adj[j].add(i)
        adjacency = tuple(tuple(sorted(a)) for a in adj)
        edges = frozenset((min(i, j), max(i, j)) for i, j in bonds if i != j)
        element_id = {s: k for k, s in enumerate(sorted(set(symbols)))}
        colours = [element_id[s] for s in symbols]
        next_colour = len(element_id)
        fixed = frozenset(singletons)
        for atom in sorted(fixed):
            colours[atom] = next_colour
            next_colour += 1
        left, right = list(colours), list(colours)
        ok, _ = _refine(adjacency, left, right, range(n), range(n))
        if not ok:  # two identical copies always refine consistently
            raise PairingError("the reference graph did not refine consistently")
        return cls(symbols, adjacency, edges, left, right, fixed)

    # -- reported structure ------------------------------------------------------------------

    @property
    def class_count(self) -> int:
        """The number of atom classes (parts of the refined partition)."""
        return len(self.classes)

    @property
    def largest_class(self) -> int:
        """The size of the largest atom class."""
        return max((len(c) for c in self.classes), default=0)

    def class_size(self, atom: int) -> int:
        """Return the size of the class of ``atom`` in this graph's refined partition."""
        return next(len(c) for c in self.classes if atom in c)

    @property
    def tree_size(self) -> int:
        """The assignment-tree nodes expanded so far (grows as pairs visit new states)."""
        return len(self._nodes)

    # -- tree construction -------------------------------------------------------------------

    def _components(
        self, cells: list[_Cell], left: list[int], right: list[int]
    ) -> tuple["_Node", ...]:
        """Group unassigned parts into independent nodes: parts that an assignment couples."""
        if not cells:
            return ()
        owner = {}
        for k, cell in enumerate(cells):
            for atom in cell.left:
                owner[left[atom]] = k
        parent = list(range(len(cells)))

        def find(k: int) -> int:
            """Find."""
            while parent[k] != k:
                parent[k] = parent[parent[k]]
                k = parent[k]
            return k

        for k, cell in enumerate(cells):
            trial_l, trial_r = list(left), list(right)
            fresh = max(max(left), max(right)) + 1
            a, b = cell.left[0], cell.right[0]
            trial_l[a] = trial_r[b] = fresh
            ok, split = _refine(self._adj, trial_l, trial_r, self._adj[a], self._adj[b])
            if not ok:  # this representative extends to no automorphism; couple it to nothing
                continue
            for colour in split:
                other = owner.get(colour)
                if other is not None and other != k:
                    parent[find(other)] = find(k)
        groups: dict[int, list[_Cell]] = defaultdict(list)
        for k, cell in enumerate(cells):
            groups[find(k)].append(cell)
        nodes = []
        for group in groups.values():
            key = tuple(sorted((c.left, c.right) for c in group))
            node = self._nodes.get(key)
            if node is None:
                if len(self._nodes) >= MAX_TREE_NODES:
                    raise PairingError(
                        f"the assignment tree passed {MAX_TREE_NODES} nodes: the partition is "
                        "not refined"
                    )
                node = _Node(tuple(group), left, right)
                self._nodes[key] = node
            nodes.append(node)
        return tuple(nodes)

    def _expand(self, node: _Node) -> list[_Option]:
        """Build a node's options: fix one atom of its smallest part, try every image of it."""
        if node.options is not None:
            return node.options
        assert node.colours is not None
        left0, right0 = node.colours
        target = min(node.cells, key=lambda c: (len(c.left), c.left[0]))
        a = target.left[0]
        region_l = sorted({atom for c in node.cells for atom in c.left})
        region_r = sorted({atom for c in node.cells for atom in c.right})
        in_l, in_r = set(region_l), set(region_r)
        options: list[_Option] = []
        for b in target.right:
            left, right = list(left0), list(right0)
            fresh = max(max(left), max(right)) + 1
            left[a] = right[b] = fresh
            ok, _ = _refine(self._adj, left, right, self._adj[a], self._adj[b])
            if not ok:
                continue
            for atom in range(self.n_atoms):
                if (atom not in in_l and left[atom] != left0[atom]) or (
                    atom not in in_r and right[atom] != right0[atom]
                ):
                    raise PairingError("an assignment reached a part outside its group")
            by_colour: dict[int, tuple[list[int], list[int]]] = defaultdict(lambda: ([], []))
            for atom in region_l:
                by_colour[left[atom]][0].append(atom)
            for atom in region_r:
                by_colour[right[atom]][1].append(atom)
            rows: list[int] = []
            cols: list[int] = []
            cells: list[_Cell] = []
            for atoms_l, atoms_r in by_colour.values():
                atoms_l = sorted(set(atoms_l))
                atoms_r = sorted(set(atoms_r))
                if len(atoms_l) != len(atoms_r):
                    break
                if len(atoms_l) == 1:
                    rows.append(atoms_l[0])
                    cols.append(atoms_r[0])
                else:
                    cells.append(_Cell(tuple(atoms_l), tuple(atoms_r)))
            else:
                children = self._components(cells, left, right)
                options.append(
                    _Option(
                        np.asarray(rows, dtype=np.intp), np.asarray(cols, dtype=np.intp), children
                    )
                )
        if not options:
            raise PairingError("a group of parts admits no automorphism")
        node.options = options
        node.colours = None
        return options

    # -- S3 ----------------------------------------------------------------------------------

    def _solve(
        self, node: _Node, dist: FloatArray, budget: list[int]
    ) -> tuple[float, list[tuple[IntArray, IntArray]]]:
        best = np.inf
        best_pairs: list[tuple[IntArray, IntArray]] = []
        for option in self._expand(node):
            budget[0] -= 1
            if budget[0] < 0:
                raise PairingError(
                    f"one assignment passed {MAX_ASSIGN_OPTIONS} options: the partition is "
                    "not refined"
                )
            cost = float(dist[option.rows, option.cols].sum())
            pairs = [(option.rows, option.cols)]
            for child in option.children:
                child_cost, child_pairs = self._solve(child, dist, budget)
                cost += child_cost
                pairs.extend(child_pairs)
            if cost < best:
                best, best_pairs = cost, pairs
        return best, best_pairs

    def assign(self, dist: FloatArray) -> tuple[IntArray, float]:
        """Return the automorphism minimising the summed squared distance, and that sum.

        ``dist[i, j]`` is the squared distance of reference atom ``i`` to other atom ``j``. The
        result ``perm`` has ``perm[i]`` the other atom placed at ``i``.
        """
        cost = float(dist[self._root.rows, self._root.cols].sum())
        pairs = [(self._root.rows, self._root.cols)]
        budget = [MAX_ASSIGN_OPTIONS]
        for child in self._root.children:
            child_cost, child_pairs = self._solve(child, dist, budget)
            cost += child_cost
            pairs.extend(child_pairs)
        perm = np.empty(self.n_atoms, dtype=np.intp)
        for rows, cols in pairs:
            perm[rows] = cols
        return perm, cost

    def forced_rms(self, dist: FloatArray) -> float:
        """Return the RMS displacement of the atoms that can pair only with themselves."""
        rows = self._root.rows
        if len(rows) == 0:
            return 0.0
        return float(np.sqrt(dist[rows, self._root.cols].mean()))

    def is_automorphism(self, mapping: Sequence[int] | IntArray) -> bool:
        """Whether ``mapping`` permutes the atoms onto the same elements and bonds."""
        perm = np.asarray(mapping, dtype=np.intp)
        if sorted(perm.tolist()) != list(range(self.n_atoms)):
            return False
        if any(self.symbols[i] != self.symbols[int(perm[i])] for i in range(self.n_atoms)):
            return False
        mapped = {
            (min(int(perm[i]), int(perm[j])), max(int(perm[i]), int(perm[j])))
            for i, j in self._edges
        }
        return mapped == set(self._edges)


# ---------------------------------------------------------------------------------------------
# Figure S1: alignment and assignment


def _centred(xyz: FloatArray) -> FloatArray:
    return np.asarray(xyz - xyz.mean(axis=0), dtype=np.float64)


def _kabsch(reference: FloatArray, moved: FloatArray) -> FloatArray:
    """Return the proper rotation R with ``moved @ R.T`` best fitting ``reference`` (centred)."""
    u, _, vt = np.linalg.svd(moved.T @ reference)
    d = np.sign(np.linalg.det(vt.T @ u.T))
    return np.asarray(vt.T @ np.diag([1.0, 1.0, d if d != 0.0 else 1.0]) @ u.T, dtype=np.float64)


def _axes(xyz: FloatArray) -> tuple[FloatArray, FloatArray]:
    """Return the principal moments (ascending) and axes (columns) of unit-mass atoms."""
    inertia = (xyz**2).sum() * np.eye(3) - xyz.T @ xyz
    moments, axes = np.linalg.eigh(inertia)
    return moments, axes


TURN_STEP_DEGREES = 30
"""Turns about a symmetric top's unique axis: 90 degrees and every order-3, 5 and 6 turn lie on it
within 15 degrees of some start, which is near enough for the alternation to reach their basin."""


def _rotation(axis: int, degrees: float) -> FloatArray:
    c, s = float(np.cos(np.radians(degrees))), float(np.sin(np.radians(degrees)))
    i, j = (axis + 1) % 3, (axis + 2) % 3
    rot = np.eye(3)
    rot[i, i], rot[i, j], rot[j, i], rot[j, j] = c, -s, s, c
    return rot


def _starts(
    ref: FloatArray, other: FloatArray, heavy: NDArray[np.bool_]
) -> list[tuple[str, FloatArray]]:
    """Return the deterministic initial rotations of ``other`` (the identity first).

    Besides the identity and the principal-axis sets, two starts fit the structures with the
    identity mapping (all atoms, then the heavy atoms): they follow the atom order the structures
    were written in, which resolves the orientation a symmetric top's axes leave open.
    """
    starts: list[tuple[str, FloatArray]] = [("identity", np.eye(3))]
    starts.append(("fit", _kabsch(ref, other)))
    if 3 <= int(heavy.sum()) < len(ref):
        sub_r, sub_o = _centred(ref[heavy]), _centred(other[heavy])
        starts.append(("fit-heavy", _kabsch(sub_r, sub_o)))
    # the sub-fit's centring differs from the whole structure's, so its rotation is reused as is
    moments_r, axes_r = _axes(ref)
    _, axes_o = _axes(other)
    unique: list[int] = []
    scale = max(float(moments_r.max()), 1e-12)
    close = [
        abs(moments_r[i] - moments_r[j]) <= NEAR_DEGENERATE * scale
        for i, j in ((0, 1), (1, 2), (0, 2))
    ]
    if close[0] and close[1]:
        unique = [0, 1, 2]
    elif close[0]:
        unique = [2]
    elif close[1]:
        unique = [0]
    elif close[2]:
        unique = [1]
    det = float(np.linalg.det(axes_r) * np.linalg.det(axes_o))
    for s1 in (1.0, -1.0):
        for s2 in (1.0, -1.0):
            signs = np.diag([s1, s2, det * s1 * s2])
            tag = "".join("+" if v > 0 else "-" for v in np.diag(signs))
            base = axes_r @ signs @ axes_o.T
            starts.append((f"inertia{tag}", base))
            for axis in unique:
                for degrees in range(TURN_STEP_DEGREES, 360, TURN_STEP_DEGREES):
                    turned = axes_r @ _rotation(axis, degrees) @ signs @ axes_o.T
                    starts.append((f"inertia{tag}+{degrees}.{axis}", turned))
    return starts


GRID_REFINE = 3
"""How many of the rotation grid's distinct best mappings are taken through the full alternation."""


@lru_cache(maxsize=1)
def _icosahedral() -> tuple[FloatArray, ...]:
    """Return the 60 proper rotations of the icosahedron, built by closing two generators."""
    phi = (1.0 + 5.0**0.5) / 2.0

    def about(axis: Sequence[float], turns: int, of: int) -> FloatArray:
        """About."""
        k = np.asarray(axis, dtype=np.float64)
        k = k / np.linalg.norm(k)
        cross = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        theta = 2.0 * np.pi * turns / of
        return np.asarray(
            np.eye(3) + np.sin(theta) * cross + (1.0 - np.cos(theta)) * (cross @ cross),
            dtype=np.float64,
        )

    generators = [about((0.0, 1.0, phi), 1, 5), about((1.0, 1.0, 1.0), 1, 3)]
    group: list[FloatArray] = [np.eye(3)]
    frontier = [np.eye(3)]
    while frontier:
        fresh = []
        for element in frontier:
            for gen in generators:
                product = gen @ element
                if not any(np.allclose(product, seen, atol=1e-9) for seen in group):
                    group.append(product)
                    fresh.append(product)
        frontier = fresh
    return tuple(group)


def _squared_distances(ref: FloatArray, moved: FloatArray) -> FloatArray:
    """Return the n x n squared distances between the rows of ``ref`` and of ``moved``.

    Written per axis, (dx^2 + dy^2) + dz^2: the same products added in the same order as summing
    the squared difference over its 3-wide last axis, so the values are bit-identical, without the
    n x n x 3 temporary or the generic reduction (slice 06's profile: 83 % of a pairing).
    """
    dx = ref[:, 0, None] - moved[None, :, 0]
    dy = ref[:, 1, None] - moved[None, :, 1]
    dz = ref[:, 2, None] - moved[None, :, 2]
    return np.asarray(dx * dx + dy * dy + dz * dz, dtype=np.float64)


def _fit(ref: FloatArray, other: FloatArray, perm: IntArray) -> tuple[float, FloatArray]:
    """Return the RMSD of ``other[perm]`` after the best proper rotation, and the residuals."""
    placed = other[perm]
    rot = _kabsch(ref, placed)
    resid = ref - placed @ rot.T
    return float(np.sqrt((resid**2).sum() / len(ref))), resid


def _best_for_start(
    graph: PairingGraph, ref: FloatArray, other: FloatArray, rotation: FloatArray
) -> tuple[IntArray, float, int, bool]:
    """Alternate assignment and alignment from one rotation: (mapping, rmsd, steps, capped)."""
    rot = rotation
    last: IntArray | None = None
    best_perm: IntArray | None = None
    best_rmsd = np.inf
    for step in range(1, MAX_ITERATIONS + 1):
        dist = _squared_distances(ref, other @ rot.T)
        perm, _ = graph.assign(dist)
        rmsd, _ = _fit(ref, other, perm)
        if rmsd < best_rmsd:
            best_perm, best_rmsd = perm, rmsd
        if last is not None and np.array_equal(perm, last):
            assert best_perm is not None
            return best_perm, best_rmsd, step, False
        last = perm
        rot = _kabsch(ref, other[perm])
    assert best_perm is not None
    return best_perm, best_rmsd, MAX_ITERATIONS, True


def pair_rmsd(graph: PairingGraph, reference_xyz: FloatArray, other_xyz: FloatArray) -> PairResult:
    """Return the best graph-consistent pairing of ``other_xyz`` onto ``reference_xyz``.

    Every atom counts, hydrogens included, with the proper rotation only. The result is the lowest
    RMSD over the deterministic starts, with the identity mapping always a candidate; the returned
    mapping is checked to be an automorphism of the graph.
    """
    ref = _centred(np.asarray(reference_xyz, dtype=np.float64))
    other = _centred(np.asarray(other_xyz, dtype=np.float64))
    if ref.shape != (graph.n_atoms, 3) or other.shape != ref.shape:
        raise PairingError(f"coordinates must be {graph.n_atoms} x 3")
    identity = np.arange(graph.n_atoms, dtype=np.intp)
    best_perm = identity
    best_rmsd, _ = _fit(ref, other, identity)
    best_start, best_steps, any_capped = "identity-mapping", 0, False
    starts_run, steps_total, steps_max = 0, 0, 0
    heavy = np.asarray([s != "H" for s in graph.symbols], dtype=bool)
    for name, rotation in _starts(ref, other, heavy):
        perm, rmsd, steps, capped = _best_for_start(graph, ref, other, rotation)
        starts_run += 1
        steps_total += steps
        steps_max = max(steps_max, steps)
        any_capped = any_capped or capped
        if rmsd < best_rmsd - 1e-12:
            best_perm, best_rmsd, best_start, best_steps = perm, rmsd, name, steps
    screened: dict[bytes, tuple[float, IntArray]] = {}
    for base_name, base in _starts(ref, other, heavy)[1:4]:
        for turn in _icosahedral():
            dist = _squared_distances(ref, other @ (turn @ base).T)
            if graph.forced_rms(dist) > 3.0 * best_rmsd + 0.3:
                continue  # the atoms that can only pair with themselves are far apart: no use
            perm, _ = graph.assign(dist)
            screened.setdefault(perm.tobytes(), (_fit(ref, other, perm)[0], perm))
    for rmsd0, perm0 in sorted(screened.values(), key=lambda item: item[0])[:GRID_REFINE]:
        if rmsd0 > best_rmsd * 4.0 + 1e-9:
            break
        perm, rmsd, steps, capped = _best_for_start(graph, ref, other, _kabsch(ref, other[perm0]))
        starts_run += 1
        steps_total += steps
        steps_max = max(steps_max, steps)
        any_capped = any_capped or capped
        if rmsd < best_rmsd - 1e-12:
            best_perm, best_rmsd, best_start, best_steps = perm, rmsd, "grid", steps
    if not graph.is_automorphism(best_perm):
        raise PairingError("the pairing is not a graph automorphism")
    rmsd, resid = _fit(ref, other, best_perm)
    moves = np.linalg.norm(resid, axis=1)
    moved = int(np.argmax(moves))
    return PairResult(
        rmsd=rmsd,
        max_displacement=float(moves[moved]),
        moved_atom=moved,
        mapping=tuple(int(i) for i in best_perm),
        start=best_start,
        iterations=best_steps,
        capped=any_capped,
        starts=starts_run,
        steps_total=steps_total,
        steps_max=steps_max,
    )


def same_structure(
    result: PairResult,
    rmsd_max: float,
    displacement_max: float,
    operator: Literal["lt", "le"] = "lt",
) -> bool:
    """Whether a pairing is one structure: RMSD under ``rmsd_max`` and displacement under ``D``.

    ``operator`` is the calling site's comparison for the RMSD (``lt`` or ``le``; ADR-0044 keeps
    each site's own). The displacement is always strictly below ``displacement_max``.
    """
    rmsd_ok = result.rmsd < rmsd_max if operator == "lt" else result.rmsd <= rmsd_max
    return bool(rmsd_ok and result.max_displacement < displacement_max)


# ---------------------------------------------------------------------------------------------
# The fail-safe guard


@lru_cache(maxsize=None)
def _covalent_radius(symbol: str) -> float:
    from eta_rxncat.mapping.report import covalent_radius_angstrom

    return covalent_radius_angstrom(symbol)


def uncertain_atoms(
    symbols: Sequence[str],
    xyz: FloatArray,
    bonds: Sequence[tuple[int, int]],
    B: float,
    B_H: float,
) -> UncertainAtoms:
    """Return the atoms whose bonding the perceiver might read the other way (ADR-0098, item 5).

    * a non-H pair within ``B`` of the perceiver's cutoff (covalent-radius sum + 0.45 A), on either
      side of it: both atoms are uncertain;
    * an H whose nearest and second-nearest heavy atoms differ by less than ``2 * B_H``.

    ``bonds`` is the perceived graph, used only to say which events lie on a bond.
    """
    pos = np.asarray(xyz, dtype=np.float64)
    bonded = {(min(i, j), max(i, j)) for i, j in bonds}
    heavy = [i for i, s in enumerate(symbols) if s != "H"]
    atoms: set[int] = set()
    events: list[UncertainEvent] = []
    for ai, i in enumerate(heavy):
        for j in heavy[ai + 1 :]:
            cutoff = _covalent_radius(symbols[i]) + _covalent_radius(symbols[j]) + PERCEIVER_MARGIN
            dist = float(np.linalg.norm(pos[i] - pos[j]))
            if abs(dist - cutoff) < B:
                atoms.update((i, j))
                events.append(UncertainEvent("heavy_pair", (i, j), dist, cutoff, (i, j) in bonded))
    for h, symbol in enumerate(symbols):
        if symbol != "H" or len(heavy) < 2:
            continue
        dists = np.linalg.norm(pos[heavy] - pos[h], axis=1)
        order = np.argsort(dists)
        near, second = int(heavy[order[0]]), int(heavy[order[1]])
        gap = float(dists[order[1]] - dists[order[0]])
        if gap < 2.0 * B_H:
            atoms.add(h)
            events.append(
                UncertainEvent(
                    "h_gap",
                    (h, near, second),
                    gap,
                    2.0 * B_H,
                    (min(h, near), max(h, near)) in bonded,
                )
            )
    return UncertainAtoms(frozenset(atoms), tuple(events))


def ensemble_guard(
    symbols: Sequence[str],
    structures: Sequence[FloatArray],
    bonds: Sequence[tuple[int, int]],
    B: float,
    B_H: float,
    *,
    guard: Callable[..., UncertainAtoms] = uncertain_atoms,
) -> UncertainAtoms:
    """Return the union of every structure's uncertain atoms; nothing is built for fewer than two.

    Count first (ADR-0098, item 4): a seeds-only or one-state run has nothing to compare, so the
    guard is never evaluated and the run is unchanged.
    """
    if len(structures) < 2:
        return UncertainAtoms()
    merged = UncertainAtoms()
    for xyz in structures:
        merged = merged.union(guard(symbols, xyz, bonds, B, B_H))
    return merged


# ---------------------------------------------------------------------------------------------
# Free-rotor hydrogens (ADR-0098, decision 8; TJ b', 12-08)

ROTOR_CENTRES = frozenset({"C", "N", "Si"})
"""The elements that can centre a free H rotor: CH3, NH3 and SiH3 (decision 8)."""

CX3_HALOGENS = frozenset({"F", "Cl"})
"""The X of a free CX3 rotor on a carbon centre (ADR-0105; TJ Q-K5 B, 12-10)."""

CX3_EXCLUDED_BONDS = 3
"""Atoms within this many bonds of an X (reference graph) never count as its vdW contact."""


@lru_cache(maxsize=None)
def _vdw_radius(symbol: str) -> float:
    """Return RDKit's van der Waals radius of an element (``GetPeriodicTable().GetRvdw``).

    Bondi-type values (A. Bondi, J. Phys. Chem. 1964, 68, 441-451, DOI 10.1021/j100785a001).
    """
    from rdkit import Chem

    return float(Chem.GetPeriodicTable().GetRvdw(symbol))


@dataclass(frozen=True)
class RotorRefusal:
    """One candidate rotor that stays in the comparison, with its reason.

    ``reason`` is ``contact`` (``atoms`` = the H and the second atom, ``value`` its distance,
    ``cutoff`` the perceiver cutoff it fell under), ``vdw_contact`` (a CX3: ``atoms`` = the X and
    the second atom, ``value`` their distance, ``cutoff`` the sum of their vdW radii) or
    ``uncertain`` (``atoms`` = the centre and H or X that are in the guard's uncertain set;
    ``value`` and ``cutoff`` are zero).
    """

    centre: int
    reason: Literal["contact", "vdw_contact", "uncertain"]
    atoms: tuple[int, ...]
    value: float = 0.0
    cutoff: float = 0.0


@dataclass(frozen=True)
class FreeRotors:
    """The free rotors of an ensemble: the atoms that leave the comparison and what was refused.

    ``hydrogens`` holds every rotor atom left out: the H of a CH3, NH3 or SiH3, and the X of a
    CX3 (ADR-0105). The name is kept from decision 8; the record field
    ``free_rotor_hydrogens`` carries the same set.
    """

    hydrogens: frozenset[int] = frozenset()
    centres: tuple[int, ...] = ()
    refused: tuple[RotorRefusal, ...] = ()


def free_rotor_hydrogens(
    symbols: Sequence[str],
    bonds: Sequence[tuple[int, int]],
    structures: Sequence[FloatArray],
    uncertain: Iterable[int] = (),
) -> FreeRotors:
    """Return the free-rotor H of an ensemble, built once from the reference graph and every member.

    ADR-0098, decision 8 (TJ b', 12-08: "b': contact test, D 0.781 (Rec)"). A methyl at a
    different angle is the same conformer, so the H of a free CH3, NH3 or SiH3 take no part in the
    comparison; every other H stays in (OH, CH2, a hydride, an agostic or bridging H).

    * **Candidate:** a C, N or Si atom with exactly four neighbours in ``bonds``: three H that bond
      only to it, and one non-H atom. CH4 (four H) and CH2 are not; a CF3 or CCl3 is a CX3
      candidate (below).
    * **Contact test:** the candidate is refused if any of its H has a second atom (any element,
      other than its centre) closer than the perceiver cutoff (covalent-radius sum +
      ``PERCEIVER_MARGIN``) in any structure of ``structures``. The perceiver gives each H one
      bond, so an agostic CH3 would otherwise pass as a free methyl.
    * **Fail-safe (decision 5):** the candidate is refused if its centre or any of its H is in
      ``uncertain``.
    * **Count first:** below two structures nothing is evaluated and the result is empty.

    CX3 rotors (ADR-0105; TJ Q-K5, 12-10, "B: yes"): a carbon with exactly four neighbours, three
    X of one element (X in ``CX3_HALOGENS``) that bond only to it and one other non-H atom. Its X
    leave the comparison unless the **strict contact test** refuses it: some X has an atom closer
    than the sum of their van der Waals radii (``_vdw_radius``) in any structure, that atom lying
    more than ``CX3_EXCLUDED_BONDS`` bonds from the X in ``bonds``. The refusal reason is
    ``vdw_contact``; the fail-safe is the same, over the centre and its X.

    ``structures`` holds the reference and every member (the guard's own convention).
    """
    if len(structures) < 2:
        return FreeRotors()
    n = len(symbols)
    neighbours: list[set[int]] = [set() for _ in range(n)]
    for i, j in bonds:
        if i != j:
            neighbours[i].add(j)
            neighbours[j].add(i)
    unsure = frozenset(uncertain)
    radii = np.asarray([_covalent_radius(s) for s in symbols], dtype=np.float64)
    positions = [np.asarray(x, dtype=np.float64) for x in structures]
    hydrogens: set[int] = set()
    centres: list[int] = []
    refused: list[RotorRefusal] = []
    vdw: FloatArray | None = None
    for centre in range(n):
        if symbols[centre] not in ROTOR_CENTRES or len(neighbours[centre]) != 4:
            continue
        xs = _cx3_halogens(symbols, neighbours, centre)
        if xs:
            if vdw is None:
                vdw = np.asarray([_vdw_radius(s) for s in symbols], dtype=np.float64)
            refusal = _cx3_refusal(centre, xs, neighbours, positions, vdw, unsure)
            if refusal is not None:
                refused.append(refusal)
                continue
            centres.append(centre)
            hydrogens.update(xs)
            continue
        h_atoms = sorted(a for a in neighbours[centre] if symbols[a] == "H")
        others = [a for a in neighbours[centre] if symbols[a] != "H"]
        if len(h_atoms) != 3 or len(others) != 1:
            continue
        if any(neighbours[h] != {centre} for h in h_atoms):
            continue
        worst: RotorRefusal | None = None
        worst_margin = 0.0
        for xyz in positions:
            for h in h_atoms:
                dists = np.linalg.norm(xyz - xyz[h], axis=1)
                cutoffs = radii[h] + radii + PERCEIVER_MARGIN
                for near in np.nonzero(dists < cutoffs)[0].tolist():
                    if near in (h, centre):
                        continue
                    margin = float(dists[near] - cutoffs[near])
                    if worst is None or margin < worst_margin:
                        worst_margin = margin
                        worst = RotorRefusal(
                            centre, "contact", (h, near), float(dists[near]), float(cutoffs[near])
                        )
        if worst is not None:
            refused.append(worst)
            continue
        flagged = tuple(a for a in (centre, *h_atoms) if a in unsure)
        if flagged:
            refused.append(RotorRefusal(centre, "uncertain", flagged))
            continue
        centres.append(centre)
        hydrogens.update(h_atoms)
    return FreeRotors(frozenset(hydrogens), tuple(centres), tuple(refused))


def _cx3_halogens(symbols: Sequence[str], neighbours: list[set[int]], centre: int) -> list[int]:
    """Return the three X of a CX3 candidate at ``centre`` (ADR-0105, item 1), else ``[]``.

    The centre is a carbon with exactly four neighbours: three X of one element in
    ``CX3_HALOGENS``, each bonded only to the centre, and one other non-H atom. Mixed CX2Y, CX2H
    and CX4 are not candidates.
    """
    if symbols[centre] != "C" or len(neighbours[centre]) != 4:
        return []
    for element in sorted(CX3_HALOGENS):
        xs = sorted(a for a in neighbours[centre] if symbols[a] == element)
        if len(xs) != 3:
            continue
        (other,) = neighbours[centre].difference(xs)
        if symbols[other] == "H" or any(neighbours[x] != {centre} for x in xs):
            return []
        return xs
    return []


def _within_bonds(neighbours: list[set[int]], start: int, depth: int) -> set[int]:
    """Return the atoms at most ``depth`` bonds from ``start``, ``start`` included."""
    seen = {start}
    frontier = {start}
    for _ in range(depth):
        frontier = {b for a in frontier for b in neighbours[a]} - seen
        seen |= frontier
    return seen


def _cx3_refusal(
    centre: int,
    xs: list[int],
    neighbours: list[set[int]],
    positions: Sequence[FloatArray],
    vdw: FloatArray,
    unsure: frozenset[int],
) -> RotorRefusal | None:
    """Return why a CX3 candidate stays compared (ADR-0105, items 2 and 3), or ``None``.

    The strict contact test first: the closest (smallest distance minus vdW sum) X contact with an
    atom more than ``CX3_EXCLUDED_BONDS`` bonds away, in any structure, refuses it
    ``vdw_contact``. Then the fail-safe: the centre or an X in the uncertain set.
    """
    worst: RotorRefusal | None = None
    worst_margin = 0.0
    for x in xs:
        mask = np.ones(len(vdw), dtype=bool)
        mask[list(_within_bonds(neighbours, x, CX3_EXCLUDED_BONDS))] = False
        cutoffs = vdw[x] + vdw
        for xyz in positions:
            dists = np.linalg.norm(xyz - xyz[x], axis=1)
            for near in np.nonzero(mask & (dists < cutoffs))[0].tolist():
                margin = float(dists[near] - cutoffs[near])
                if worst is None or margin < worst_margin:
                    worst_margin = margin
                    worst = RotorRefusal(
                        centre, "vdw_contact", (x, near), float(dists[near]), float(cutoffs[near])
                    )
    if worst is not None:
        return worst
    flagged = tuple(a for a in (centre, *xs) if a in unsure)
    if flagged:
        return RotorRefusal(centre, "uncertain", flagged)
    return None


class RotorFreeGraph:
    """A pairing graph built on the structure with the free-rotor H removed (ADR-0098, decision 8).

    The rotor H take no part in the partition, the assignment, the fit, the RMSD or the
    displacement: pairing a structure is exactly pairing the structure with those atoms deleted.
    Results are reported in the original atom numbering: ``moved_atom`` is an original index, and
    ``mapping`` is full length with every removed H mapped to itself (it took no part).
    With no rotor H, ``pair`` equals ``pair_rmsd`` on a plain ``PairingGraph``.
    """

    def __init__(
        self,
        symbols: Sequence[str],
        bonds: Sequence[tuple[int, int]],
        rotors: FreeRotors | Iterable[int] = (),
        singletons: Iterable[int] = (),
    ) -> None:
        """Build the graph of the atoms that are left, with ``singletons`` renumbered."""
        dropped = rotors.hydrogens if isinstance(rotors, FreeRotors) else frozenset(rotors)
        self.n_atoms = len(symbols)
        self.dropped = frozenset(dropped)
        self.keep = tuple(i for i in range(self.n_atoms) if i not in self.dropped)
        new = {old: k for k, old in enumerate(self.keep)}
        self.graph = PairingGraph.build(
            [symbols[i] for i in self.keep],
            [(new[i], new[j]) for i, j in bonds if i in new and j in new],
            singletons=[new[i] for i in singletons if i in new],
        )

    def pair(self, reference_xyz: FloatArray, other_xyz: FloatArray) -> PairResult:
        """Pair ``other_xyz`` onto ``reference_xyz`` over the atoms that are left."""
        ref = np.asarray(reference_xyz, dtype=np.float64)
        other = np.asarray(other_xyz, dtype=np.float64)
        if ref.shape != (self.n_atoms, 3) or other.shape != ref.shape:
            raise PairingError(f"coordinates must be {self.n_atoms} x 3")
        keep = list(self.keep)
        result = pair_rmsd(self.graph, ref[keep], other[keep])
        mapping = list(range(self.n_atoms))
        for k, image in enumerate(result.mapping):
            mapping[keep[k]] = keep[image]
        return PairResult(
            rmsd=result.rmsd,
            max_displacement=result.max_displacement,
            moved_atom=keep[result.moved_atom],
            mapping=tuple(mapping),
            start=result.start,
            iterations=result.iterations,
            capped=result.capped,
            starts=result.starts,
            steps_total=result.steps_total,
            steps_max=result.steps_max,
        )


# ---------------------------------------------------------------------------------------------
# One pairing per ensemble, species or sampler run (ADR-0098, decisions 1, 4, 5, 7, 8)


@dataclass(frozen=True)
class Comparison:
    """One pair decided by the pairing: the fit, the verdict, and where it sits against D.

    ``displacement_margin`` is ``D`` minus the largest displacement. ``in_gap`` is true for a pair
    judged the same structure whose displacement passes ``DISPLACEMENT_SAME_END_ANGSTROM``.
    ``refused`` is true when the pairing raised ``PairingError``: ``same`` is then false and
    ``pair`` is the identity-mapping fit (``start`` ``refused``). ``prefiltered`` is true when the
    principal-moment pre-filter (ADR-0106) called the pair not the same without pairing: ``pair``
    is then the identity-mapping fit too (``start`` ``prefiltered``).
    """

    pair: PairResult
    same: bool
    displacement_margin: float
    in_gap: bool
    refused: bool = False
    prefiltered: bool = False

    def merge_fields(self) -> dict[str, float | int | bool]:
        """Return the pairing fields of a ``TSEnsembleMerge`` for this pair."""
        return {
            "max_displacement_angstrom": self.pair.max_displacement,
            "moved_atom": self.pair.moved_atom,
            "displacement_margin_angstrom": self.displacement_margin,
            "in_gap_bool": self.in_gap,
        }

    def merge_record(self, kept: str, merged: str) -> "DedupMergeRecord":
        """Return the record of this pair merged: ``merged`` folded into ``kept``."""
        return DedupMergeRecord(
            kept=kept,
            merged=merged,
            rmsd_angstrom=self.pair.rmsd,
            max_displacement_angstrom=self.pair.max_displacement,
            moved_atom=self.pair.moved_atom,
            displacement_margin_angstrom=self.displacement_margin,
            in_gap_bool=self.in_gap,
        )


def _refused_pair(
    reference_xyz: FloatArray, other_xyz: FloatArray, start: str = "refused"
) -> PairResult:
    """The fit reported for a refused pair: the identity mapping after its best proper rotation.

    A refused pair is never the same structure; this only gives a caller that records the pair's
    RMSD (the TS ensemble's ``rmsd_to_seed``) a defined, finite upper bound. Coordinates that are
    not two equal, finite ``n x 3`` arrays report zero. A pre-filtered pair reports the same fit
    with ``start`` ``prefiltered``.
    """
    ref = np.asarray(reference_xyz, dtype=np.float64)
    other = np.asarray(other_xyz, dtype=np.float64)
    identity = tuple(range(len(ref)))
    rmsd, moves, moved = 0.0, np.zeros(1), 0
    shaped = ref.ndim == 2 and ref.shape[1:] == (3,) and other.shape == ref.shape and len(ref) > 0
    if shaped and np.isfinite(ref).all() and np.isfinite(other).all():
        rmsd, resid = _fit(_centred(ref), _centred(other), np.arange(len(ref), dtype=np.intp))
        moves = np.linalg.norm(resid, axis=1)
        moved = int(np.argmax(moves))
    return PairResult(
        rmsd=rmsd,
        max_displacement=float(moves[moved]),
        moved_atom=moved,
        mapping=identity,
        start=start,
        iterations=0,
        capped=False,
    )


def principal_moments(xyz: FloatArray, masses: FloatArray) -> FloatArray:
    """Return the ascending principal moments of inertia (amu A^2) about the centre of mass."""
    return np.asarray(np.linalg.eigvalsh(inertia_tensor(xyz, masses)), dtype=np.float64)


def moment_difference(moments_a: FloatArray, moments_b: FloatArray, floor: float) -> float:
    """Return max_k |I_k^a - I_k^b| / max(I_k^a, I_k^b) over the ascending moments (ADR-0106).

    A component whose larger moment is below ``floor`` (amu A^2, ``prefilter_moment_floor``) does
    not count; with none left the difference is 0.0 (the pairing then decides).
    """
    larger = np.maximum(moments_a, moments_b)
    counted = larger >= floor
    if not counted.any():
        return 0.0
    return float((np.abs(moments_a - moments_b)[counted] / larger[counted]).max())


class EnsemblePairing:
    """The pairing of one ensemble, species or sampler run, built once from its reference graph.

    Every dedup site builds this the same way: the reference graph's bonds, the guard over the
    reference and every member (B and B_H), the free-rotor set over the same, and a pairing graph
    with the rotor H left out and the uncertain atoms as singletons. ``compare`` then decides one
    pair with ``same_structure`` and D. Build it with ``build``: it returns ``None`` below two
    structures (count first, ADR-0098 item 4), so a seeds-only or one-state run constructs nothing.

    ``guard=False`` leaves the guard out (no singletons; the rotor set then sees no uncertain
    atom). Only the mirror g check uses it (ADR-0104, TJ page 4A, 12-10): a structure and its own
    mirror image have identical interatomic distances, so perception cannot differ between them.

    ``PairingError`` is caught here, once, for every site (ADR-0104, red team M-4): a refused build
    compares nothing, and a refused pair is not the same structure, so both are kept (the
    fail-safe direction of ADR-0098 decision 5). Each refused pair is counted in ``pairs_refused``.

    ``prefilter=True`` puts the principal-moment pre-filter (ADR-0106) in front of ``compare``'s
    pairing: moments over the pairing's own atoms (the free-rotor atoms left out), mass-weighted,
    about the centre of mass. ``build``, which every merge-deciding site uses, turns it on; the
    constructor leaves it off, so the mirror checks (which construct directly) are never filtered.
    ``measure`` pairs without the filter, for a site that records the pair's RMSD (the TS
    ensemble's ``rmsd_to_seed``). Energy is never read (ADR-0097, ADR-0044).
    """

    def __init__(
        self,
        symbols: Sequence[str],
        bonds: Sequence[tuple[int, int]],
        structures: Sequence[FloatArray],
        *,
        include_h_in_rmsd: bool = True,
        guard: bool = True,
        prefilter: bool = False,
    ) -> None:
        """Build the guard, the rotor set and the pairing graph for ``structures``."""
        self.include_h_in_rmsd = include_h_in_rmsd
        self.uncertain = (
            ensemble_guard(
                symbols, structures, bonds, GUARD_HEAVY_SPREAD_ANGSTROM, GUARD_H_SPREAD_ANGSTROM
            )
            if guard
            else UncertainAtoms()
        )
        self.rotors = free_rotor_hydrogens(symbols, bonds, structures, self.uncertain.atoms)
        self.graph: RotorFreeGraph | None
        try:
            self.graph = RotorFreeGraph(symbols, bonds, self.rotors, self.uncertain.atoms)
        except PairingError:
            self.graph = None  # a refused build compares nothing
        self.prefilter = prefilter
        self._masses: FloatArray | None = None
        if prefilter and self.graph is not None:
            self._masses = atomic_masses_amu([symbols[i] for i in self.graph.keep])
        self.pairs_compared = 0
        self.pairs_capped = 0
        self.pairs_refused = 0
        self.pairs_prefiltered = 0
        self.starts = 0
        self.iterations_total = 0
        self.iterations_max = 0

    @property
    def build_refused(self) -> bool:
        """Whether the pairing graph could not be built (every pair is then refused)."""
        return self.graph is None

    @classmethod
    def build(
        cls,
        symbols: Sequence[str],
        bonds: Sequence[tuple[int, int]],
        structures: Sequence[FloatArray],
        *,
        include_h_in_rmsd: bool = True,
        guard: bool = True,
        prefilter: bool = True,
    ) -> "EnsemblePairing | None":
        """Return the pairing of ``structures``, or ``None`` when there is nothing to compare.

        The pre-filter is on unless ``prefilter`` is false (ADR-0106).
        """
        if len(structures) < 2:
            return None
        return cls(
            symbols,
            bonds,
            structures,
            include_h_in_rmsd=include_h_in_rmsd,
            guard=guard,
            prefilter=prefilter,
        )

    def _skips(self, reference_xyz: FloatArray, other_xyz: FloatArray, rmsd_max: float) -> bool:
        """Whether the pre-filter calls the pair not the same (moments beyond the tolerance).

        The small-moment floor is ``prefilter_moment_floor`` of the pairing's own atoms' masses and
        the site's ``rmsd_max``. Coordinates that are not two finite arrays of the graph's shape are
        never skipped: the pairing then refuses them as before.
        """
        if self._masses is None or self.graph is None:
            return False
        ref = np.asarray(reference_xyz, dtype=np.float64)
        other = np.asarray(other_xyz, dtype=np.float64)
        shape = (self.graph.n_atoms, 3)
        if ref.shape != shape or other.shape != shape:
            return False
        if not (np.isfinite(ref).all() and np.isfinite(other).all()):
            return False
        keep = list(self.graph.keep)
        difference = moment_difference(
            principal_moments(ref[keep], self._masses),
            principal_moments(other[keep], self._masses),
            prefilter_moment_floor(self._masses, rmsd_max),
        )
        return difference > PREFILTER_MOMENT_TOLERANCE_REL

    def compare(
        self,
        reference_xyz: FloatArray,
        other_xyz: FloatArray,
        rmsd_max: float,
        operator: Literal["lt", "le"],
    ) -> Comparison:
        """Pair ``other_xyz`` onto ``reference_xyz`` and decide it with the site's operator.

        With the pre-filter on, a pair whose principal moments differ beyond
        ``PREFILTER_MOMENT_TOLERANCE_REL`` is not the same structure and is not paired; it is
        counted in ``pairs_prefiltered`` and in none of the pairing's counts. Otherwise this is
        ``measure``. A refused pair (``PairingError``, or a refused build) is not the same.
        """
        if self.prefilter and self._skips(reference_xyz, other_xyz, rmsd_max):
            self.pairs_prefiltered += 1
            skipped = _refused_pair(reference_xyz, other_xyz, start="prefiltered")
            return Comparison(
                pair=skipped,
                same=False,
                displacement_margin=DISPLACEMENT_MAX_ANGSTROM - skipped.max_displacement,
                in_gap=False,
                prefiltered=True,
            )
        return self._paired(reference_xyz, other_xyz, rmsd_max, operator)

    def measure(
        self,
        reference_xyz: FloatArray,
        other_xyz: FloatArray,
        rmsd_max: float,
        operator: Literal["lt", "le"],
    ) -> Comparison:
        """Pair and decide as ``compare`` does, never filtered: every pair is paired and counted.

        For a site that records the pair's RMSD (the TS ensemble's ``rmsd_to_seed``, ADR-0106).
        A refused pair (``PairingError``, or a refused build) is not the same structure.
        """
        return self._paired(reference_xyz, other_xyz, rmsd_max, operator)

    def _paired(
        self,
        reference_xyz: FloatArray,
        other_xyz: FloatArray,
        rmsd_max: float,
        operator: Literal["lt", "le"],
    ) -> Comparison:
        """Pair, count and decide one pair (the pairing itself, with no pre-filter)."""
        try:
            if self.graph is None:
                raise PairingError("the pairing graph was not built")
            pair = self.graph.pair(reference_xyz, other_xyz)
        except PairingError:
            self.pairs_refused += 1
            refused = _refused_pair(reference_xyz, other_xyz)
            return Comparison(
                pair=refused,
                same=False,
                displacement_margin=DISPLACEMENT_MAX_ANGSTROM - refused.max_displacement,
                in_gap=False,
                refused=True,
            )
        self.pairs_compared += 1
        self.pairs_capped += int(pair.capped)
        self.starts += pair.starts
        self.iterations_total += pair.steps_total
        self.iterations_max = max(self.iterations_max, pair.steps_max)
        same = same_structure(pair, rmsd_max, DISPLACEMENT_MAX_ANGSTROM, operator)
        return Comparison(
            pair=pair,
            same=same,
            displacement_margin=DISPLACEMENT_MAX_ANGSTROM - pair.max_displacement,
            in_gap=same and pair.max_displacement > DISPLACEMENT_SAME_END_ANGSTROM,
        )

    def record(self) -> "DedupPairingRecord":
        """Return what this pairing did, for the run's record (ADR-0098, decision 7).

        A refused build has no partition: ``n_classes`` and ``largest_class`` are then 0.
        """
        graph = None if self.graph is None else self.graph.graph
        return DedupPairingRecord(
            displacement_max_angstrom=DISPLACEMENT_MAX_ANGSTROM,
            guard_B_angstrom=GUARD_HEAVY_SPREAD_ANGSTROM,
            guard_B_H_angstrom=GUARD_H_SPREAD_ANGSTROM,
            n_classes=0 if graph is None else graph.class_count,
            largest_class=0 if graph is None else graph.largest_class,
            uncertain_atoms=sorted(self.uncertain.atoms),
            free_rotor_hydrogens=sorted(self.rotors.hydrogens),
            refused_rotors=[
                RotorRefusalRecord(
                    centre=r.centre,
                    reason=r.reason,
                    atoms=list(r.atoms),
                    distance_angstrom=r.value,
                    cutoff_angstrom=r.cutoff,
                )
                for r in self.rotors.refused
            ],
            pairs_compared=self.pairs_compared,
            pairs_capped=self.pairs_capped,
            pairs_refused=self.pairs_refused,
            pairs_prefiltered=self.pairs_prefiltered,
            prefilter_moment_tolerance_rel=(
                PREFILTER_MOMENT_TOLERANCE_REL if self.pairs_prefiltered else None
            ),
            starts=self.starts,
            iterations_total=self.iterations_total,
            iterations_max=self.iterations_max,
            include_h_in_rmsd_false_bool=None if self.include_h_in_rmsd else True,
        )
