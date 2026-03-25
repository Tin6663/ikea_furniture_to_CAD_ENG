"""
Structural scheme data structure definition module
StructureSolution: Complete description of parts matching and assembly relationships
"""

from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from models.part_model import PartMatchResult, IKEAPart


class AssemblyRelation(BaseModel):
    """Assembly relationship：Describe how two parts are connected"""
    parent_position: str = Field(..., description="Parent part assembly location")
    child_position: str = Field(..., description="Subpart assembly location")
    connection_type: str = Field(..., description="Connection method，such as bolted connection、Snap connection")
    connector_part_id: Optional[str] = Field(
        None, description="Connector part ID to use（If so）"
    )
    spatial_description: str = Field(default="", description="Description of spatial location")


class StructureComponent(BaseModel):
    """Structural components：A hierarchical structural unit of furniture"""
    component_name: str = Field(..., description="Structural component name，such as desktop components")
    component_role: str = Field(..., description="Component functional role，such as support/storage/connect")
    matched_part: PartMatchResult = Field(..., description="Matching IKEA parts")
    sub_components: List["StructureComponent"] = Field(
        default_factory=list, description="List of subcomponents"
    )
    install_order: int = Field(..., description="Installation sequence number")
    notes: str = Field(default="", description="Installation Notes")


class ValidationReport(BaseModel):
    """Engineering verification report"""
    passed: bool = Field(..., description="Whether it passes all checks")
    load_check: bool = Field(default=False, description="Whether the load-bearing check passed?")
    dimension_check: bool = Field(default=False, description="Whether the size matching check is passed or not")
    assembly_check: bool = Field(default=False, description="Whether the assemblability check is passed")
    material_check: bool = Field(default=False, description="Whether the material compatibility check is passed or not")
    failed_items: List[str] = Field(
        default_factory=list, description="Description of the failed check item"
    )
    suggestions: List[str] = Field(
        default_factory=list, description="Edit suggestion list"
    )
    details: Dict[str, Any] = Field(
        default_factory=dict, description="Detailed calculation data for each check item"
    )


class StructureSolution(BaseModel):
    """
    Complete data structure of furniture structure plan
    Contains all part matching results、Assembly relationship、Engineering verification results
    """
    solution_id: str = Field(..., description="Scheme unique ID")
    ir_id: str = Field(..., description="Corresponding design intent IR ID")
    create_time: str = Field(
        default_factory=lambda: datetime.now().isoformat()
    )

    # Structural component tree
    components: List[StructureComponent] = Field(
        default_factory=list, description="List of top-level structural components"
    )

    # Assembly relationship list
    assembly_relations: List[AssemblyRelation] = Field(
        default_factory=list, description="Assembly relationships between parts"
    )

    # Summary BOM（Tiled parts list，Including quantity）
    bom_items: List[PartMatchResult] = Field(
        default_factory=list, description="BOMbill of materials，Includes all parts and quantities"
    )

    # Engineering verification results
    validation_report: Optional[ValidationReport] = Field(
        None, description="Engineering verification report，Fill after verification"
    )

    # Summary statistics
    total_parts_count: int = Field(default=0, description="Total number of parts")
    total_price_cny: Optional[float] = Field(None, description="Total reference price of parts")
    estimated_assembly_minutes: int = Field(
        default=60, description="Estimated assembly time（minute）"
    )
    required_tools: List[str] = Field(
        default_factory=list, description="List of tools needed"
    )

    def get_all_parts(self) -> List[PartMatchResult]:
        """Returns all part matching results（Remove duplicates）"""
        return self.bom_items

    def get_total_actual_load_kg(self) -> float:
        """Estimate the total load-bearing capacity of the structure（Take the weakest load-bearing chain）"""
        min_load = float('inf')
        for item in self.bom_items:
            if item.part.max_load_kg is not None and item.part.part_category.value in ["Structural parts", "sheet metal parts"]:
                per_unit = item.part.max_load_kg * item.quantity
                if per_unit < min_load:
                    min_load = per_unit
        return min_load if min_load != float('inf') else 0.0
