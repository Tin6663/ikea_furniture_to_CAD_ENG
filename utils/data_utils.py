"""
BOMChecklist generation tool
"""

import os
import json
import time
import logging
from models.structure_model import StructureSolution
from models.design_intent import DesignIntentIR
from config.api_config import BOM_OUTPUT_DIR

logger = logging.getLogger(__name__)


def generate_bom(solution: StructureSolution, ir: DesignIntentIR) -> tuple:
    """
    Generate standardized BOM list（Markdownsheet + JSONstructured data）
    return: (md_text, json_text, md_path, json_path)
    """
    os.makedirs(BOM_OUTPUT_DIR, exist_ok=True)
    dims = ir.furniture_base_info.overall_dimensions
    ts = int(time.time())
    md_path = os.path.join(BOM_OUTPUT_DIR, f"bom_{int(dims.length)}x{int(dims.width)}x{int(dims.height)}_{ts}.md")
    json_path = md_path.replace(".md", ".json")

    md_lines = [
        f"# bill of materials（BOM）\n",
        f"**furniture type**: {ir.furniture_base_info.sub_category or ir.furniture_base_info.category}  ",
        f"**overall size**: {dims.length}×{dims.width}×{dims.height}cm  ",
        f"**Main body material**: {ir.furniture_base_info.main_material}  ",
        f"**Load-bearing requirements**: ≥{ir.furniture_base_info.load_requirement.overall_load}kg  \n",
        "| serial number | IKEA item number | Part name | Classification | Specifications | quantity | Assembly position | Match basis | reference price |",
        "|------|----------|----------|------|----------|------|----------|----------|----------|",
    ]

    bom_json = []
    serial = 1
    for item in solution.bom_items:
        p = item.part
        spec = p.get_dimension_str()
        if p.material:
            spec += f" | {p.material}"
        if p.max_load_kg:
            spec += f" | load bearing{p.max_load_kg}kg"
        price_str = f"¥{p.price_cny:.0f}" if p.price_cny else "—"

        md_lines.append(
            f"| {serial} | {p.ikea_article_number} | {p.part_name} | "
            f"{p.part_category.value} | {spec} | {item.quantity}pieces | "
            f"{item.assembly_position} | {item.matching_basis[:40]}... | {price_str} |"
            if len(item.matching_basis) > 40
            else
            f"| {serial} | {p.ikea_article_number} | {p.part_name} | "
            f"{p.part_category.value} | {spec} | {item.quantity}pieces | "
            f"{item.assembly_position} | {item.matching_basis} | {price_str} |"
        )

        bom_json.append({
            "part_serial_number": serial,
            "ikea_part_id": p.part_id,
            "ikea_article_number": p.ikea_article_number,
            "part_name": p.part_name,
            "part_category": p.part_category.value,
            "specification": spec,
            "quantity": item.quantity,
            "assembly_position": item.assembly_position,
            "matching_basis": item.matching_basis,
            "acquisition_channel": f"IKEA official website {p.ikea_url}" if p.ikea_url else "IKEA store",
            "price_cny": p.price_cny,
            "max_load_kg": p.max_load_kg,
        })
        serial += 1

    # summary row
    total_price = sum(
        (item.part.price_cny or 0) * item.quantity for item in solution.bom_items
    )
    total_qty = sum(item.quantity for item in solution.bom_items)
    md_lines.append(f"\n**Total number of parts**: {total_qty}pieces  ")
    md_lines.append(f"**Total reference price of parts**: ¥{total_price:.0f}（Based on IKEA’s official current price）  ")
    md_lines.append("\n> ⚠️ All parts are from the official IKEA product line。Prices and product specifications can be found on the IKEA official website（ikea.cn）The latest information shall prevail。")

    md_text = "\n".join(md_lines)
    json_text = json.dumps(bom_json, ensure_ascii=False, indent=2)

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text)
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(json_text)

    logger.info(f"BOMGeneration completed: {md_path}")
    return md_text, json_text, md_path, json_path
