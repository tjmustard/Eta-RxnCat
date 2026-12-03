"""Keyed conformer options (mission §5 Contracts; R3, R21; v0.10.0 R4, R5a).

``sampler`` picks the search: openconf (the default) or v0.9.0's two-pass ETKDG. Every key added
in v0.10.0 is omitted from a dump while it holds its default, so a plan or record written before
it keeps its bytes. ``sampler`` itself never enters stage options: the ETKDG path keys exactly
v0.9.0's dict, and the openconf path adds the effective ``openconf_*`` values and openconf's
version. ``seeds_only_bool`` (v0.10.1) runs neither, so it keys the ETKDG dict plus itself,
whatever ``sampler`` says.
"""

from typing import Any, Final, Literal, Self

from openconf import ConformerPreset
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    StrictBool,
    StrictInt,
    model_serializer,
    model_validator,
)

from eta_rxncat.conformers.openconf_sampler import (
    DIENE_V1_SHA256,
    OPENCONF_VERSION,
    OpenconfError,
    OpenconfSettings,
    TorsionSupplement,
)
from eta_rxncat.core.models import PositiveFiniteFloat, ScalarValue

Sampler = Literal["openconf", "etkdg"]
"""The conformer search a plan asks for."""

_ETKDG_STAGE_KEYS: Final = (
    "energy_window_kcal_mol",
    "include_h_in_rmsd",
    "max_automorphisms",
    "n_embed",
    "pre_dedup_rmsd_angstrom",
    "rmsd_dedup_angstrom",
    "seed",
    "torsion_free_pass",
)
"""v0.9.0's stage options, sorted: the whole dict of the ETKDG path."""

_ADDED_KEYS: Final = (
    "sampler",
    "openconf_preset",
    "openconf_max_out",
    "openconf_pool_max",
    "openconf_n_steps",
    "openconf_energy_window_kcal_mol",
    "openconf_torsion_supplement",
)
"""The v0.10.0 keys, each omitted from a dump at its default."""


class ConformerOptions(BaseModel):
    """Every option that changes a conformer result; the runner keys them.

    Attributes:
        n_embed: Embeddings per ETKDG pass.
        seed: Random seed of both ETKDG passes and of openconf (which needs at least 1).
        torsion_free_pass: Run the second pass without experimental torsion preferences (R21).
        pre_dedup_rmsd_angstrom: RMSD (with H) below which a pool member duplicates a kept one.
        rmsd_dedup_angstrom: RMSD below which two optimized conformers are one.
        energy_window_kcal_mol: Keep optimized conformers within this of the lowest.
        include_h_in_rmsd: Use hydrogens in the post-optimization dedup RMSD.
        max_automorphisms: Cap on graph automorphisms; reaching it is an error.
        sampler: ``openconf`` (default) or ``etkdg``.
        openconf_preset: openconf's named preset.
        openconf_max_out: Most conformers openconf returns; ``None`` is the preset's.
        openconf_pool_max: openconf's largest pool; ``None`` is ``max(preset's, max_out)``.
        openconf_n_steps: openconf's exploration steps; ``None`` is the preset's.
        openconf_energy_window_kcal_mol: openconf's force-field window; ``None`` is the preset's.
        openconf_torsion_supplement: ``diene_v1`` (default) or ``none`` (openconf's own library).
        seeds_only_bool: Embed nothing and call no sampler: the pool is exactly the seeds
            (v0.10.1, R23). Omitted from dumps and stage options while ``False``, so a default
            run keeps its keys.

    Raises:
        pydantic.ValidationError: Naming ``openconf_option_with_etkdg``,
            ``openconf_seed_not_positive`` or ``openconf_max_out_exceeds_pool``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    n_embed: StrictInt = Field(default=50, ge=1)
    seed: StrictInt = Field(default=42, ge=0)
    torsion_free_pass: StrictBool = True
    pre_dedup_rmsd_angstrom: PositiveFiniteFloat = 0.125
    rmsd_dedup_angstrom: PositiveFiniteFloat = 0.125
    energy_window_kcal_mol: PositiveFiniteFloat = 6.0
    include_h_in_rmsd: StrictBool = True
    max_automorphisms: StrictInt = Field(default=100000, ge=1)
    seeds_only_bool: StrictBool = False
    sampler: Sampler = "openconf"
    openconf_preset: ConformerPreset = "ensemble"
    openconf_max_out: StrictInt | None = Field(default=None, ge=1)
    openconf_pool_max: StrictInt | None = Field(default=None, ge=1)
    openconf_n_steps: StrictInt | None = Field(default=None, ge=1)
    openconf_energy_window_kcal_mol: PositiveFiniteFloat | None = None
    openconf_torsion_supplement: TorsionSupplement = "diene_v1"

    @model_validator(mode="after")
    def _check_sampler(self) -> Self:
        if self.sampler == "etkdg":
            given = sorted(
                name
                for name in self.model_fields_set
                if name.startswith("openconf_") and getattr(self, name) is not None
            )
            if given:
                raise ValueError(f"openconf_option_with_etkdg: {given} with sampler 'etkdg'")
            return self
        try:
            self.openconf_settings()
        except OpenconfError as exc:  # a pydantic validator reports ValueError only
            raise ValueError(str(exc)) from exc
        return self

    @model_serializer(mode="wrap")
    def _omit_defaults_added(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in _ADDED_KEYS:
            if getattr(self, name) == type(self).model_fields[name].default:
                data.pop(name, None)
        if not self.seeds_only_bool:
            data.pop("seeds_only_bool", None)
        return data

    def openconf_settings(self) -> OpenconfSettings:
        """Return the adapter's settings of these options.

        Raises:
            OpenconfError: ``openconf_seed_not_positive`` or ``openconf_max_out_exceeds_pool``.
        """
        return OpenconfSettings(
            preset=self.openconf_preset,
            random_seed=self.seed,
            max_out=self.openconf_max_out,
            pool_max=self.openconf_pool_max,
            n_steps=self.openconf_n_steps,
            energy_window_kcal_mol=self.openconf_energy_window_kcal_mol,
            torsion_supplement=self.openconf_torsion_supplement,
        )

    def as_stage_options(self) -> dict[str, ScalarValue]:
        """Return the scalar stage options, sorted by key.

        With ``sampler: etkdg`` they are v0.9.0's exactly. With openconf they add the *effective*
        ``openconf_*`` values (the preset's where an option is ``None``), openconf's version and,
        for ``diene_v1``, the supplement's sha256. With ``seeds_only_bool`` they are the ETKDG
        keys plus ``seeds_only_bool``.
        """
        options: dict[str, ScalarValue] = {k: getattr(self, k) for k in _ETKDG_STAGE_KEYS}
        if self.seeds_only_bool:
            options["seeds_only_bool"] = True
            return dict(sorted(options.items()))
        if self.sampler == "etkdg":
            return options
        config = self.openconf_settings().config()
        assert config.pool_max is not None  # set by OpenconfSettings.config
        options["openconf_preset"] = self.openconf_preset
        options["openconf_max_out"] = config.max_out
        options["openconf_pool_max"] = config.pool_max
        options["openconf_n_steps"] = config.n_steps
        options["openconf_energy_window_kcal_mol"] = float(config.energy_window_kcal)
        options["openconf_torsion_supplement"] = self.openconf_torsion_supplement
        if self.openconf_torsion_supplement == "diene_v1":
            options["openconf_torsion_supplement_sha256"] = DIENE_V1_SHA256
        options["openconf_version"] = OPENCONF_VERSION
        return dict(sorted(options.items()))
