"""
Assembly instruction generation module
Responsibilities：Based on the final structural plan and BOM，Generate standardized furniture assembly instructions in Markdown format
"""

import os
import time
import logging
from typing import List
from models.structure_model import StructureSolution
from models.design_intent import DesignIntentIR
from models.part_model import PartMatchResult
from config.api_config import MANUAL_OUTPUT_DIR

logger = logging.getLogger(__name__)


class ManualGenerator:
    """Furniture Assembly Instructions Generator"""

    def __init__(self):
        os.makedirs(MANUAL_OUTPUT_DIR, exist_ok=True)

    def generate(
        self,
        solution: StructureSolution,
        ir: DesignIntentIR,
        output_filename: str = None,
    ) -> str:
        """
        Generate assembly instructions Markdown file
        return: (markdowntext content, Output file path)
        """
        dims = ir.furniture_base_info.overall_dimensions
        if output_filename is None:
            output_filename = (
                f"assembly_manual_{int(dims.length)}x{int(dims.width)}x{int(dims.height)}"
                f"_{int(time.time())}.md"
            )
        out_path = os.path.join(MANUAL_OUTPUT_DIR, output_filename)

        content = self._build_manual(solution, ir)

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)

        logger.info(f"Assembly instructions generated successfully: {out_path}")
        return content, out_path

    def _build_manual(self, solution: StructureSolution, ir: DesignIntentIR) -> str:
        dims = ir.furniture_base_info.overall_dimensions
        load = ir.furniture_base_info.load_requirement
        category = ir.furniture_base_info.sub_category or ir.furniture_base_info.category
        total_items = solution.total_parts_count
        tools = solution.required_tools or ["Allen wrench"]
        est_min = solution.estimated_assembly_minutes

        parts = []

        # ────────────────────────────────────────────────────────────────
        # 1. Overview of instructions
        # ────────────────────────────────────────────────────────────────
        parts.append(f"""# {category}Assembly instructions

## 1. Overview of instructions

| project | illustrate |
|------|------|
| furniture name | {category} |
| overall size | long{dims.length}cm × Width{dims.width}cm × high{dims.height}cm |
| Overall load-bearing | ≥{load.overall_load}kg |
| Total number of parts | {total_items}pieces |
| Estimated assembly time | about{est_min}minute |
| Tools required | {', '.join(tools)} |

> ⚠️ Notice：All parts are from IKEA standard product lines，Please check the parts list one by one before starting。
""")

        # ────────────────────────────────────────────────────────────────
        # 2. Parts Checklist（Corresponding to BOM）
        # ────────────────────────────────────────────────────────────────
        parts.append("## 2. Parts Checklist\n")
        parts.append("| serial number | IKEA item number | Part name | Classification | Specification | quantity | Check |")
        parts.append("|------|----------|----------|------|------|------|------|")
        for i, item in enumerate(solution.bom_items, 1):
            p = item.part
            spec = p.get_dimension_str() or p.material
            parts.append(
                f"| {i} | {p.ikea_article_number} | {p.part_name} | "
                f"{p.part_category.value} | {spec} | {item.quantity}pieces | ☐ |"
            )
        parts.append(
            "\n> 💡 suggestion：Place the parts one by one on a clean and flat surface according to the list，Make sure nothing is missing before starting assembly.。\n"
        )

        # ────────────────────────────────────────────────────────────────
        # 3. Preparation and safety tips
        # ────────────────────────────────────────────────────────────────
        parts.append(f"""## 3. Preparation and safety tips

### 3.1 Assembly environment requirements
- prepare at least {dims.length + 50:.0f}cm × {dims.width + 50:.0f}cm flat operating area
- Cover the floor with soft mat or cardboard，Prevent the desktop from being scratched during assembly

### 3.2 Tools required
""")
        for tool in tools:
            parts.append(f"- **{tool}**")

        parts.append("""
### 3.3 Safety precautions
- ⚠️ Make sure all screws are tightened in place，Loose screws can cause structural instability
- ⚠️ Do not place heavy objects on the table until assembly is complete
- ⚠️ If you need to tilt the table for operation，Please make sure there is someone to help stabilize you
- ⚠️ All parts are from IKEA，Do not use non-original parts for replacement
- ✅ Please stop operating if you encounter a problem，Read this manual or contact IKEA customer service
""")

        # ────────────────────────────────────────────────────────────────
        # 4. Step-by-step assembly process
        # ────────────────────────────────────────────────────────────────
        parts.append("## 4. Step-by-step assembly process\n")

        steps = self._build_assembly_steps(solution, ir)
        for step in steps:
            parts.append(step)

        # ────────────────────────────────────────────────────────────────
        # 5. Overall structure check
        # ────────────────────────────────────────────────────────────────
        parts.append(f"""## 5. Overall structure check

After assembly is completed，Please check each item according to the following list：

- [ ] **stability check**：Gently push the four corners of the table with your hands，Confirm that there is no obvious shaking
- [ ] **Level check**：Place the level on the table，Make sure the desktop is level（Please adjust the table legs if it is tilted）
- [ ] **Load-bearing test**：Place approx. in the center of the table {min(load.overall_load * 0.5, 30):.0f}kg heavy objects，keep for 5 minutes，Confirm that there is no abnormality in the structure
- [ ] **Screw review**：Use a wrench to double-check that all screws are tightened
- [ ] **Appearance inspection**：Check desktop、Table legs have no obvious scratches、deformation
- [ ] **Parts verification**：Confirm that all parts in the package have been used，No remaining structural parts

### 5.1 Adjustment method
If the desktop is not level：
1. turn the table over，Place the tabletop face down on the cushion
2. Adjusting the table legs on the tilt side（The screwing direction is clockwise=shorten，Counterclockwise=elongation）
3. Or adjust the height knob of the OLOV adjustable table legs

""")

        # ────────────────────────────────────────────────────────────────
        # 6. Disassembly and maintenance
        # ────────────────────────────────────────────────────────────────
        parts.append(f"""## 6. Disassembly and maintenance instructions

### 6.1 Disassembly method
Follow the assembly steps in reverse order：
1. Clear desktop，Turn the table so that the table top is facing down（Place on cushion to protect desktop）
2. Use an Allen wrench to loosen the table leg fixing bolts
3. Rotate the table legs counterclockwise to remove
4. Sort all parts and screws

### 6.2 Routine maintenance
- **Desktop cleaning**：Wipe with dry or slightly damp soft cloth，Do not use corrosive cleaning agents
- **Load-bearing tips**：Daily use does not exceed{load.overall_load}kg，Avoid chronic overloading
- **Looseness inspection**：Check whether the screws are loose every 3-6 months，Tighten immediately if looseness is found

### 6.3 Frequently Asked Questions and Solutions

| question | Possible reasons | solution |
|------|----------|----------|
| table shaking | The screws are not tightened / Table legs are not of equal height | Tighten all screws；Adjust table leg height |
| The desktop is not level | Table legs are inconsistent in height | Adjust the height of each table leg to the same height |
| The screw cannot be tightened | Damaged embedded nut | Contact IKEA customer service for replacement parts |
| The drawer does not open and close smoothly | Slide rails misaligned | Readjust the slide rail position |

---
*This manual is provided by the IKEA furniture parametric design system（CS10）Automatically generated，Parts data comes from IKEA’s public product information。*  
*Please refer to the official product manual provided by IKEA.，If you have any questions, please contact IKEA customer service：400-800-2345（Chinese mainland）*
""")

        return "\n".join(parts)

    def _build_assembly_steps(self, solution: StructureSolution, ir: DesignIntentIR) -> List[str]:
        """Generate detailed step-by-step assembly steps"""
        # Sort components by install_order
        sorted_comps = sorted(solution.components, key=lambda c: c.install_order)

        steps = []
        step_no = 1

        # Basic steps（fixed order）
        # Step 1: Install table legs
        leg_comp = next((c for c in sorted_comps if "table legs" in c.component_name), None)
        if leg_comp:
            leg = leg_comp.matched_part.part
            qty = leg_comp.matched_part.quantity
            steps.append(f"""### step{step_no}：Install table legs

**Parts required：** {leg.part_name} × {qty}strip  
**Tools required：** No tools required（Hand twist）  

**Operation steps：**
1. flip desktop，Place the tabletop face down on the cushion（Prevent scratches）
2. Find the{qty}embedded nut holes（Located at the four corners，About 8cm from the edge）
3. Align the screws at the top of the table legs with the holes，Turn the hand clockwise until tightened

**Check node：** Push each table leg by hand，Confirm there is no looseness，Table legs are perpendicular to the tabletop

> 💡 Easy to make mistakes：Make sure the screw is fully screwed into the nut（hear"Click"until the sound），Prevent table legs from loosening
""")
            step_no += 1

        # Step 2: Install connectors/Fixing bolts（If so）
        conn_comp = next((c for c in sorted_comps if "Connector" in c.component_name), None)
        if conn_comp:
            conn = conn_comp.matched_part.part
            qty = conn_comp.matched_part.quantity
            steps.append(f"""### step{step_no}：Install fixed connectors

**Parts required：** {conn.part_name} × {qty}set  
**Tools required：** Allen wrench  

**Operation steps：**
1. Check the connection between table legs and tabletop，Make sure the bolts are in place
2. Use an Allen wrench to further tighten each connecting bolt
3. Make sure the table legs fit snugly into the tabletop，Seamless

**Check node：** Shake the table legs with your hands，Confirm there is no looseness

""")
            step_no += 1

        # Step 3: put up table
        steps.append(f"""### step{step_no}：put up table

**Operation steps：**
1. After confirming that all table legs are installed securely，1-2 people assist in turning the table upright
2. Place the table at the target location
3. Check if the table is stable（All four table legs touch the floor）

**Check node：** Gently press the four corners of the table with your hands，Confirm there is no warping

""")
        step_no += 1

        # Step 4: Install features（drawer、Routing, etc.）
        func_comps = [c for c in sorted_comps
                      if "Function" in c.component_role or "Function" in c.component_name]
        for fc in func_comps:
            part = fc.matched_part.part
            qty = fc.matched_part.quantity
            if "drawer" in part.part_name or "drawer" in fc.component_name:
                steps.append(f"""### step{step_no}：Place drawer units

**Parts required：** {part.part_name} × {qty}pieces  
**Tools required：** Allen wrench（Assembling the drawer unit itself）  

**Operation steps：**
1. according to{part.part_name}Instructions included: First assemble the drawer unit independently
2. Push the assembled drawer unit into the designated position under the desktop
3. as needed，Use safety ropes or L-shaped corner codes to secure the drawer unit to the desktop（Anti-tipping）

**Check node：** Open each drawer one by one，Confirm that opening and closing is smooth，Load-bearing test：Put about 5kg in each drawer，Confirm normal

""")
            elif "routing" in part.part_name or "Wire" in fc.component_name:
                steps.append(f"""### step{step_no}：Install wire management rails

**Parts required：** {part.part_name} × {qty}pieces  
**Tools required：** Phillips screwdriver  

**Operation steps：**
1. Position the rail in the middle of the lower part of the table，About 10cm from the back edge
2. Secure the rail to the bottom of the tabletop with the screws provided（First gently tighten the positioning，Confirm the position before tightening）
3. Arrange the wires and thread them into the guide rails

**Check node：** Pull rail，Make sure it is firmly fixed，The guide rail does not shake

""")
            step_no += 1

        # Step 5: Install foot pads
        aux_comps = [c for c in sorted_comps if "Auxiliary materials" in c.component_name]
        if aux_comps:
            pad = aux_comps[0].matched_part.part
            steps.append(f"""### step{step_no}：Install floor protection mats

**Parts required：** {pad.part_name} × 4piece  
**Tools required：** No tools required  

**Operation steps：**
1. Tilt the table slightly，Expose the bottom of each table leg
2. Peel off the protective paper on the back of the mat
3. Attach the foot pad to the center of the bottom of the table leg，Press hard for 5 seconds

**Check node：** Make sure all 4 foot pads are firmly attached，When putting it back on the table, the table legs land smoothly on the ground.

""")
            step_no += 1

        # final steps
        steps.append(f"""### step{step_no}：final inspection

**Operation steps：**
1. Place the table in its final position
2. Place a level on the table，Make sure the desktop is level
3. Push the table in all directions with your hands，Confirm that the structure is stable and without shaking
4. Clean assembly area，Store excess small parts and packaging

**✅ Assembly completed！**

""")

        return steps
