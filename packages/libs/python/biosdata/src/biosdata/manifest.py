"""Dataset provenance and manifest models."""

from pydantic import BaseModel, Field


class DatasetManifest(BaseModel):
    """Metadata describing an external immutable source dataset."""

    id: str
    title: str
    description: str
    license: str
    doi: str | None = None
    url: str
    citation: str
    species: str
    subjects: int
    modalities: list[str] = Field(default_factory=list)
    local_root: str | None = None


def bios_sparc_vns_manifest() -> DatasetManifest:
    """Manifest for the public BIOS/SPARC/Pennsieve VNS dataset."""

    return DatasetManifest(
        id="sparc-bios-vns-cardiac-pigs",
        title="Influence of vagus nerve stimulation on cardiac activity in pigs",
        description=(
            "Cardiac and neural responses to cervical vagus nerve stimulation across "
            "current and frequency grids in two anaesthetised pigs."
        ),
        license="CC-BY-4.0",
        doi="10.26275/DM5L-TSPB",
        url="https://discover.pennsieve.io/datasets/349",
        citation=(
            "Armitage, O., Sarkans, E., Wernisch, L., Fortier-Poisson, P., Berthon, A., "
            "& Tessier-Larivière, O. (2023). Influence of vagus nerve stimulation on "
            "cardiac activity in pigs (Version 1) [Data set]. SPARC Portal. "
            "https://doi.org/10.26275/DM5L-TSPB"
        ),
        species="pig",
        subjects=2,
        modalities=["vagus-nerve", "ecg", "stimulation-parameters"],
    )
