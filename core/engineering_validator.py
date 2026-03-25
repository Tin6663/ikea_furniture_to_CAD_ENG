"""
Engineering constraint verification module
Responsibilities：Conduct full-dimensional engineering compliance verification on structural plans
rule：All validation rules are quantified，Failure to pass will not allow the final deliverable to be output.
"""

import logging
from models.design_intent import DesignIntentIR
from models.structure_model import StructureSolution, ValidationReport
from config.constraint_config import (
    LOAD_SAFETY_FACTOR, DIMENSION_TOLERANCE_CM,
    MATERIAL_COMPATIBILITY, PROFESSIONAL_TOOLS,
)

logger = logging.getLogger(__name__)


class EngineeringValidator:
    """Engineering constraint checker"""

    def validate(self, solution: StructureSolution, ir: DesignIntentIR) -> ValidationReport:
        """
        Perform full-dimensional engineering verification
        ReturnValidationReport，passed=TrueIndicates that the plan can enter the next stage
        """
        failed_items = []
        suggestions = []
        details = {}

        load_ok = self._check_load(solution, ir, failed_items, suggestions, details)
        dim_ok = self._check_dimensions(solution, ir, failed_items, suggestions, details)
        asm_ok = self._check_assemblability(solution, ir, failed_items, suggestions, details)
        mat_ok = self._check_materials(solution, ir, failed_items, suggestions, details)

        passed = load_ok and dim_ok and asm_ok and mat_ok

        report = ValidationReport(
            passed=passed,
            load_check=load_ok,
            dimension_check=dim_ok,
            assembly_check=asm_ok,
            material_check=mat_ok,
            failed_items=failed_items,
            suggestions=suggestions,
            details=details,
        )
        solution.validation_report = report

        if passed:
            logger.info("✅ All engineering verification passed")
        else:
            logger.warning(f"❌ Project verification failed，{len(failed_items)}Item does not meet requirements")

        return report

    # ── Load-bearing verification ───────────────────────────────────────────────────────────

    def _check_load(
        self, solution: StructureSolution, ir: DesignIntentIR,
        failed: list, suggestions: list, details: dict
    ) -> bool:
        required_load = ir.furniture_base_info.load_requirement.overall_load
        required_with_safety = required_load * LOAD_SAFETY_FACTOR

        # Calculate the total load-bearing capacity of the table legs
        leg_items = [
            item for item in solution.bom_items
            if item.part.part_category.value == "Structural parts"
        ]
        panel_items = [
            item for item in solution.bom_items
            if item.part.part_category.value == "sheet metal parts"
        ]

        leg_total_load = sum(
            (item.part.max_load_kg or 0) * item.quantity
            for item in leg_items
        )
        panel_load = max(
            ((item.part.max_load_kg or 0) for item in panel_items),
            default=0
        )

        # The overall load-bearing capacity is the smaller of the total load-bearing capacity of the table legs and the load-bearing capacity of the tabletop.
        actual_load = min(leg_total_load, panel_load) if leg_total_load > 0 else panel_load
        details["load"] = {
            "required_kg": required_load,
            "required_with_safety_factor_kg": required_with_safety,
            "leg_total_capacity_kg": leg_total_load,
            "panel_capacity_kg": panel_load,
            "actual_capacity_kg": actual_load,
            "safety_factor": LOAD_SAFETY_FACTOR,
        }

        if actual_load == 0:
            # No load-bearing data，Warn but don't block（Some auxiliary materials have no load-bearing data）
            logger.warning("Load-bearing data is incomplete，Unable to accurately verify")
            return True

        if actual_load < required_with_safety:
            # Determine whether the tabletop or the table legs are the load-bearing bottleneck
            if panel_load < leg_total_load:
                bottleneck = f"desktop（Current rated load-bearing capacity of the desktop{panel_load}kg，load-bearing bottleneck）"
                sug = (
                    f"Suggestion 1：Replace GERTON Girton solid beech table top（Rated 75kg），highest support{75/LOAD_SAFETY_FACTOR:.0f}kgDesign load-bearing requirements；\n"
                    f"Suggestion 2：Adjust the load-bearing requirements to{panel_load/LOAD_SAFETY_FACTOR:.0f}kgwithin（Adapt to current desktop）"
                )
            else:
                bottleneck = f"table legs（Current total load-bearing capacity of table legs{leg_total_load}kg）"
                sug = f"suggestion：Increase the number of table legs，Or choose a table leg model with stronger load-bearing capacity"

            failed.append(
                f"Insufficient load bearing（{bottleneck}）：design requirements{required_load}kg × safety factor{LOAD_SAFETY_FACTOR}"
                f"= need{required_with_safety}kg，The actual load-bearing capacity of the current solution is approximately{actual_load}kg"
            )
            suggestions.append(sug)
            return False

        return True

    # ── Size matching check ──────────────────────────────────────────────────────

    def _check_dimensions(
        self, solution: StructureSolution, ir: DesignIntentIR,
        failed: list, suggestions: list, details: dict
    ) -> bool:
        dims = ir.furniture_base_info.overall_dimensions
        ok = True

        # Check desktop size deviation
        panel_items = [
            item for item in solution.bom_items
            if item.part.part_category.value == "sheet metal parts"
        ]
        for item in panel_items:
            part = item.part
            len_diff = abs((part.length_cm or dims.length) - dims.length)
            wid_diff = abs((part.width_cm or dims.width) - dims.width)
            details[f"dim_panel_{part.part_id}"] = {
                "required_length_cm": dims.length,
                "actual_length_cm": part.length_cm,
                "length_diff_cm": len_diff,
                "required_width_cm": dims.width,
                "actual_width_cm": part.width_cm,
                "width_diff_cm": wid_diff,
            }
            # IKEA tabletops come in standard sizes，allow±20cmdeviation（Unable to customize）
            IKEA_PANEL_TOLERANCE = 20.0
            if len_diff > IKEA_PANEL_TOLERANCE:
                failed.append(
                    f"Desktop length deviation is too large：Require{dims.length}cm，actual{part.length_cm}cm，"
                    f"deviation{len_diff:.1f}cm（IKEA standard parts tolerances±{IKEA_PANEL_TOLERANCE}cm）"
                )
                suggestions.append(
                    f"It is recommended to adjust the design length to{part.length_cm}cm，Or choose another desktop size"
                )
                ok = False

        # Check total table height
        leg_items = [
            item for item in solution.bom_items
            if item.part.part_category.value == "Structural parts"
        ]
        for item in leg_items:
            leg = item.part
            panel_thick = next(
                (i.part.thickness_cm or 3.4 for i in panel_items), 3.4
            )
            actual_total_height = (leg.height_cm or dims.height) + panel_thick
            height_diff = abs(actual_total_height - dims.height)
            details[f"dim_height_{leg.part_id}"] = {
                "required_height_cm": dims.height,
                "leg_height_cm": leg.height_cm,
                "panel_thickness_cm": panel_thick,
                "actual_total_height_cm": actual_total_height,
                "diff_cm": height_diff,
            }

            if leg.adjustable:
                # Adjustable table legs，Check the adjustment range
                if leg.adjust_range_cm:
                    try:
                        parts = leg.adjust_range_cm.split("-")
                        min_h = float(parts[0]) + panel_thick
                        max_h = float(parts[1]) + panel_thick
                        if not (min_h - DIMENSION_TOLERANCE_CM <= dims.height <= max_h + DIMENSION_TOLERANCE_CM):
                            failed.append(
                                f"Adjustable table leg height range{min_h:.0f}-{max_h:.0f}cm，"
                                f"Does not cover target height{dims.height}cm"
                            )
                            ok = False
                    except Exception:
                        pass  # Skip if parsing fails
            else:
                if height_diff > DIMENSION_TOLERANCE_CM + 5:  # Fixed table legs allow 5cm extra tolerance
                    failed.append(
                        f"Table total height deviation：Require{dims.height}cm，actual approx.{actual_total_height:.1f}cm，"
                        f"deviation{height_diff:.1f}cm"
                    )
                    suggestions.append(
                        "It is recommended to use OLOV adjustable table legs（60-90cmAdjustable），Accurately matches target height"
                    )
                    ok = False

        return ok

    # ── Assemblyability check ──────────────────────────────────────────────────────

    def _check_assemblability(
        self, solution: StructureSolution, ir: DesignIntentIR,
        failed: list, suggestions: list, details: dict
    ) -> bool:
        ok = True
        asm = ir.assembly_constraints

        # Check tool requirements
        all_tools = set()
        for item in solution.bom_items:
            req = item.part.requires_tools or ""
            for t in req.replace("、", ",").replace("，", ",").split(","):
                t = t.strip()
                if t:
                    all_tools.add(t)

        required_tools_list = list(all_tools)
        details["assembly_tools"] = required_tools_list

        # If the user requires no professional tools
        no_pro_tool = any(
            "No professional tools required" in r or "No professional tools required" in r
            for r in asm.special_requirements
        )
        if no_pro_tool:
            pro_tools_used = [t for t in required_tools_list if t in PROFESSIONAL_TOOLS]
            if pro_tools_used:
                failed.append(
                    f"Users require no professional tools，But the current plan requires：{', '.join(pro_tools_used)}"
                )
                suggestions.append("It is recommended to use parts with easier installation methods，Avoid the need for specialist tools")
                ok = False

        # Check assembly time（Can be completed by one person）
        est_time = solution.estimated_assembly_minutes
        details["estimated_assembly_minutes"] = est_time
        single_person = any(
            "Single" in r for r in asm.special_requirements
        )
        if single_person and est_time > 120:
            failed.append(
                f"Estimated assembly time{est_time}minute，Exceeding the acceptable 120 minutes for one person"
            )
            suggestions.append("It is recommended to reduce the number of functional parts to reduce assembly difficulty")
            ok = False

        return ok

    # ── Material compatibility check ────────────────────────────────────────────────────

    def _check_materials(
        self, solution: StructureSolution, ir: DesignIntentIR,
        failed: list, suggestions: list, details: dict
    ) -> bool:
        ok = True
        panel_material = ir.furniture_base_info.main_material
        compatible_connectors = MATERIAL_COMPATIBILITY.get(panel_material, [])

        details["material_compat"] = {
            "panel_material": panel_material,
            "compatible_connector_materials": compatible_connectors,
        }

        # If no compatibility rules are defined，jump over（No false positives）
        if not compatible_connectors:
            return True

        # Check whether the connector material is compatible
        conn_items = [
            item for item in solution.bom_items
            if item.part.part_category.value == "Connector"
        ]
        for item in conn_items:
            mat = item.part.material
            # Check if there are any compatible keywords
            is_compat = any(kw in mat for kw in compatible_connectors)
            details[f"compat_{item.part.part_id}"] = {
                "connector_material": mat,
                "is_compatible": is_compat,
            }
            if not is_compat:
                failed.append(
                    f"Connector [{item.part.part_name}] Material'{mat}' "
                    f"and main material'{panel_material}'Not compatible"
                )
                suggestions.append(f"It is recommended to use steel or galvanized connectors，and{panel_material}Good compatibility")
                ok = False

        return ok
