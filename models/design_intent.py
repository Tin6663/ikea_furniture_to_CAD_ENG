"""
Design Intent Data Structure Definition Module
DesignIntentIR: The only input data structure for the entire system process，Based on Pydantic definition
"""

from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class OverallDimensions(BaseModel):
    """Overall dimensions"""
    length: float = Field(..., description="length，Unit cm", gt=0)
    width: float = Field(..., description="width，Unit cm", gt=0)
    height: float = Field(..., description="high，Unit cm", gt=0)
    tolerance: float = Field(default=0.5, description="tolerance，Unit cm")


class LoadRequirement(BaseModel):
    """Load-bearing requirements"""
    overall_load: float = Field(..., description="Overall load-bearing，Unit kg", gt=0)
    partial_load: Dict[str, float] = Field(
        default_factory=dict,
        description="Partial load-bearing，The key is the part name，The value is the weight capacity kg"
    )


class FurnitureBaseInfo(BaseModel):
    """Basic information on furniture"""
    category: str = Field(..., description="Furniture category，like a table")
    sub_category: str = Field(default="", description="Subcategory，such as computer desk、desk、dining table")
    overall_dimensions: OverallDimensions
    main_material: str = Field(..., description="Main body material，Such as solid wood particle board、solid wood、tempered glass")
    load_requirement: LoadRequirement


class FunctionalRequirement(BaseModel):
    """Functional requirements item"""
    function_name: str = Field(..., description="Function name")
    function_desc: str = Field(default="", description="Function description")
    constraint_params: Dict[str, Any] = Field(
        default_factory=dict, description="Quantitative parameter dictionary"
    )


class StructuralConstraints(BaseModel):
    """structural constraints"""
    structure_type: str = Field(default="frame type", description="Structure type")
    component_list: List[str] = Field(
        default_factory=list, description="Structural component list，such as desktop、table legs"
    )
    special_constraints: List[str] = Field(
        default_factory=list, description="special constraints，such as rounded desktop、4table legs"
    )


class AssemblyConstraints(BaseModel):
    """Assembly constraints"""
    tool_requirement: str = Field(
        default="common household tools", description="Tool requirements"
    )
    assembly_difficulty: Optional[str] = Field(
        default="Simple", description="Difficulty level：Simple/medium/complex"
    )
    special_requirements: List[str] = Field(
        default_factory=list,
        description="special request，If one person can complete the assembly、No professional tools required"
    )


class ExtendedParams(BaseModel):
    """Optional extension parameters"""
    color_requirement: Optional[str] = Field(None, description="color requirements")
    budget_constraint: Optional[float] = Field(None, description="budget constraint，unit yuan")
    reference_image: Optional[str] = Field(None, description="Reference picture link")
    material_breakdown: Optional[Dict[str, str]] = Field(
        None, description="Material requirements for parts"
    )
    manufacturing_process: Optional[str] = Field(None, description="Manufacturing process requirements")


class DesignIntentIR(BaseModel):
    """
    Intermediate representation of design intent（Design Intent Intermediate Representation）
    The only input data structure for the entire system process，Generated after parsing user input
    All downstream modules must use this structure as their input source
    """
    ir_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique identification ID"
    )
    create_time: str = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description="Generation time"
    )
    raw_input: str = Field(default="", description="User original input text，Reserved for traceability")
    furniture_base_info: FurnitureBaseInfo
    functional_requirements: List[FunctionalRequirement] = Field(
        default_factory=list
    )
    structural_constraints: StructuralConstraints = Field(
        default_factory=StructuralConstraints
    )
    assembly_constraints: AssemblyConstraints = Field(
        default_factory=AssemblyConstraints
    )
    extended_params: ExtendedParams = Field(default_factory=ExtendedParams)

    def to_summary(self) -> str:
        """Returns a text summary of design intent，Used for logs and UI display"""
        dims = self.furniture_base_info.overall_dimensions
        load = self.furniture_base_info.load_requirement
        funcs = [f.function_name for f in self.functional_requirements]
        return (
            f"[{self.furniture_base_info.category}] "
            f"{dims.length}×{dims.width}×{dims.height}cm | "
            f"Material: {self.furniture_base_info.main_material} | "
            f"load bearing: {load.overall_load}kg | "
            f"Function: {', '.join(funcs) if funcs else 'none'}"
        )
