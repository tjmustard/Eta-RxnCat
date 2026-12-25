"""The 97 old fixtures that left in v0.10.7 (slices 06, 07 and 08), by release (the withdrawn originals).

Each held geometry from Liu 2013 or Cheong 2004. Its numbers stay in ``<name>.numbers.json``
(``old_numbers.py``); the original does not come back. The sha256 is the file's at the commit
before the removal (``2ba0d40``; for ``v0.7.0/v070_enum_ethyl_endo_xtb.runrecord.json``, the one
slice 06 kept as an input and slice 07 removed, ``f9862dc``; for ``v0.4.0/m1_relaxed.xtb.json``
and ``m1_relaxed.uma.json``, the two slice 06 kept as inputs and slice 08 removed, ``88863d7``).
Each sha256 equals the ``original_sha256`` of the file's numbers file.

A record script refuses an original that is back (``refuse_returned``), as v0.10.6's slice 10
did for Paton's files: a returning original must not verify through its numbers file.
"""

# ruff: noqa: E501  (a table of names and sha256s)
import hashlib
from pathlib import Path

REMOVED: dict[str, dict[str, str]] = {
    "v0.3.0": {
        "e2e5_t1.uma.json": "2687fb17dfd0927192a8c86320c7438d780129784baf0cfb5f7522c80afe4b6a",
        "e2e5_t1.xtb.json": "972d7b6ee3ff4462ec4a0cda1b25cf85a1fe6cce75f049b92a2bc42fae2bb7b9",
        "e2e5_t2.uma.json": "74d689f65f628fc421a7a847b8a6886409e1ac4320e554f69a99d0db58375126",
        "e2e5_t2.xtb.json": "4598ff660c7b75a682f952d004b1e3a90ae5b3d7930debc36127feaac16b4fa1",
    },
    "v0.4.0": {
        "m1_graft.json": "2e01ebf600eadabad47c9b66ffe368c756506fdcad3da3cd65df5bb5af117031",
        "m1_relaxed.uma.json": "ff3eb5b5ba61ef538c5d9681af619b7ee6f746d47f71bea0de42b140f417ccab",
        "m1_relaxed.xtb.json": "b3ed5680612ac0d8fb4157312ec257bfb1ac1d854d8b6889306958d9756adf73",
    },
    "v0.5.0": {
        "t3_ts1a_n.uma.json": "00ed79b684cf016b949c426b632f72fea467090c0875527a0c12983cd339237e",
        "t3_ts1a_n.xtb.json": "66ce057e26a6e0299c2717ba363395a4c58cdb866648f242bbbc9beaf6415691",
        "t3_ts1b_n.uma.json": "dfd0657cc94c12d63c6dc2140a183d4767f42c56ed9fdc8e82cc2d2c9e2d8f24",
        "t3_ts1b_n.xtb.json": "80845cf09a1b122b22502a0072c525efcceda0bd37b18d70546e4adbf03d0add",
        "t3_ts3a.uma.json": "418a504e47eda5a8bc81a1fd6f4005024fd42a49ae888692e63e3b1f8b8e77d1",
        "t3_ts3a.xtb.json": "0028815f265e2fca680cc46c4c4b41a50d82e268737612b9e23265abee11fc8c",
        "t3_ts4a.uma.json": "50bd7126d6d57cba501a8611a545efba1ef90193fc37338f5466d4c40b30ab94",
        "t3_ts4a.xtb.json": "5697b52a2394e9097241fd50642685e5a6d39240e371cf042ebc7504e6aaab6f",
    },
    "v0.6.0": {
        "t4_mapped.uma.json": "b5aefb47e6f49cc87a7ae88583a3acd676193ccd7062308809ce914eaeff65b9",
        "t4_mapped.xtb.json": "6fe221444682cda3eddcaea9173fff5b93639d2ec763453d924fa46af7776ed1",
        "t4_unmapped.uma.json": "485cb6124e10c77b66945b529ed8e373fa46544cf4132f60b85216eb8412231d",
        "t4_unmapped.xtb.json": "ec7fdade2a58b3b2312946000090fe3d7f5c92801dbfebd33d75676af19c7f35",
    },
    "v0.7.0": {
        "v070_enum_ethyl_endo_uma.runrecord.json": "701a5131f908eff6381c00c2900ca10bedde07a53c45e160d4a90ef238598d3b",
        "v070_enum_ethyl_endo_xtb.runrecord.json": "cfc1b9a617b0c1cd96db8f0beade6d964ee0e6bb20786a24771498ef3991fcf6",
        "v070_enum_ethyl_exo_uma.runrecord.json": "1c16333907053f5641413cd6f81633b116a5751b6e9fd0c14e74a60123a47fe0",
        "v070_enum_ethyl_exo_xtb.runrecord.json": "f85b0cd95453961f6187b8e85f0851c293808a8c90cdaac3a62cc8ea55aec655",
        "v070_enum_ethyl_selectivity_uma.runrecord.json": "dc0715dafe2020230ba9f0490d559c9e1565eb607996fd331ad0a12272073f4a",
        "v070_enum_ethyl_selectivity_xtb.runrecord.json": "601c82a0bd0911bce87320eb647b769e0e6482f2ad954bc97030d188f9081be8",
        "v070_enum_npropyl_endo_uma.runrecord.json": "b8ddd45121a92203db9c692789f5c7712c4e3aa6ff5ad99758ed93e6f6ee87cd",
        "v070_enum_npropyl_endo_xtb.runrecord.json": "cd9d28de07012fc09bcdaeb2c25cadf8ad2e027fe045ac134c7f08e80c933976",
        "v070_enum_npropyl_exo_uma.runrecord.json": "e9a9da9ce6d41575c0f39b2d58450b8d04c6eb1ace39b3a6783155671d6d5596",
        "v070_enum_npropyl_exo_xtb.runrecord.json": "999007b6b6d37ac2d0f661295af5034cfe8521f57a5ee2c350352d19d6fa2511",
        "v070_enum_npropyl_selectivity_uma.runrecord.json": "1a30e1d7df87bf8715ddc314ba752dd928ba9a12c20f211ce39fd311a0631007",
        "v070_enum_npropyl_selectivity_xtb.runrecord.json": "188bd72c6596559255a8b30109b5cead38c5e2846107a2624e98e6c7ace51164",
        "v070_fallback_graft_time_xtb.runrecord.json": "287fe19517d7e72c696aabc1a67e5183a2bfa4618e59f5db0b26676e631cad03",
        "v070_fallback_run_time_uma.runrecord.json": "8302a9020d7c8becbe16907408ce6fa4d8446f0774a3b1f1e6079f009794ebeb",
        "v070_fallback_run_time_xtb.runrecord.json": "cefd994967e88fe985a445a629fb518cd2778d03adbeabd249ba6eb14b514ba4",
    },
    "v0.8.0": {
        "dft_ts1a_n/plan.json": "78af1daad63ebc1afd7fa5db1639413c5c57df5d13d2f2ce373dbaa9bca89404",
        "dft_ts1a_n/report.json": "323767e5d0edfba89588be8702e20c90c6ee187b84da398b6357fc42e2c2c492",
        "dft_ts1a_n/run_data.json": "e2ed59ef8862ac06318ba148d64cf45a9f1784d43912ad253da3318449e44c32",
        "dft_ts1a_n/ts1a_n.m062x.xyz": "b79189420619a1b8f31bf59fbe555965edfe81f1b373eb390d2fab4274a55be4",
        "hf13_01.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_01.uma/run_data.json": "7ba677eac460c21e57a64ca714c2ec63460185d7a2c0336af8923170f5020fea",
        "hf13_01.uma/worker_turns.json": "9c40ee07131da952ef49526342d6f2d4afd4c37707a2e7e6c3a25b247c5c7fda",
        "hf13_02.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_02.uma/run_data.json": "d94ede660cef3456d3b9452afeba574bf88fdffdee1cc2358a4d5f9db1816f22",
        "hf13_03.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_03.uma/run_data.json": "df0bd6661fc11afda36b9c74a0a9da653922ab376d3dc185841aa185ff098f66",
        "hf13_04.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_04.uma/run_data.json": "9dac0186f6edd88537281fd7b046a7d348b998ce8d7c15ce2c48c08a17be5f79",
        "hf13_05.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_05.uma/run_data.json": "9fe183bd5d0593f5480145fa3c95c16fe176cd7825690c2f1ede859389097fa6",
        "hf13_06.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_06.uma/run_data.json": "bff9b685b08106f5832e8a4b2d9b225531feee1b595007dde1534bda3b9dd59d",
        "hf13_07.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_07.uma/run_data.json": "6379f393fcd6c8cb5f31c16f8a4675be24b420ca365ff01c6b7769a18c2e6928",
        "hf13_08.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_08.uma/run_data.json": "45cbd77ddb14967aab9629043c90d169fba4f1b14df90ac951c17c2143dcbe8f",
        "hf13_09.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_09.uma/run_data.json": "3bfe17f843a0d553393b8403a57f04ba20b7d64107b63fe98e0d58ff732eab64",
        "hf13_10.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_10.uma/run_data.json": "863dd68c77bdb16de5022e64d6d08dcee016f7130feb0acb6bd979c55049e4f7",
        "hf13_10.uma/worker_turns.json": "6ca34567b427450be8b1c3a502e04fa5e918da7f24dcd2207ea9dbfffbfee42c",
        "hf13_11.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_11.uma/run_data.json": "83954089aa505c041d1e816ec225aa39899c9a96cb1593a2e57f528243509a11",
        "hf13_12.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_12.uma/run_data.json": "00c5cfe60c0d85c540558962eb0f532087f87478eea8951c307214fac854155e",
        "hf13_13.uma/plan.json": "c1a8ceed856a59affa1dba9d10dcacaf8ae96c225e7a4b8b1d89b6aadebc7731",
        "hf13_13.uma/run_data.json": "e25ec443a0db90e5c5401e1bf1b7112648c2483effe2ed138f0d00f0a53d1757",
        "kill_resume_mid_job.xtb/run_data.json": "92724347f15ae61feaae5b707012bf49cc6dd641e9ea294b691023a40e50218f",
        "t4_pruned.uma/plan.json": "65f778f2a81f59dc458518a77a111d46116cc8f11cbbab7cbb6b38f86584e76a",
        "t4_pruned.uma/run_data.json": "cbc74dad737882f163bc33801260f4deb7a611bc6ebc60451de2aca8995cb50c",
        "t4_pruned.xtb/plan.json": "79e574beaad64603f3f9462eb4ff3e312bbd4f15c5a36041bd9a02b25ecd80bb",
        "t4_pruned.xtb/run_data.json": "c2676ba088b6be9717c9e32871f0004d6d1fa0a42ed0cbee161ddc7bf37a6816",
        "t4_unmapped.uma/plan.json": "f4a446926deca5e2207b6bef14ddafbf2695a20266e5686321f87be3a054fa7b",
        "t4_unmapped.uma/run_data.json": "720a8896728f943417dab438bb16fcccb2a399ed4bba9abf31fb0ef0fdf0bce3",
        "t4_unmapped.xtb/plan.json": "f2408075bd2204498ff946bd2be4275512fe8a39f433671ea6a37707e05bc391",
        "t4_unmapped.xtb/run_data.json": "7da4acb1781bd65fb563078059151d1564e906265c86d45baa6116d4b9a524e9",
    },
    "v0.9.0": {
        "t1.gfn2/plan.json": "6ab60da7434cf52bdc08431109ee2fafbd83d159a8e31d5afdbcad97ef0c548a",
        "t1.gfn2/runs/main/plan.json": "6ab60da7434cf52bdc08431109ee2fafbd83d159a8e31d5afdbcad97ef0c548a",
        "t1.uma/plan.json": "3ab318dcf43663af0bdb459654451ceca1cc8b91ff7d59e41728ff9752e1cbe0",
        "t1.uma/runs/main/plan.json": "3ab318dcf43663af0bdb459654451ceca1cc8b91ff7d59e41728ff9752e1cbe0",
        "t2.gfn2/plan.json": "53c0449d99a0be5b4aac20227e8ef3975119abe88ed347e4832cffbafd84963b",
        "t2.gfn2/runs/gas/plan.json": "f28ba0b62d463d6f91f7e2dd1fb61cc62fdb2c651f0dce86cb1957eaa7cce408",
        "t2.gfn2/runs/main/plan.json": "53c0449d99a0be5b4aac20227e8ef3975119abe88ed347e4832cffbafd84963b",
        "t2.uma/plan.json": "5c78a04fdc56a4137fcfcaa3775a550e94b6bc6e9bf39f7016a1b1b0bd1db4f4",
        "t2.uma/runs/gas/plan.json": "e7e6abbe2cbc5062ef7b3cb6cd2358d9ebddadfccf8784167a6a0f45ba2d9750",
        "t2.uma/runs/main/plan.json": "5c78a04fdc56a4137fcfcaa3775a550e94b6bc6e9bf39f7016a1b1b0bd1db4f4",
        "t3.gfn2/plan.json": "8c43918f4aa922be5c362d45d601cbd14093917c8ae03e3801937b9c08686120",
        "t3.gfn2/runs/main/plan.json": "8c43918f4aa922be5c362d45d601cbd14093917c8ae03e3801937b9c08686120",
        "t3.uma/plan.json": "31d5ccdcf066024baff5d7633ee2ff62be60e0a1950bb2f61c2502aeb531a049",
        "t3.uma/runs/main/plan.json": "31d5ccdcf066024baff5d7633ee2ff62be60e0a1950bb2f61c2502aeb531a049",
        "t4.gfn2/exo_start.json": "9a31abad6d955109ed93ae24f14cf5e967ec3c478df6b55a9ea3c6096db86f89",
        "t4.gfn2/plan.json": "f2408075bd2204498ff946bd2be4275512fe8a39f433671ea6a37707e05bc391",
        "t4.gfn2/runs/pruned/plan.json": "79e574beaad64603f3f9462eb4ff3e312bbd4f15c5a36041bd9a02b25ecd80bb",
        "t4.gfn2/runs/unmapped/plan.json": "f2408075bd2204498ff946bd2be4275512fe8a39f433671ea6a37707e05bc391",
        "t4.uma/exo_start.json": "1a9a46091eb269ec6b82bb9775fe94e1901a25b539cec2ab10d46aaef9bc649b",
        "t4.uma/plan.json": "f4a446926deca5e2207b6bef14ddafbf2695a20266e5686321f87be3a054fa7b",
        "t4.uma/runs/pruned/plan.json": "5402730decc15bfcb5bcb327c3c9da208706f58d9fcb229b10167d5c83cad066",
        "t4.uma/runs/unmapped/plan.json": "f4a446926deca5e2207b6bef14ddafbf2695a20266e5686321f87be3a054fa7b",
    },
}
"""Release -> {name under ``tests/fixtures/<release>/``: sha256 of the removed file}."""


def returned(fixtures: Path, release: str | None = None) -> list[str]:
    """The removed originals that are back under ``fixtures``: a file with the recorded sha256.

    Bytes decide, not the name: a record script's tests write stand-in files under the same names.
    """
    found = []
    for rel, names in REMOVED.items():
        if release is not None and rel != release:
            continue
        for name, sha in names.items():
            path = fixtures / rel / name
            if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == sha:
                found.append(f"{rel}/{name}")
    return sorted(found)


def refuse_returned(directory: Path, release: str) -> None:
    """Raise when a removed original of ``release`` is back in ``directory`` (a release folder)."""
    back = [
        name
        for name, sha in REMOVED.get(release, {}).items()
        if (directory / name).is_file()
        and hashlib.sha256((directory / name).read_bytes()).hexdigest() == sha
    ]
    if back:
        raise ValueError(f"withdrawn original is back in {release}: {sorted(back)}")
