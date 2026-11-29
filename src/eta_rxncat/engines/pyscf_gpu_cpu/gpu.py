"""GPU4PySCF support for the PySCF engine (v0.2.0 slice 07): availability, budget, OOM rules.

Nothing here imports gpu4pyscf, CuPy or torch at module level; ``gpu_modules`` imports
gpu4pyscf and CuPy lazily, and torch is never imported (R10).
"""

import importlib
import math
from types import SimpleNamespace
from typing import Any, Final

VRAM_OVERHEAD_BYTES: Final = 64 * 2**20
"""Fixed VRAM overhead (CuPy / cuBLAS / grid workspace) added to every estimate: twice the
largest peak measured for a tiny system (water, 30.7 MB) in
``docs/prd/v0.2.0/calibration/pyscf_vram.json``."""

VRAM_SAFETY: Final = 5.13
"""Safety factor ``f`` of ``estimate_bytes``, derived from the calibration record as
max(1.0, ceil(max((measured - VRAM_OVERHEAD_BYTES) / estimate_f1) * 1.25, 2 decimals)) (slice 07
Mini-req 4, with the overhead term; a test checks both constants equal the record)."""

GPU_KS_HESSIAN_GRID_RESPONSE: Final = True
"""The Hessian ``grid_response`` setting every analytic class below was measured with (R41)."""

HessianClass = tuple[str, str, bool, int, bool]
"""``(scf_type RKS|UKS, solvation none|C-PCM|IEF-PCM, ecp yes/no, grids_level,
cartesian_basis yes/no)``. Functional and basis set are not part of the class."""

GPU_ANALYTIC_KS_HESSIAN_CLASSES: Final[frozenset[HessianClass]] = frozenset(
    {
        ("RKS", "C-PCM", False, 3, False),
        ("RKS", "IEF-PCM", False, 3, False),
        ("RKS", "IEF-PCM", False, 9, False),
        ("RKS", "IEF-PCM", True, 3, False),
        ("RKS", "IEF-PCM", True, 9, False),
        ("RKS", "none", False, 3, False),
        ("RKS", "none", False, 3, True),
        ("RKS", "none", False, 9, False),
        ("RKS", "none", True, 3, False),
        ("RKS", "none", True, 9, False),
        ("UKS", "IEF-PCM", True, 3, False),
        ("UKS", "IEF-PCM", True, 9, False),
        ("UKS", "none", False, 3, False),
    }
)
"""R44/R45: the KS classes whose rows in ``docs/prd/v0.2.0/evidence/pyscf-gpu-support.json`` are
present and all within their limit (Eh/Bohr^2, grid response on; 1e-4 unless a row carries its own
``limit``). Generated from that record by the seat commands ``make_gpu_support_v2.py`` and
``make_gpu_support_v3.py``; ``tests/unit/engines/test_gpu_hessian_record.py`` checks the two
agree. A GPU KS Hessian outside these classes is FD of GPU analytic gradients.

The one ``cartesian_basis=True`` class (v0.8.0) covers every functional. It was measured twice at
6-31G(d) on one geometry: M06-2X at 1.21e-4 against its approved 2e-4 limit (TJ
``qitem-20261129020245-e7ee95b660331544``), and B3LYP at 3.13e-5 within the default 1e-4, with no
limit of its own (TJ ``qitem-20261129043311-aa53fcfae8eb33c4``, "Measure a 2nd functional")."""


def gpu_ks_hessian_class(stage: Any, state: Any) -> HessianClass:
    """The routing class of a GPU KS Hessian for a per-state resolved ``stage`` and ``state``."""
    options = stage.options
    solvation = "none" if stage.solvation.model == "none" else str(options["pcm_method"])
    if stage.solvation.model not in ("none", "pcm"):
        solvation = stage.solvation.model
    scf_type = "UKS" if state.spin_multiplicity != 1 else "RKS"
    ecp = str(options["ecp"]).lower() != "none"
    # cartesian_basis is dropped from a resolved stage's options when False (ADR-0041).
    cart = options.get("cartesian_basis") is True
    return (scf_type, solvation, ecp, int(options["grids_level"]), cart)


def classes_from_record(rows: list[dict[str, Any]], limit: float = 1e-4) -> frozenset[HessianClass]:
    """Analytic-eligible classes of a GPU record.

    A class is eligible when rows are present with grid response on and every one is within its
    own ``limit`` (the argument ``limit`` when a row has none). A row without
    ``cartesian_basis`` is spherical.
    """
    groups: dict[HessianClass, list[bool]] = {}
    for row in rows:
        if row.get("xc") == "hf" or not row.get("grid_response"):
            continue
        klass: HessianClass = (
            str(row["scf_type"]),
            str(row["solvation"]),
            bool(row["ecp_present"]),
            int(row["grid"]),
            row.get("cartesian_basis") is True,
        )
        error = float(row.get("max_abs_analytic_minus_fd", math.inf))
        groups.setdefault(klass, []).append(error <= float(row.get("limit", limit)))
    return frozenset(k for k, within in groups.items() if all(within))


