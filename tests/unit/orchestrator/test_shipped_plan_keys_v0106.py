"""No shipped plan's digest, frozen atoms or stage key moves (v0.10.6 slice 01, ADR-0107).

``shipped_table`` reads every plan under ``tests/e2e/data`` that binds. Its keys are the ones the
plan fixes before any engine call: ``geometry_opt`` of every species, and ``constrained_preopt``,
``ts_opt`` and ``frequency`` of every TS template, at every level. Each engine has one fixed
identity (no engine is built); stages, option resolution, the per-template recipe and the optimizer
identities are the real ones. The pins were computed at 06fb5cd, before the slice's source edits;
slice 03 added the Ir case's row and moved none. Slice 07 took the Ir structures out of the
repository, so that row has its own test, with the same three digests.
"""

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from eta_rxncat.core import EngineIdentity, MolecularState
from eta_rxncat.orchestrator.reporting import plan_digest
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import _minimizer, _Scheduler  # noqa: PLC2701
from eta_rxncat.orchestrator.species import _Runner, _with_kind  # noqa: PLC2701
from eta_rxncat.orchestrator.ts import _TSRun  # noqa: PLC2701
from eta_rxncat.orchestrator.ts_ensemble import _PreRelax  # noqa: PLC2701
from eta_rxncat.store import build_stage_key

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from si_data import requires_cpa, requires_ir  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / "e2e" / "data"
H2 = MolecularState(
    symbols=["H", "H"],
    coordinates=[[0.0, 0.0, 0.0], [0.0, 0.0, 0.74]],
    charge=0,
    spin_multiplicity=1,
)
"""Stands in for a species without a seed: its conformers come later, its stage is the point."""

