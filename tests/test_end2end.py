#!/usr/bin/env python3
"""
Core pipeline integration testing（LLM is not called，Construct IR directly）
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.design_intent import (
    DesignIntentIR, FurnitureBaseInfo, OverallDimensions, LoadRequirement,
    FunctionalRequirement, StructuralConstraints, AssemblyConstraints, ExtendedParams
)
from core.ikea_part_client import IKEAPartClient
from core.structure_reasoner import StructureReasoner
from core.engineering_validator import EngineeringValidator
from utils.data_utils import generate_bom
from core.manual_generator import ManualGenerator

def test_pipeline():
    print("=== Core pipeline integration testing ===\n")

    # For construction testing DesignIntentIR
    ir = DesignIntentIR(
        raw_input="test input：120x60x75cmdesk",
        furniture_base_info=FurnitureBaseInfo(
            category="table",
            sub_category="desk",
            overall_dimensions=OverallDimensions(length=120, width=60, height=75),
            main_material="solid wood particle board",
            load_requirement=LoadRequirement(overall_load=40),  # 40kg: LINNMON 50kg / 1.2safety factor = 41.7kg，40kgCan pass verification
        ),
        functional_requirements=[
            FunctionalRequirement(
                function_name="drawer",
                function_desc="Bring a drawer for storage",
                constraint_params={"count": 1}
            )
        ],
        structural_constraints=StructuralConstraints(
            structure_type="4leg frame",
            component_list=["desktop", "table legs", "Connector"],
            special_constraints=["rounded table top"],
        ),
        assembly_constraints=AssemblyConstraints(
            tool_requirement="No professional tools required",
            assembly_difficulty="Simple",
            special_requirements=["No professional tools required", "One person can complete assembly"],
        ),
    )
    print(f"1. IRBuild successful: {ir.to_summary()}")

    # Parts library client
    client = IKEAPartClient()
    print(f"2. Parts library loading: {client.get_parts_count()}kind of parts")

    # structural reasoning
    reasoner = StructureReasoner(client)
    solution = reasoner.reason(ir)
    print(f"3. Structural reasoning completed: {len(solution.bom_items)}Class parts")
    for item in solution.bom_items:
        print(f"   - {item.assembly_position}: {item.part.part_name} x{item.quantity}")

    # Project verification
    validator = EngineeringValidator()
    report = validator.validate(solution, ir)
    print(f"4. Project verification: {'pass ✅' if report.passed else 'failed ❌'}")
    if not report.passed:
        for f in report.failed_items:
            print(f"   FAIL: {f}")
        return False

    # BOMgenerate
    bom_md, bom_json, bom_path, json_path = generate_bom(solution, ir)
    print(f"5. BOMgenerate: {bom_path}")

    # Assembly instructions generation
    manual_gen = ManualGenerator()
    content, manual_path = manual_gen.generate(solution, ir)
    print(f"6. Assembly instructions: {manual_path}")

    print("\n=== All tests passed ===")
    print(f"   Total number of parts: {solution.total_parts_count}pieces")
    print(f"   total reference price: ¥{solution.total_price_cny}")
    print(f"   Estimated assembly time: {solution.estimated_assembly_minutes}minute")
    return True


if __name__ == "__main__":
    success = test_pipeline()
    sys.exit(0 if success else 1)