GPU_STABILITY_MIN_ROTATIONS: Final = 3
"""GPU4PySCF 1.9.2's internal stability Davidson asserts ``nvar >= nroots`` with nroots 3; below
that (e.g. H2/sto-3g, 1 rotation) the engine analyses a CPU copy instead (measured, slice 07)."""

GPU_STABILITY_CPU_COPY_STEP: Final = (
    "stability:cpu_copy (gpu4pyscf 1.9.2 stability assert, n_rotations<3)"
)
"""The ``recovery_steps`` entry recorded before the stability verdict on that path (R43)."""

CUDA_RUNTIME_ALLOC = 2
"""``cudaErrorMemoryAllocation``."""

CUBLAS_ALLOC_FAILED = 3
"""``CUBLAS_STATUS_ALLOC_FAILED``."""

CUSOLVER_ALLOC_FAILED = 2
"""``CUSOLVER_STATUS_ALLOC_FAILED``."""


def gpu_modules() -> SimpleNamespace | None:
    """The GPU modules (``cupy``, ``gpu4pyscf.scf``, ``gpu4pyscf.dft``, error classes), or None.

    None means the ``gpu`` extra is not installed or no CUDA device is visible.
    """
    try:
        cupy = importlib.import_module("cupy")
        gpu_scf = importlib.import_module("gpu4pyscf.scf")
        gpu_dft = importlib.import_module("gpu4pyscf.dft")
        gpu4pyscf = importlib.import_module("gpu4pyscf")
        memory = importlib.import_module("cupy.cuda.memory")
        runtime = importlib.import_module("cupy_backends.cuda.api.runtime")
        driver = importlib.import_module("cupy_backends.cuda.api.driver")
        cublas = importlib.import_module("cupy_backends.cuda.libs.cublas")
        cusolver = importlib.import_module("cupy_backends.cuda.libs.cusolver")
    except ImportError:
        return None
    try:
        count = cupy.cuda.runtime.getDeviceCount()
    except runtime.CUDARuntimeError:
        return None
    if count < 1:
        return None
    return SimpleNamespace(
        cupy=cupy,
        scf=gpu_scf,
        dft=gpu_dft,
        version=str(gpu4pyscf.__version__),
        OutOfMemoryError=memory.OutOfMemoryError,
        CUDARuntimeError=runtime.CUDARuntimeError,
        CUDADriverError=driver.CUDADriverError,
        CUBLASError=cublas.CUBLASError,
        CUSOLVERError=cusolver.CUSOLVERError,
    )


def gpu_error_types(gpu: SimpleNamespace) -> tuple[type[BaseException], ...]:
    """Every CuPy / CUDA exception type the GPU path can raise (OOM or not)."""
    return (
        gpu.OutOfMemoryError,
        gpu.CUDARuntimeError,
        gpu.CUDADriverError,
        gpu.CUBLASError,
        gpu.CUSOLVERError,
    )


def is_gpu_oom(gpu: SimpleNamespace, exc: BaseException) -> bool:
    """Whether ``exc`` is one of exactly the four listed GPU out-of-memory errors (Mini-req 5)."""
    if isinstance(exc, gpu.OutOfMemoryError):
        return True
    status = getattr(exc, "status", None)
    if isinstance(exc, gpu.CUBLASError):
        return status == CUBLAS_ALLOC_FAILED
    if isinstance(exc, gpu.CUSOLVERError):
        return status == CUSOLVER_ALLOC_FAILED
    if isinstance(exc, gpu.CUDARuntimeError):
        return status == CUDA_RUNTIME_ALLOC
    return False


def free_pools(gpu: SimpleNamespace) -> None:
    """Release CuPy's default device and pinned memory pools."""
    gpu.cupy.get_default_memory_pool().free_all_blocks()
    gpu.cupy.get_default_pinned_memory_pool().free_all_blocks()


def estimate_bytes(
    nao: int, naux: int, safety: float = VRAM_SAFETY, overhead: int = VRAM_OVERHEAD_BYTES
) -> int:
    """VRAM estimate ``f * 8 * (naux * nao(nao+1)/2 + 40 * nao^2) + overhead`` bytes."""
    return int(safety * 8 * (naux * nao * (nao + 1) / 2 + 40 * nao * nao)) + overhead


def to_host(value: Any) -> Any:
    """A NumPy copy of a CuPy array (or the value itself if it is already on the host)."""
    get = getattr(value, "get", None)
    return get() if callable(get) else value