PINS = {
    "cases/ru-metathesis-martinez2022/plans/gfn2.plan.yaml": (
        "52f8c79c99864814d696e6bc94baa611e963a51362b91ab3bab703d9161b75ec",
        "0dab57d42691ff17d2d52d1acf92314bf40057dccad6bcf28441a789eaa3bfae",
        "fd2974f1c5cf36ca71ed5e8b623b0800d9301036e7e45b072b50e70a36dca9fa",
    ),
    "cases/ru-metathesis-martinez2022/plans/uma.ens.plan.yaml": (
        "bb95113298853d06a9dcf41b475c348e0cf9d9d8f5fa225639b4f843bc8ce1a1",
        "0dab57d42691ff17d2d52d1acf92314bf40057dccad6bcf28441a789eaa3bfae",
        "65fd20cde3593e223cee72396b273980b80bc543a32c7a832e7b0bd364beff39",
    ),
    "cases/ru-metathesis-martinez2022/plans/uma.plan.yaml": (
        "1bb0112b4797d5877a0d8a757284a97ecebd9480fc3a368874cc920cc22a330e",
        "0dab57d42691ff17d2d52d1acf92314bf40057dccad6bcf28441a789eaa3bfae",
        "65fd20cde3593e223cee72396b273980b80bc543a32c7a832e7b0bd364beff39",
    ),
    "cases/sn2-cl-identity-parthiban2001/plans/gfn2.plan.yaml": (
        "328534c33331cef1a62b7a4fc36c770f2594abecad915344e4b745df3de89a64",
        "2d1f67a48b4e9a5a9b9f1f6ce46b8d98404b168e9ce33c40244523ef19cb2ef2",
        "4f54a089b1d7aaa8be4e204a7624279c0276c95664c82ccb5c8ea59d133064e8",
    ),
    "cases/sn2-cl-identity-parthiban2001/plans/uma.plan.yaml": (
        "c215aaaa78407ba87450166aaeab8033851f9ab2ee2ff6fda40d21fdf33f0077",
        "2d1f67a48b4e9a5a9b9f1f6ce46b8d98404b168e9ce33c40244523ef19cb2ef2",
        "99a0e81edcd3e5e08c7c2b12a51d08ae83a8a878ae80f781eb26e66598881a48",
    ),
    "e2e8/hf13_ts1b_x_graft.uma.plan.yaml": (
        "02b09fa976d551537e8b93da76817dc2894996e468d05fa5169d779c9ba52e0e",
        "10e72107b2eb99e12aea7c9aa7a536bf011793f598b492f1c9cafa2f56f6a2e9",
        "1e8b84d80bd9acc6685469ce299fcb3732dbf6aeaf3eafc34b0c9255a4765a4e",
    ),
    "e2e8/t3_ts1a_n_dft.plan.yaml": (
        "763efe808cf5a45cf8bec66f727bfc98afa5f4be73ea505291941827530b0089",
        "a9ba9109726f9740c5902cdb41228d8e113191670feb17d1976acea14baa371b",
        "4f350e875ce4253694e59c0f7ad8a90bf33802184d6ec748e865495cd76fb427",
    ),
    "e2e8/t4_endo_exo_unmapped.gfn2.plan.yaml": (
        "458105e4589d4c58548682f1c9579991c8604d831bedf8e6bf234bab0877d0f2",
        "d76316bf39b0d949bc2f6f41deb2c92b50294ac4a8b044f42f140e1fa1108ea9",
        "236efcb87e0913ee3ca8173a8055cd0a1dbb812857490ce43963fa50e6b4d9f7",
    ),
    "e2e8/t4_endo_exo_unmapped.uma.plan.yaml": (
        "83df7c722797c7c67b2b51fe83d6391229949fad7b6d4aecfb8fce64552023d6",
        "d76316bf39b0d949bc2f6f41deb2c92b50294ac4a8b044f42f140e1fa1108ea9",
        "2285bf05deb5c2a6987183e7394c5d19003ddcd9280f38b3141d103ea353b13d",
    ),
    "e2e8/t4_mapped_selectivity_pruned.gfn2.plan.yaml": (
        "6dd5c98883f82d7e83c3a84eb89571389a1879358ef76e97b9c2014171ba2775",
        "42e155ba3e58fe3d3a1617c4b017715be111df0ae8555ed2b537ef8a2b7b462b",
        "4bb7b743d8660f1374ef0c19e652f8d568d05d391596ebe52208e1309eba55e9",
    ),
    "e2e8/t4_mapped_selectivity_pruned.uma.plan.yaml": (
        "f3322a2de384ab1f7d49e32ad30bcc2cb6711e7337fbeca64ae04ed508c20a08",
        "42e155ba3e58fe3d3a1617c4b017715be111df0ae8555ed2b537ef8a2b7b462b",
        "61f8c209e7ed422f59e105cd45027e55de36465c560fdfcf26a05ea86eaaa138",
    ),
    "e2e9/t1.gfn2.plan.yaml": (
        "46a8c48324d787f8ab5fd467adfe8061341ecf267e6771974466c622f8d3dab7",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "e5ff69d219624eadc353ca23652865b5626ab43f54d3c9abf5b390ca195e9cd8",
    ),
    "e2e9/t1.uma.plan.yaml": (
        "5df0d633e7f552f0ab3a29c725efacbb9c032fba45b6a54919e791e93decf04d",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "4b10d5872182e65459d379106f1d194e2bda3d086f71e6f3f3b22b9bb36a03f7",
    ),
    "e2e9/t2.gfn2.gas.plan.yaml": (
        "f08a363093860d37b9be81a0eba111a1f10c263281547dbb9f6ec4c9e65ca42c",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "68bf32454c351179bb4dd8d714df0964603e187c7018a991432736c0c79504d4",
    ),
    "e2e9/t2.gfn2.plan.yaml": (
        "ee1bda411c00692e8b1ef350035dd2b1b214112961901ab71d9edf2b354241ec",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "69975b0533de6d5697b9c74d1920f41d01636841c9157c4d484f9bc5a66d742a",
    ),
    "e2e9/t2.uma.gas.plan.yaml": (
        "8f1a15974d5b036970cbe6a5250f8962eebaaf34d5aed4100bce2acbf46bcaa8",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "98566f3aa98f86359294af7d6a70aad08aeb8a0fb1906fcd3cbe9d320ceda5f2",
    ),
    "e2e9/t2.uma.plan.yaml": (
        "a89813ff48012fc16caead8f2b1a2aa9cd626d706ad0f85d6af69ee380e6620c",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "7cd5d5c74d5de42613c2714ea21a95f2b44489fd201fdfdef528f8420a8b9b7a",
    ),
    "e2e9/t3.gfn2.plan.yaml": (
        "6fce7041a22108c7d95258de00903bc1c2c5aa53a03f6213e6493f47e5e883f9",
        "e4e78d812fa59c90881d0d45d49c21f5e159da47dce84f58676302be29ebca03",
        "41e8875c43f96568d1d49baa2f5b425cbad40b1eb527ee2419d643e2c467a791",
    ),
    "e2e9/t3.uma.plan.yaml": (
        "b77a64ccba84e94928e89ab351fba2219194b408a76c6e43e52c2f52c50e8bcb",
        "e4e78d812fa59c90881d0d45d49c21f5e159da47dce84f58676302be29ebca03",
        "16ad086478ac284289e31d17f27eeda829b1c00777db7831faf64986c0341766",
    ),
    "e2e9/t5.crest.uma.plan.yaml": (
        "42ddb89dc56ab8707630dfd9ccf324fcdf99e492137937bfe41fc1f92af2b682",
        "6732f148c45d866b4c15d5e8e338a427d6ca381d9be5ba2823623f59b1f4cc37",
        "325b90f10e710ea49091ed785f399d15c576473b873abf54b8944ed0aa991bcf",
    ),
    "e2e9/t5.gfn2.plan.yaml": (
        "63b180111701e52f677c8b0677de2d0fbe6400f80ccb539a593f3e97735777e9",
        "6732f148c45d866b4c15d5e8e338a427d6ca381d9be5ba2823623f59b1f4cc37",
        "137eb1de5467f3cc391982bcc08e2cc86bdae8e720b40d003657e6616ab9d8dc",
    ),
    "e2e9/t5.uma.plan.yaml": (
        "a1e4980e29c9482e91ed1c827954b08512d1f90c1f900e6e298a037531ad159e",
        "6732f148c45d866b4c15d5e8e338a427d6ca381d9be5ba2823623f59b1f4cc37",
        "325b90f10e710ea49091ed785f399d15c576473b873abf54b8944ed0aa991bcf",
    ),
    "openconf_cu/cu_min.uma.plan.yaml": (
        "2fa6d9756daebf0b76ef5d84402c7f58d82bc6eee8a33db12d1da3f8510ace84",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "a8e72c4e0dbe994dbb20f794476f59576ac98db450e207cf60014565291b3f8b",
    ),
    "openconf_cu/cu_ts.crest.uma.plan.yaml": (
        "4f5c7cc77cd6cf9c42eb5454902b1d8dd09dabad9a13e03f2064f866d7d82889",
        "fd1531d8c6c123bcd81bdf1e46a1d35a4f47c0f503699de60201d22e5b25f251",
        "2b786d35caade5a478ed817ba5dfc13dbe96456572cc38f552066d1bac04d61b",
    ),
    "openconf_cu/cu_ts.gfn2.plan.yaml": (
        "9e5201a5697312d48d003f0181af56c17bd63bfad7c08060d225c77ba05746fb",
        "fd1531d8c6c123bcd81bdf1e46a1d35a4f47c0f503699de60201d22e5b25f251",
        "f7d5f3d6fc677fdd75fe345954fd278adffcc5358d43537edf28c9754447f153",
    ),
    "openconf_cu/cu_ts.uma.plan.yaml": (
        "90177e5a51867941951f79a8e6a950cc0737a13cc1d237b1a688630eba69f0dd",
        "fd1531d8c6c123bcd81bdf1e46a1d35a4f47c0f503699de60201d22e5b25f251",
        "2b786d35caade5a478ed817ba5dfc13dbe96456572cc38f552066d1bac04d61b",
    ),
}
"""Per plan: ``plan_sha256``, the digest of its frozen atoms, the digest of its keys."""

