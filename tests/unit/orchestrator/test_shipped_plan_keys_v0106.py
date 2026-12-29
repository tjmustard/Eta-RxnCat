"""No shipped plan's digest, frozen atoms or stage key moves (v0.10.6 slice 01, ADR-0107).

``shipped_table`` reads every plan under ``tests/e2e/data`` that binds. Its keys are the ones the
plan fixes before any engine call: ``geometry_opt`` of every species, and ``constrained_preopt``,
``ts_opt`` and ``frequency`` of every TS template, at every level. Each engine has one fixed
identity (no engine is built); stages, option resolution, the per-template recipe and the optimizer
identities are the real ones. The pins were computed at 06fb5cd, before the slice's source edits;
slice 03 added the Ir case's row and moved none. Slice 07 took the Ir structures out of the
repository, so that row has its own test, with the same three digests. Slice 14 (ADR-0114) moved
one pin: the third digest of the DFT plan, because its ``ts_opt`` is now keyed with the noise-aware
accept test (two ``stage_key_options`` entries). The plan digest, the frozen atoms and every other
plan's keys are unchanged.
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
        "a1e8fa026380e4c37658c9b42831afc550b89262dbf827f7fd6edf3668c56f40",
        "10e72107b2eb99e12aea7c9aa7a536bf011793f598b492f1c9cafa2f56f6a2e9",
        "bb1e58b0dada9bddb1754fab4cf05c70a5e14acb27427f3d0684f9f71048f232",
    ),
    "e2e8/t3_ts1a_n_dft.plan.yaml": (
        "bdb6f4cae6e49986049da87225dec6b9e32b0043addf53dd766a92a18b5e4afa",
        "a9ba9109726f9740c5902cdb41228d8e113191670feb17d1976acea14baa371b",
        "e22b25718371936c9b27f4ebdd1c4bc182b4d834592cb8d77319ad583d849a45",
    ),
    "e2e8/t4_endo_exo_unmapped.gfn2.plan.yaml": (
        "338d39f7b126eaa345bdbaae2d8404a6dce2289da416e2e55075e4022f0be85d",
        "d76316bf39b0d949bc2f6f41deb2c92b50294ac4a8b044f42f140e1fa1108ea9",
        "20c799e3b6b633bb02a530e5c683c2943fa4e4a8596cb4ed2fde2605a01dd8dd",
    ),
    "e2e8/t4_endo_exo_unmapped.uma.plan.yaml": (
        "ef3e79bce39d9445823cf377db641127d9025c50d571f654451fe34c108af652",
        "d76316bf39b0d949bc2f6f41deb2c92b50294ac4a8b044f42f140e1fa1108ea9",
        "b98e07a9ce611926b5ed18907e201d37a970340257eafc6c5adf8b5b1a91483d",
    ),
    "e2e8/t4_mapped_selectivity_pruned.gfn2.plan.yaml": (
        "377caeff9bbbf5f035acea63916ba5812211b21aaf7c83254e83f1a485514f78",
        "42e155ba3e58fe3d3a1617c4b017715be111df0ae8555ed2b537ef8a2b7b462b",
        "0e02e22ab35fc78c1e73e590b49f8c57c907bd521908b09b5562efb42d4989f6",
    ),
    "e2e8/t4_mapped_selectivity_pruned.uma.plan.yaml": (
        "0cade34c5b88ad55a666b8c10f3cd94416dce91f58a4d089a26409ec2d54a813",
        "42e155ba3e58fe3d3a1617c4b017715be111df0ae8555ed2b537ef8a2b7b462b",
        "c534ebd77ea3b954e1e72bca8eea6d9ef9955c2e029166652627ecee17208e55",
    ),
    "e2e9/t1.gfn2.plan.yaml": (
        "ff0d3daef974487acb1dfbcd4273e95a7a0f1dce8821cb3919d748a616fd7b8d",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "f5bc804d15b8b7230ca13f1a08516828eb7da2d54140d86e6649659aed367cab",
    ),
    "e2e9/t1.uma.plan.yaml": (
        "bda98a6fd28d38ff180888530076004c7a1d50d629f8c56549c43943e5971e20",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "21ae196fa3e525505a9c34a2820f6b86ad79e5642be7099cecbc2812890a179b",
    ),
    "e2e9/t2.gfn2.gas.plan.yaml": (
        "6bc5b5c9637229ee8a4943912dec6b83045db08971c77b34e61583c54eb85b50",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "110acf4780c5bfc4b2d19f07027c3ee454b7b2576c02edc43411b64c04d11c8b",
    ),
    "e2e9/t2.gfn2.plan.yaml": (
        "5ae5f80727eddb4a14e7d9a4470df4b828fc197b9d57f966c5111ee927fe1281",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "eb1c925f0fd7c7f7971c977f5e7f40c69746a50e59b4d6b86af6788f550e73bb",
    ),
    "e2e9/t2.uma.gas.plan.yaml": (
        "32ac35fc91c54daf82063b73a0d89b2f115dfa85fb79af3c2bfade820928d123",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "6ea9992a518b7376f3a163d6838c4dcd9e2dc8f43587ff517478b522117f4fab",
    ),
    "e2e9/t2.uma.plan.yaml": (
        "2abc25c9d1b353bf8241e5614c61e2847d74d794b297310a9df13647988f3b71",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "c917b2f09f2de76e3323978adcd2a50bbc45f71c4ee1072ee3c5d0a29ee821eb",
    ),
    "e2e9/t3.gfn2.plan.yaml": (
        "25f96f973907ee56df42225d0d2c46bfa54a8ce080e79e141f550a31b91cb6b5",
        "e4e78d812fa59c90881d0d45d49c21f5e159da47dce84f58676302be29ebca03",
        "a9db3870fb5c4fdf5c83ef23b1e46bb1e63fd1a4bc8548e96a73b808ec52d635",
    ),
    "e2e9/t3.uma.plan.yaml": (
        "91b4f619ed1cc0e94515d9f6895ab65ab8de040187c1381d82ba8795526d0305",
        "e4e78d812fa59c90881d0d45d49c21f5e159da47dce84f58676302be29ebca03",
        "0b7b0d8d7806c40b3e28e9d8f86a67c035602afa66d6922a43f09542ec7c0cd0",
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
