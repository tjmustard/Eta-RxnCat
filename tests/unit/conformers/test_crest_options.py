"""``sampler: crest`` and ``crest_method`` (v0.10.0, slice 10, R24)."""

import pytest
from pydantic import ValidationError

from eta_rxncat.conformers import ts_crest_settings
from eta_rxncat.core import TSEnsembleOptions


def test_crest_is_opt_in_and_gfnff_by_default() -> None:
    """The default sampler stays openconf; crest's default method is GFN-FF."""
    assert TSEnsembleOptions().sampler == "openconf"
    options = TSEnsembleOptions(sampler="crest")
    assert options.crest_method == "gfnff"
    assert ts_crest_settings(options, False) == "gfnff"
    gfn2 = TSEnsembleOptions(sampler="crest", crest_method="gfn2")
    assert ts_crest_settings(gfn2, True) == "gfn2"


def test_crest_keys_are_omitted_at_default() -> None:
    """Only ``sampler`` (and a non-default method) enter a crest dump; it reads back."""
    default = TSEnsembleOptions().model_dump(mode="json")
    crest = TSEnsembleOptions(sampler="crest")
    dumped = crest.model_dump(mode="json")
    assert "crest_method" not in default and "crest_method" not in dumped
    assert set(dumped) - set(default) == {"sampler"}
    assert TSEnsembleOptions.model_validate(dumped) == crest
    other = TSEnsembleOptions(sampler="crest", crest_method="gfn2").model_dump(mode="json")
    assert other["crest_method"] == "gfn2"


@pytest.mark.parametrize(
    "change, code",
    [
        ({"sampler": "etkdg", "openconf_max_out": 3}, "openconf_option_with_etkdg"),
        ({"sampler": "etkdg", "crest_method": "gfnff"}, "crest_option_without_crest"),
        ({"sampler": "openconf", "crest_method": "gfn2"}, "crest_option_without_crest"),
        ({"crest_method": "gfnff"}, "crest_option_without_crest"),
        ({"sampler": "crest", "openconf_max_out": 3}, "openconf_option_with_crest"),
        (
            {"sampler": "crest", "openconf_torsion_supplement": "none"},
            "openconf_option_with_crest",
        ),
    ],
)
def test_each_sampler_refuses_each_foreign_key(change: dict[str, object], code: str) -> None:
    """One code per sampler and foreign key; a key set to its default is still set."""
    with pytest.raises(ValidationError, match=code):
        TSEnsembleOptions.model_validate(change)


def test_a_none_openconf_key_is_not_foreign() -> None:
    """The one rule: set and not ``None``."""
    assert TSEnsembleOptions(sampler="crest", openconf_max_out=None).sampler == "crest"


def test_openconfs_seed_and_pool_checks_do_not_run_under_crest() -> None:
    """``random_seed`` 0 is openconf's problem only."""
    assert TSEnsembleOptions(sampler="crest", random_seed=0).random_seed == 0


@pytest.mark.parametrize("key", ["crest_threads", "crest_timeout_s", "crest_ewin_kcal_mol"])
def test_runtime_knobs_are_not_plan_keys(key: str) -> None:
    """H-3, L-11: threads, timeout and window are not options."""
    with pytest.raises(ValidationError):
        TSEnsembleOptions.model_validate({"sampler": "crest", key: 1})