CPA_PINS = {
    "cases/cpa-aza-cope-falcone2021/plans/gfn2.plan.yaml": (
        "51a7f9580114201845be2b76a4459380ad6542a3f28836ac46433808699818fe",
        "fa2b2a29c47cc3b569be479d8a3ff28ffcbac07995059a2d2d03a9ef1fdeaefa",
        "5d3960cedd5046640c15b919b9fd73f33cc461f2465b9dfbe5599237fa62154b",
    ),
    "cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml": (
        "0b1693ce6aced9672e004187646a589b14a99fad06c2512a9e7c208a9cf8679c",
        "fa2b2a29c47cc3b569be479d8a3ff28ffcbac07995059a2d2d03a9ef1fdeaefa",
        "804f8b7c628d4c4e678e63f12e3cddc86954c7a0637a0196d25dd8e437d0b9de",
    ),
    "cases/cpa-aza-cope-falcone2021/plans/uma.plan.yaml": (
        "71572a881a03935a6aeba44425c14d6706479a8405fab4258b19e6058ccd000c",
        "fa2b2a29c47cc3b569be479d8a3ff28ffcbac07995059a2d2d03a9ef1fdeaefa",
        "fde9307029ec4c09539dbaccb6c865fca49d1e45234f26799540624f85197cbe",
    ),
}
"""The CPA plans' rows, bound only with the supporting information.

v0.10.7 slice 02 took the CPA structures out of the repository; the digests did not move.
"""

IR_PLAN = "cases/ir-ps-hydrogenation-faiges2021/plans/uma.plan.yaml"
IR_PINS = (
    "1278623458e61801dccb8ccd6dd78585e8eee0659ca0482d47030fd0369b8851",
    "4452d4c84eef86518ad8728fc3c03e4e2f1becd619eda436fcc8cc828fb395d1",
    "73a09e2050fcdefe9762c9147904973c977b2421db1cd6b0bf826ded7c4bfac1",
)
"""The Ir plan's row, bound only with the supporting information.

Moved by v0.10.6 slice 06: the plan got its fourth TS, L1_R, so all three digests changed.
"""

NOT_BOUND = [
    *(
        f"cases/nhc-michael-wang2020/plans/{n}.plan.yaml"
        for n in ("gfn2", "uma.ens", "uma.gate", "uma")
    ),
    IR_PLAN,
    *CPA_PINS,
]
"""These plans need supporting information, which is not in the repository."""


