"""
IKEA parts data structure definition module
IKEAPart: Standardized part data structure，All part data must come from a local SQLite database
"""

from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class PartCategory(str, Enum):
    """Parts classification enumeration"""
    PANEL = "sheet metal parts"          # desktop、Table board、Side panels, etc.
    STRUCTURAL = "Structural parts"     # table legs、support frame、Beams etc.
    CONNECTOR = "Connector"      # screw、Three-in-one connector、Slide rail, etc.
    FUNCTIONAL = "Functional parts"     # drawer、Wiring holes、Lifting devices, etc.
    AUXILIARY = "Auxiliary materials"      # foot pads、bumper strip、Edge banding, etc.


class IKEAPart(BaseModel):
    """
    IKEA standardized parts data structure
    Data source: Local SQLite database（Based on publicly available IKEA product information）
    """
    part_id: str = Field(..., description="Database internal part ID")
    ikea_article_number: str = Field(..., description="IKEA product item number（refer to）")
    part_name: str = Field(..., description="Part official name（Chinese）")
    part_name_en: str = Field(default="", description="Part official name（English/Swedish）")
    part_category: PartCategory = Field(..., description="Parts classification")
    description: str = Field(default="", description="Part description")

    # Dimensions
    length_cm: Optional[float] = Field(None, description="length，Unit cm")
    width_cm: Optional[float] = Field(None, description="width，Unit cm")
    height_cm: Optional[float] = Field(None, description="high/thickness，Unit cm")
    thickness_cm: Optional[float] = Field(None, description="thickness，Unit cm，Suitable for panels")

    # Load-bearing and material
    max_load_kg: Optional[float] = Field(None, description="Maximum load bearing，Unit kg")
    material: str = Field(..., description="Main material")
    color: str = Field(default="", description="color")
    surface_treatment: str = Field(default="", description="Surface treatment process")

    # Adaptation parameters
    compatible_thickness_mm: Optional[float] = Field(
        None, description="Adapt to plate thickness，Unit mm，Suitable for connectors"
    )
    compatible_part_ids: List[str] = Field(
        default_factory=list, description="Adaptable part ID list"
    )
    install_method: str = Field(default="", description="Installation description")

    # Purchasing information
    price_cny: Optional[float] = Field(None, description="reference price，RMB")
    ikea_url: str = Field(default="", description="IKEA official product page link")
    is_available: bool = Field(default=True, description="Is it currently available for purchase?")

    # Engineering parameters
    adjustable: bool = Field(default=False, description="Is the height adjustable?")
    adjust_range_cm: Optional[str] = Field(None, description="Adjustable range，Such as 60-90cm")
    requires_tools: str = Field(default="", description="Install required tools")
    package_weight_kg: Optional[float] = Field(None, description="Packing weightkg")

    # additional parameters（Different categories）
    extra_params: Dict[str, Any] = Field(
        default_factory=dict, description="Category-specific extended parameters"
    )

    def get_dimension_str(self) -> str:
        """Returns a text description of the size"""
        parts = []
        if self.length_cm:
            parts.append(f"long{self.length_cm}cm")
        if self.width_cm:
            parts.append(f"Width{self.width_cm}cm")
        if self.height_cm:
            parts.append(f"high{self.height_cm}cm")
        if self.thickness_cm:
            parts.append(f"thick{self.thickness_cm}cm")
        return " × ".join(parts) if parts else "Size unknown"

    def to_bom_dict(self) -> dict:
        """Returns a dictionary of fields required for the BOM manifest"""
        return {
            "ikea_article_number": self.ikea_article_number,
            "part_name": self.part_name,
            "part_category": self.part_category.value,
            "specification": self.get_dimension_str() + f" | {self.material}",
            "max_load_kg": self.max_load_kg,
            "price_cny": self.price_cny,
            "ikea_url": self.ikea_url,
        }


class PartMatchResult(BaseModel):
    """Part matching results，Contains matching parts and matching basis"""
    part: IKEAPart
    assembly_position: str = Field(..., description="Assembly position，Such as desktop main body")
    quantity: int = Field(default=1, description="required quantity")
    matching_basis: str = Field(..., description="Matching basis description")
    match_score: float = Field(
        default=1.0, ge=0.0, le=1.0, description="match score，1.0for an exact match"
    )
