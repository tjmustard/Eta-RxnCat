"""RunData and the bundle carry a relabelled acceptance (v0.10.0, slice 08).

The run is the scheduler's on the toy graph and fake engine; the relabel is written onto its
seed check, as ``test_h_relabel`` shows the ensemble records it.
"""

import json
import sys
from pathlib import Path

ORCHESTRATOR = Path(__file__).parents[1] / "orchestrator"
sys.path.insert(0, str(ORCHESTRATOR))

from test_scheduler import (  # noqa: E402
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

from eta_rxncat.core import SchedulerRun  # noqa: E402
from eta_rxncat.review import (  # noqa: E402
    RunData,
    canonical_run_data_json,
    export_scheduler_run,
    read_run_data,
    write_review_bundle,
)
from eta_rxncat.store import ArtifactStore  # noqa: E402

PAIRS = [(0, 1), (1, 0)]


def relabelled_record(record: SchedulerRun) -> SchedulerRun:
    """``record`` with every TS unit's seed accepted by relabelling."""
    units = [
        u
        if u.ensemble is None
        else u.model_copy(
            update={
                "ensemble": u.ensemble.model_copy(
                    update={"seed_identity_rule": "h_relabel", "seed_h_relabel": PAIRS}
                )
            }
        )
        for u in record.ts_units
    ]
    return record.model_copy(update={"ts_units": units})


def export(path: Path) -> tuple[RunData, RunData]:
    """The run exported as it was and with the relabel written on its seeds."""
    plan = toy_plan()
    record = run(plan, path)
    with ArtifactStore(path) as store:
        return (
            export_scheduler_run(record, plan, store),
            export_scheduler_run(relabelled_record(record), plan, store),
        )


def test_the_disposition_carries_the_pairs_and_omits_them_otherwise(tmp_path: Path) -> None:
    """The seed's pairs are on its disposition; a document without a relabel names no key."""
    plain, data = export(tmp_path / "s.sqlite")
    assert b"accepted_h_relabel" not in canonical_run_data_json(plain)
    seeds = [d for c in data.candidates for d in c.sample_dispositions if d.sample_index == 0]
    assert seeds and all(d.accepted_h_relabel == PAIRS for d in seeds)
    document = canonical_run_data_json(data)
    assert canonical_run_data_json(read_run_data(document)) == document
    excerpt = [
        d
        for c in json.loads(document)["candidates"]
        for d in c["sample_dispositions"]
        if "accepted_h_relabel" in d
    ]
    assert excerpt[0]["accepted_h_relabel"] == [[0, 1], [1, 0]]
    print(json.dumps(excerpt[0] | {"identity": "..."}, sort_keys=True))


def test_the_bundle_shows_the_identity_only_when_a_sample_was_relabelled(tmp_path: Path) -> None:
    """The identity column and label appear only for a relabelled acceptance."""
    plain, data = export(tmp_path / "s.sqlite")
    before = (write_review_bundle(plain, tmp_path / "a") / "index.html").read_text("utf-8")
    after = (write_review_bundle(data, tmp_path / "b") / "index.html").read_text("utf-8")
    head = before.split("<script")[0]
    assert "H relabel (" not in head and "TS identity" not in before
    assert "<th>TS identity</th>" in after and "sample 0: H relabel (" in after
