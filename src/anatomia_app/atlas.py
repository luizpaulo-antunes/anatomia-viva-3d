from __future__ import annotations

from dataclasses import dataclass, field

import pyvista as pv

from .catalog import Structure


@dataclass(slots=True)
class AtlasModel:
    """A versioned anatomical dataset ready to be displayed by the app."""

    meshes: dict[str, pv.PolyData]
    structures: tuple[Structure, ...]
    label: str
    version: str
    source: str
    license_name: str
    attribution: str
    revision: str
    coverage_note: str
    colors: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        profiles = {structure.anatomical_profile for structure in self.structures}
        if len(profiles) != 1 or not profiles <= {"masculino", "feminino", "comum"}:
            raise ValueError("Cada atlas deve pertencer a um único modelo anatômico.")
        identifiers = {item.id for item in self.structures}
        if len(identifiers) != len(self.structures) or identifiers != self.meshes.keys():
            raise ValueError("O catálogo e as malhas da referência devem corresponder.")

    @property
    def anatomical_profile(self) -> str:
        return self.structures[0].anatomical_profile

    @property
    def catalog(self) -> dict[str, Structure]:
        return {structure.id: structure for structure in self.structures}

    @property
    def structure_count(self) -> int:
        return len(self.meshes)
