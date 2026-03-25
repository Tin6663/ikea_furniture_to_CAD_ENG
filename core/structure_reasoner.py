"""
Structural reasoning and part matching module
Responsibilities：Based on DesignIntentIR and IKEA parts library，Complete furniture structure disassembly and parts matching
in principle：Select only from real parts returned by the database，Do not add any fictitious data
"""

import uuid
import logging
from typing import List, Optional, Tuple
from models.design_intent import DesignIntentIR
from models.part_model import IKEAPart, PartMatchResult, PartCategory
from models.structure_model import StructureSolution, StructureComponent, AssemblyRelation
from core.ikea_part_client import IKEAPartClient
from config.part_category_config import FURNITURE_STRUCTURE_TEMPLATES, FUNCTION_PART_MAPPING

logger = logging.getLogger(__name__)


class StructureReasoner:
    """
    Furniture Structure Reasoner
    based on design intent，Match suitable parts from the IKEA parts database，Generate structural plan
    If there are no matching parts，Return clear failure message，No fictitious data
    """

    def __init__(self, part_client: IKEAPartClient):
        self.client = part_client

    def reason(self, ir: DesignIntentIR) -> StructureSolution:
        """
        main entrance：Generate complete structural plan
        ReturnStructureSolution，where bom_items contains all matching parts
        If there are structural units that cannot be matched，throwValueError
        """
        logger.info(f"Start structural reasoning: {ir.to_summary()}")
        dims = ir.furniture_base_info.overall_dimensions
        load = ir.furniture_base_info.load_requirement
        material = ir.furniture_base_info.main_material
        func_names = [f.function_name for f in ir.functional_requirements]
        special = ir.structural_constraints.special_constraints
        assembly_reqs = ir.assembly_constraints.special_requirements

        bom_items: List[PartMatchResult] = []
        components: List[StructureComponent] = []
        assembly_relations: List[AssemblyRelation] = []
        unmatched: List[str] = []

        # ── Step 1: match desktop ─────────────────────────────────────────────
        panel, panel_note = self._match_panel(
            dims.length, dims.width, material
        )
        if panel is None:
            unmatched.append(f"Desktop board（{dims.length}×{dims.width}cm，{material}）")
        else:
            pmr = PartMatchResult(
                part=panel,
                assembly_position="Desktop body",
                quantity=1,
                matching_basis=panel_note,
                match_score=self._panel_score(panel, dims.length, dims.width),
            )
            bom_items.append(pmr)
            components.append(StructureComponent(
                component_name="Desktop components",
                component_role="main bearing surface",
                matched_part=pmr,
                install_order=3,
                notes=panel_note,
            ))

        # ── Step 2: Matching table legs ─────────────────────────────────────────────
        # Calculate table leg target height（total table height - Desktop thickness）
        panel_thickness = panel.thickness_cm if panel else 3.4
        leg_target_h = dims.height - panel_thickness
        need_adjustable = any(
            "adjustable" in s or "lifting" in s for s in special + func_names
        )
        leg_count = self._determine_leg_count(special)

        leg, leg_note = self._match_leg(leg_target_h, need_adjustable)
        if leg is None:
            unmatched.append(f"table legs（Aim high{leg_target_h:.1f}cm，{'adjustable' if need_adjustable else 'fixed'}）")
        else:
            leg_pmr = PartMatchResult(
                part=leg,
                assembly_position="table corner support",
                quantity=leg_count,
                matching_basis=leg_note,
                match_score=self._leg_score(leg, leg_target_h),
            )
            bom_items.append(leg_pmr)
            components.append(StructureComponent(
                component_name="Table leg support components",
                component_role="Vertical load-bearing support",
                matched_part=leg_pmr,
                install_order=1,
                notes=leg_note,
            ))

        # ── Step 3: Matching connectors ────────────────────────────────────────────
        panel_thick_mm = (panel.thickness_cm * 10) if panel else 34.0
        connectors = self.client.get_connectors(thickness_mm=panel_thick_mm)
        if connectors:
            # Prefer special table leg fixing bolts
            bolt = next((c for c in connectors if "ADILS" in c.part_id or "Fixed table legs" in c.part_name), connectors[0])
            conn_pmr = PartMatchResult(
                part=bolt,
                assembly_position="The connection between table legs and tabletop",
                quantity=leg_count,
                matching_basis=f"adaptation{panel_thick_mm:.0f}mmthick plate，for fixation{leg_count}table legs",
                match_score=1.0,
            )
            bom_items.append(conn_pmr)
            components.append(StructureComponent(
                component_name="Connector components",
                component_role="Parts connection and fixation",
                matched_part=conn_pmr,
                install_order=2,
                notes="Used when installing table legs",
            ))
            # Assembly relationship
            if len(components) >= 2:
                assembly_relations.append(AssemblyRelation(
                    parent_position="Desktop body",
                    child_position="table corner support",
                    connection_type="Bolted connection",
                    connector_part_id=bolt.part_id,
                    spatial_description="The table legs are fixed vertically to the four corners of the tabletop",
                ))

        # ── Step 4: Matching features（drawer、Routing, etc.）──────────────────────────────
        for func_req in ir.functional_requirements:
            fname = func_req.function_name
            matched_func, func_note = self._match_functional(fname, dims)
            if matched_func:
                qty = func_req.constraint_params.get("count", 1)
                if isinstance(qty, str):
                    try:
                        qty = int(qty)
                    except Exception:
                        qty = 1
                func_pmr = PartMatchResult(
                    part=matched_func,
                    assembly_position=f"{fname}Installation location",
                    quantity=qty,
                    matching_basis=func_note,
                    match_score=0.9,
                )
                bom_items.append(func_pmr)
                components.append(StructureComponent(
                    component_name=f"{fname}components",
                    component_role="Function extension",
                    matched_part=func_pmr,
                    install_order=5,
                    notes=func_note,
                ))
            else:
                logger.warning(f"Functional parts [{fname}] No matching part in database，jump over")

        # ── Step 5: Matching accessories（foot pads）────────────────────────────────────
        aux_parts = self.client.get_auxiliary_parts()
        if aux_parts:
            # Prefer felt floor mats
            pad = next((a for a in aux_parts if "felt" in a.part_name), aux_parts[0])
            pad_pmr = PartMatchResult(
                part=pad,
                assembly_position="table leg bottom",
                quantity=1,
                matching_basis="Prevent table legs from scratching the floor，General auxiliary materials",
                match_score=1.0,
            )
            bom_items.append(pad_pmr)
            components.append(StructureComponent(
                component_name="Auxiliary material components",
                component_role="floor protection",
                matched_part=pad_pmr,
                install_order=6,
                notes="Installed on the bottom of the table legs",
            ))

        # ── Step 6: If any key parts do not match，Report an error ─────────────────────────────
        if unmatched:
            raise ValueError(
                "No matching part was found in the IKEA parts library for the following structural unit：\n" +
                "\n".join(f"  • {u}" for u in unmatched) +
                "\n\nSuggested adjustments：\n"
                "  • size：IKEA tabletop standard size is 100×60cm、120×60cm、150×75cm、155×75cm\n"
                "  • Material：Optional solid wood particle board or solid wood（beech）\n"
                "  • high：ADILSTable legs are fixed at 70cm，OLOVAdjustable 60-90cm"
            )

        # ── Summary ─────────────────────────────────────────────────────────
        total_count = sum(item.quantity for item in bom_items)
        total_price = sum(
            (item.part.price_cny or 0) * item.quantity
            for item in bom_items
        )
        tools = self._infer_tools(bom_items)
        est_minutes = self._estimate_assembly_time(bom_items, func_names)

        solution = StructureSolution(
            solution_id=str(uuid.uuid4()),
            ir_id=ir.ir_id,
            components=components,
            assembly_relations=assembly_relations,
            bom_items=bom_items,
            total_parts_count=total_count,
            total_price_cny=round(total_price, 2),
            estimated_assembly_minutes=est_minutes,
            required_tools=tools,
        )
        logger.info(f"Structural reasoning completed：{len(bom_items)}Class parts，common{total_count}pieces，expected{est_minutes}Minutes to assemble")
        return solution

    # ── private matching method ──────────────────────────────────────────────────────

    def _match_panel(
        self, length_cm: float, width_cm: float, material: str
    ) -> Tuple[Optional[IKEAPart], str]:
        """Match the most suitable tabletop material"""
        # Extract material keywords
        mat_kw = None
        if "solid wood particles" in material or "particle board" in material or "wood shavings" in material:
            mat_kw = "solid wood particle board"
        elif "solid wood" in material:
            mat_kw = "solid wood"

        panels = self.client.get_panels(
            min_length_cm=length_cm,
            min_width_cm=width_cm,
            max_length_cm=length_cm + 40,
            material_keyword=mat_kw,
        )
        if not panels:
            # Relax conditions and try again
            panels = self.client.get_panels(
                min_length_cm=length_cm - 20,
                min_width_cm=width_cm - 10,
                max_length_cm=length_cm + 40,
            )

        if not panels:
            return None, ""

        # Choose the one closest to your target size
        best = min(panels, key=lambda p: abs((p.length_cm or 0) - length_cm) + abs((p.width_cm or 0) - width_cm))
        note = (
            f"target size{length_cm}×{width_cm}cm，"
            f"matched to{best.length_cm}×{best.width_cm}cmdesktop"
        )
        if best.length_cm != length_cm or best.width_cm != width_cm:
            note += f"（Size difference±{abs((best.length_cm or 0)-length_cm):.0f}cm，IKEA tabletops come in standard sizes，Unable to customize）"
        return best, note

    def _match_leg(
        self, target_height_cm: float, need_adjustable: bool
    ) -> Tuple[Optional[IKEAPart], str]:
        """Matching table legs"""
        legs = self.client.get_legs(
            target_height_cm=target_height_cm,
            adjustable=True if need_adjustable else None,
        )
        if not legs:
            legs = self.client.get_legs()
        if not legs:
            return None, ""

        best = min(legs, key=lambda l: abs((l.height_cm or 0) - target_height_cm))
        note = (
            f"Target table leg height{target_height_cm:.1f}cm，"
            f"matched to{best.part_name}（high{best.height_cm}cm"
            + ("，Adjustable range" + best.adjust_range_cm + "cm" if best.adjustable and best.adjust_range_cm else "")
            + "）"
        )
        return best, note

    def _match_functional(
        self, func_name: str, dims
    ) -> Tuple[Optional[IKEAPart], str]:
        """Matching features"""
        keyword_map = {
            "drawer": "drawer",
            "Wiring holes": "routing",
            "routing": "routing",
            "Wire management": "routing",
        }
        kw = keyword_map.get(func_name)
        if not kw:
            # Search directly by function name
            kw = func_name

        results = self.client.get_functional_parts(kw)
        if not results:
            return None, f"Not found in database with'{func_name}'Matching features"

        best = results[0]
        note = f"match'{func_name}'Functional requirements，Select{best.part_name}"
        return best, note

    def _determine_leg_count(self, special_constraints: List[str]) -> int:
        """Parse number of table legs from special constraints"""
        for c in special_constraints:
            if "4strip" in c or "Four" in c or "4leg" in c:
                return 4
            if "3strip" in c or "Sanjo" in c:
                return 3
        return 4  # Default 4

    def _panel_score(self, panel: IKEAPart, target_l: float, target_w: float) -> float:
        """Calculate desktop match score"""
        if panel.length_cm is None or panel.width_cm is None:
            return 0.5
        diff = abs(panel.length_cm - target_l) + abs(panel.width_cm - target_w)
        return max(0.3, 1.0 - diff / 50)

    def _leg_score(self, leg: IKEAPart, target_h: float) -> float:
        """Calculate table leg match score"""
        if leg.height_cm is None:
            return 0.5
        diff = abs(leg.height_cm - target_h)
        return max(0.3, 1.0 - diff / 30)

    def _infer_tools(self, bom_items: List[PartMatchResult]) -> List[str]:
        """List of tools required for inference"""
        tools = set()
        for item in bom_items:
            req = item.part.requires_tools or ""
            if "Hexagon socket" in req:
                tools.add("Allen wrench")
            if "Phillips screwdriver" in req or "screwdriver" in req:
                tools.add("Phillips screwdriver")
        if not tools:
            tools.add("Allen wrench")
        return sorted(tools)

    def _estimate_assembly_time(
        self, bom_items: List[PartMatchResult], func_names: List[str]
    ) -> int:
        """Estimated assembly time（minute）"""
        base = 30  # base time
        base += sum(item.quantity * 3 for item in bom_items)
        base += len(func_names) * 10
        return min(base, 120)
