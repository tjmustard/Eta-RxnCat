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
        "ac534e5893f5c53dcede94f39b6d6a1aa28b022b8f6f012dcae05ff12f4c123e",
        "10e72107b2eb99e12aea7c9aa7a536bf011793f598b492f1c9cafa2f56f6a2e9",
        "cfcb612d163ccfa9a4f5bbc80c1fc62acf2b43bc4ece161d35d7c51f9b7f85c9",
    ),
    "e2e8/t3_ts1a_n_dft.plan.yaml": (
        "78af1daad63ebc1afd7fa5db1639413c5c57df5d13d2f2ce373dbaa9bca89404",
        "a9ba9109726f9740c5902cdb41228d8e113191670feb17d1976acea14baa371b",
        "d0aae92d059a4edd634bc1fb81f9d696de7569249ea891458a31c2973a230a92",
    ),
    "e2e8/t4_endo_exo_unmapped.gfn2.plan.yaml": (
        "f2408075bd2204498ff946bd2be4275512fe8a39f433671ea6a37707e05bc391",
        "d76316bf39b0d949bc2f6f41deb2c92b50294ac4a8b044f42f140e1fa1108ea9",
        "4181cb0d825370d5aa0de4d3e53a6799e0eaff17f90c5dd41c5bc358842280a8",
    ),
    "e2e8/t4_endo_exo_unmapped.uma.plan.yaml": (
        "f4a446926deca5e2207b6bef14ddafbf2695a20266e5686321f87be3a054fa7b",
        "d76316bf39b0d949bc2f6f41deb2c92b50294ac4a8b044f42f140e1fa1108ea9",
        "a8d1787a16f05585156f565827acfb3f979b9ad370b80a47ac0b5dc476a5ec3c",
    ),
    "e2e8/t4_mapped_selectivity_pruned.gfn2.plan.yaml": (
        "f5c56caf38946dcddceac1b58ff1a5e3ca1192460043439a5353fbb0efa01af9",
        "42e155ba3e58fe3d3a1617c4b017715be111df0ae8555ed2b537ef8a2b7b462b",
        "3738be46e49111ba6ce4cd26a293026bb03ba9c79c2995f982a660f8512b843f",
    ),
    "e2e8/t4_mapped_selectivity_pruned.uma.plan.yaml": (
        "31f88e7fd6be1263ccad73e28fb00105e050154fa1c13b1203c1e016f55d0fc0",
        "42e155ba3e58fe3d3a1617c4b017715be111df0ae8555ed2b537ef8a2b7b462b",
        "d6cd7d5c62a9b3b07ae62405e463e993d74762c7ccfe163464f5ee7a4867f47c",
    ),
    "e2e9/t1.gfn2.plan.yaml": (
        "6ab60da7434cf52bdc08431109ee2fafbd83d159a8e31d5afdbcad97ef0c548a",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "5181b6c68978bad429b741ec6dfaf03d801ebd11d6d7a3b4aacfa096d62abfbe",
    ),
    "e2e9/t1.uma.plan.yaml": (
        "3ab318dcf43663af0bdb459654451ceca1cc8b91ff7d59e41728ff9752e1cbe0",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "8d451cd2f42656b3c62e95052e143c86a2337f7c73417c7149b75a67d2e49627",
    ),
    "e2e9/t2.gfn2.gas.plan.yaml": (
        "f28ba0b62d463d6f91f7e2dd1fb61cc62fdb2c651f0dce86cb1957eaa7cce408",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "d422f6e22987a8d7e5298c785e150009412462bf67e0077a8274ac9ea452e4cb",
    ),
    "e2e9/t2.gfn2.plan.yaml": (
        "53c0449d99a0be5b4aac20227e8ef3975119abe88ed347e4832cffbafd84963b",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "51d4503c9d15490d9b199ecd4bf27ebd5f6ca6aa713c736956352412954ccbe1",
    ),
    "e2e9/t2.uma.gas.plan.yaml": (
        "e7e6abbe2cbc5062ef7b3cb6cd2358d9ebddadfccf8784167a6a0f45ba2d9750",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "e9caf9b802897b54a2245157c245fb61af2b2bebc55e982ee3e7dcfc25ff078d",
    ),
    "e2e9/t2.uma.plan.yaml": (
        "5c78a04fdc56a4137fcfcaa3775a550e94b6bc6e9bf39f7016a1b1b0bd1db4f4",
        "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "025bb134e06f37ea957d64743bd099db90bbde1991a40917ea25f75af63a0060",
    ),
    "e2e9/t3.gfn2.plan.yaml": (
        "8c43918f4aa922be5c362d45d601cbd14093917c8ae03e3801937b9c08686120",
        "e4e78d812fa59c90881d0d45d49c21f5e159da47dce84f58676302be29ebca03",
        "dd1c75d35aa1830dde177f29d0a748e3594c01a9523b00fdc586c702ae169e93",
    ),
    "e2e9/t3.uma.plan.yaml": (
        "31d5ccdcf066024baff5d7633ee2ff62be60e0a1950bb2f61c2502aeb531a049",
        "e4e78d812fa59c90881d0d45d49c21f5e159da47dce84f58676302be29ebca03",
        "ae16114db20ad6cf974f9f77c85ad280286e0252ae0dda10fec6fb97200af511",
    ),
    "e2e9/t5.crest.uma.plan.yaml": (
        "0c6e30fae99e92eea5decc368056e7cdf17e4432f809d0e4813da7b3c18adc57",
        "6732f148c45d866b4c15d5e8e338a427d6ca381d9be5ba2823623f59b1f4cc37",
        "2f861abf25b392f42e15cc600e3c0f1bf5e7c6cd68792c5c7c07478fa03fade6",
    ),
    "e2e9/t5.gfn2.plan.yaml": (
        "482978951c21f665d50dc246c1db38483b62df8e8364f98acb59f1c348d2007f",
        "6732f148c45d866b4c15d5e8e338a427d6ca381d9be5ba2823623f59b1f4cc37",
        "9b1cf6feb3538620379f7417f6faf547ffc3a215b82195652342b6bc4282e969",
    ),
    "e2e9/t5.uma.plan.yaml": (
        "64d7c0ec37288d3b7cb3421d96c27db91422c0e4bf1b25be73108a06aed9f17b",
        "6732f148c45d866b4c15d5e8e338a427d6ca381d9be5ba2823623f59b1f4cc37",
        "2f861abf25b392f42e15cc600e3c0f1bf5e7c6cd68792c5c7c07478fa03fade6",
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