def _key(state: MolecularState, stage: Any) -> str:
    identity = EngineIdentity(name=stage.engine, version="fixed")
    return build_stage_key(state, stage, identity).key


def _plan_table(path: Path) -> dict[str, Any]:
    plan = load_run_plan(path)
    bound = bind_plan(plan)
    scheduler = _Scheduler.__new__(_Scheduler)
    scheduler.plan = plan
    frozen: dict[str, list[int]] = {}
    keys: dict[str, str] = {}
    for level_id, level in bound.levels.items():
        engine = SimpleNamespace(stage=level.engine_stage)
        minimizer = _minimizer(level)
        species_recipe = scheduler.species_recipe(level, minimizer)
        for item in (s for items in bound.species.values() for s in items):
            state = item.spec.seed_geometries[0] if item.spec.seed_geometries else H2
            runner = SimpleNamespace(recipe=species_recipe, engine=engine)
            name = f"{level_id}/{item.node_id}/{item.template_id}/{item.component_index}"
            keys[f"{name}/geometry_opt"] = _key(state, _Runner.opt_stage(runner))  # type: ignore[arg-type]
        for node_id, ts in bound.ts.items():
            for template in ts.templates:
                name = f"{node_id}/{template.template_id}"
                frozen[name] = list(template.frozen_indices)
                recipe = scheduler.template_recipe(level, node_id, template)
                pre = SimpleNamespace(
                    optimizer=minimizer, engine=engine, core=sorted(template.frozen_indices)
                )
                run = SimpleNamespace(
                    recipe=recipe,
                    engine=engine,
                    pairs=sorted(tuple(sorted(p)) for p in template.spec.forming_bonds),
                    breaking=sorted(tuple(sorted(p)) for p in template.spec.breaking_bonds),
                )
                start = template.spec.start
                stages = {
                    "constrained_preopt": _PreRelax.stage(pre),  # type: ignore[arg-type]
                    "ts_opt": _TSRun.ts_stage(run),  # type: ignore[arg-type]
                    "frequency": _with_kind(engine.stage, "frequency", engine.stage.options),
                }
                for kind, stage in stages.items():
                    keys[f"{level_id}/{name}/{kind}"] = _key(start, stage)
    encoded = json.dumps(keys, sort_keys=True).encode()
    return {
        "plan_sha256": plan_digest(plan),
        "frozen": frozen,
        "n_keys": len(keys),
        "keys_sha256": hashlib.sha256(encoded).hexdigest(),
    }


def shipped_table() -> tuple[dict[str, Any], dict[str, str]]:
    """Return (table of every plan that binds, error type of every plan that does not)."""
    bound: dict[str, Any] = {}
    unbound: dict[str, str] = {}
    for path in sorted(DATA.rglob("*.plan.yaml")):
        name = path.relative_to(DATA).as_posix()
        try:
            bound[name] = _plan_table(path)
        except (ValueError, OSError) as exc:
            unbound[name] = type(exc).__name__
    return bound, unbound


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def test_shipped_plans_keep_their_frozen_atoms_and_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every shipped plan that binds keeps its digest, frozen atoms and pre-engine stage keys."""
    monkeypatch.delenv("ETA_RXNCAT_SI_DIR", raising=False)  # the pins are the in-repository set
    bound, unbound = shipped_table()
    assert sorted(unbound) == sorted(NOT_BOUND)
    found = {
        name: (row["plan_sha256"], _digest(row["frozen"]), row["keys_sha256"])
        for name, row in bound.items()
    }
    assert found == PINS


@requires_ir
def test_the_ir_plan_keeps_its_frozen_atoms_and_keys() -> None:
    """The Ir plan, with the user's SI files: the pinned digests."""
    row = _plan_table(DATA / IR_PLAN)
    assert (row["plan_sha256"], _digest(row["frozen"]), row["keys_sha256"]) == IR_PINS


@requires_cpa
@pytest.mark.parametrize("name", sorted(CPA_PINS))
def test_a_cpa_plan_keeps_its_frozen_atoms_and_keys(name: str) -> None:
    """A CPA plan, with the user's SI files: the pinned digests."""
    row = _plan_table(DATA / name)
    found = (row["plan_sha256"], _digest(row["frozen"]), row["keys_sha256"])
    assert found == CPA_PINS[name]


def test_no_plan_left_unbound_declares_breaking_bonds() -> None:
    """The plans no test can cover declare none, so the rule cannot reach them."""
    # the Ir and CPA plans have their own tests
    for name in sorted(set(NOT_BOUND) - {IR_PLAN} - set(CPA_PINS)):
        assert "breaking_bonds" not in (DATA / name).read_text(encoding="utf-8")
