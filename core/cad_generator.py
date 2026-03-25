"""
Parametric CAD generation module
Responsibilities：Based on the structural scheme that passes the verification，Use CadQuery to generate parametric CAD files in STEP format
"""

import os
import logging
import time
from typing import Optional
from models.structure_model import StructureSolution
from models.design_intent import DesignIntentIR
from config.api_config import CAD_OUTPUT_DIR

logger = logging.getLogger(__name__)


class CADGenerator:
    """
    Parametric CAD generator（Using CadQuery）
    Generate CAD files in STEP format，Contains desktop、3D model of main components such as table legs
    """

    def __init__(self):
        os.makedirs(CAD_OUTPUT_DIR, exist_ok=True)

    def generate(
        self,
        solution: StructureSolution,
        ir: DesignIntentIR,
        output_filename: Optional[str] = None,
    ) -> dict:
        """
        Generate CAD files
        return: dict，Include step_file_path, assembly_tree, param_table
        """
        if output_filename is None:
            dims = ir.furniture_base_info.overall_dimensions
            output_filename = (
                f"desk_{int(dims.length)}x{int(dims.width)}x{int(dims.height)}"
                f"_{int(time.time())}.step"
            )
        step_path = os.path.join(CAD_OUTPUT_DIR, output_filename)

        # Extract key dimensions
        dims = ir.furniture_base_info.overall_dimensions

        # Read actual part parameters from BOM（Subject to database data）
        panel = next(
            (item.part for item in solution.bom_items
             if item.part.part_category.value == "sheet metal parts"), None
        )
        leg = next(
            (item.part for item in solution.bom_items
             if item.part.part_category.value == "Structural parts"), None
        )
        leg_item = next(
            (item for item in solution.bom_items
             if item.part.part_category.value == "Structural parts"), None
        )

        # The actual CAD size is subject to the parts database parameters.
        panel_l = (panel.length_cm if panel and panel.length_cm else dims.length) * 10  # mm
        panel_w = (panel.width_cm if panel and panel.width_cm else dims.width) * 10
        panel_t = (panel.thickness_cm if panel and panel.thickness_cm else 3.4) * 10
        leg_h = (leg.height_cm if leg and leg.height_cm else (dims.height - 3.4)) * 10
        leg_d = 50.0   # ADILSTable leg diameter is about 50mm
        leg_count = leg_item.quantity if leg_item else 4

        try:
            step_path = self._build_cad(
                step_path, panel_l, panel_w, panel_t, leg_h, leg_d, leg_count
            )
            logger.info(f"STEPFile generated successfully: {step_path}")
        except Exception as e:
            logger.error(f"CadQueryBuild failed: {e}")
            raise RuntimeError(f"CADFile generation failed: {e}")

        # Assembly structure tree（MarkdownFormat）
        assembly_tree = self._generate_assembly_tree(solution)

        # Parameterized configuration table
        param_table = self._generate_param_table(panel_l, panel_w, panel_t, leg_h, leg_count)

        return {
            "step_file_path": step_path,
            "assembly_tree": assembly_tree,
            "param_table": param_table,
        }

    def _build_cad(
        self,
        out_path: str,
        panel_l: float, panel_w: float, panel_t: float,
        leg_h: float, leg_d: float, leg_count: int
    ) -> str:
        """Use CadQuery to build a 3D model of the table and export it to STEP"""
        import cadquery as cq

        # ── desktop ──────────────────────────────────────────────────────────
        table_top = (
            cq.Workplane("XY")
            .box(panel_l, panel_w, panel_t)
            .edges("|Z")
            .fillet(5.0)           # Rounded corners（5mmrounded corners）
        )

        # ── table legs（round tube，4or 3）─────────────────────────────────────────
        margin = leg_d * 1.5    # The distance between the table legs and the edge
        if leg_count == 4:
            leg_positions = [
                (-panel_l / 2 + margin, -panel_w / 2 + margin),
                ( panel_l / 2 - margin, -panel_w / 2 + margin),
                (-panel_l / 2 + margin,  panel_w / 2 - margin),
                ( panel_l / 2 - margin,  panel_w / 2 - margin),
            ]
        else:  # 3legs（triangular support）
            leg_positions = [
                (0, -panel_w / 2 + margin),
                (-panel_l / 3, panel_w / 2 - margin),
                ( panel_l / 3, panel_w / 2 - margin),
            ]

        legs_assembly = cq.Assembly()
        for i, (lx, ly) in enumerate(leg_positions):
            leg = (
                cq.Workplane("XY")
                .transformed(offset=cq.Vector(lx, ly, -panel_t / 2 - leg_h / 2))
                .cylinder(leg_h, leg_d / 2)
            )
            legs_assembly.add(leg, name=f"leg_{i+1}")

        # ── Overall assembly ──────────────────────────────────────────────────────
        assembly = cq.Assembly()
        assembly.add(table_top, name="table_top", color=cq.Color("tan"))
        assembly.add(legs_assembly, name="legs", color=cq.Color("gray"))

        # Export STEP
        assembly.save(out_path)
        return out_path

    def _generate_assembly_tree(self, solution: StructureSolution) -> str:
        """Generate assembly structure tree in Markdown format"""
        lines = ["## Assembly structure tree\n"]
        lines.append("```")
        lines.append("Table assembly")
        for comp in solution.components:
            part = comp.matched_part.part
            qty = comp.matched_part.quantity
            lines.append(f"  ├── {comp.component_name}")
            lines.append(f"  │   ├── Component: {part.part_name}")
            lines.append(f"  │   ├── quantity: {qty}pieces")
            lines.append(f"  │   └── Installation order: No.{comp.install_order}step")
        lines.append("```")
        return "\n".join(lines)

    def _generate_param_table(
        self,
        panel_l: float, panel_w: float, panel_t: float,
        leg_h: float, leg_count: int
    ) -> str:
        """Generate parameterized configuration table（MarkdownFormat）"""
        rows = [
            ("Desktop length", f"{panel_l:.0f}mm", "Determined by the size of the parts library desktop，Need to replace parts to modify"),
            ("desktop width", f"{panel_w:.0f}mm", "Determined by the size of the parts library desktop，Need to replace parts to modify"),
            ("Desktop thickness", f"{panel_t:.0f}mm", "Fixed by selected part specifications"),
            ("Table leg height", f"{leg_h:.0f}mm", "ADILSfixed height；OLOVAdjustable range 600-900mm"),
            ("Number of table legs", str(leg_count), "Usually 4，Can be adjusted according to needs"),
            ("corner radius", "5mm", "CADModel rounded corners，Does not affect actual parts"),
        ]
        lines = [
            "## Parameterized configuration table\n",
            "| Parameter name | current value | Modification instructions |",
            "|--------|--------|----------|",
        ]
        for name, val, desc in rows:
            lines.append(f"| {name} | {val} | {desc} |")
        return "\n".join(lines)
