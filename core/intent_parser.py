"""
Design intent analysis module
Responsibilities：Call Zhipu AI GLM-4Parse user natural language input，Generate standardized DesignIntentIR
in principle：LLMOnly information extraction and structuring，No part data is generated
"""

import json
import logging
import time
from typing import Optional
from zhipuai import ZhipuAI
from models.design_intent import (
    DesignIntentIR, FurnitureBaseInfo, OverallDimensions,
    LoadRequirement, FunctionalRequirement, StructuralConstraints,
    AssemblyConstraints, ExtendedParams
)
from config.api_config import ZHIPU_API_KEY, ZHIPU_MODEL, ZHIPU_MAX_TOKENS, ZHIPU_TEMPERATURE, LLM_MAX_RETRIES

logger = logging.getLogger(__name__)

# System prompt words for intent resolution（Strictly constrain output formats）
INTENT_PARSE_SYSTEM_PROMPT = """You are a professional interpreter of furniture design intent。
your task：From the user’s natural language input，Accurately extract furniture design parameters，Output in strict JSON format。

【Strict requirements】
1. Extract only information explicitly stated by the user，Don’t guess or complete what the user didn’t say
2. Use null for missing fields，Don't fill in default values ​​yourself
3. Must output legal JSON，No explanatory text
4. All values ​​must be of numeric type，Do not bring unit string

【Output format】
{
  "category": "Furniture category（like：table）",
  "sub_category": "Subcategory（like：computer desk、desk、dining table），Empty string if user did not specify",
  "length_cm": number or null,
  "width_cm": number or null,
  "height_cm": number or null,
  "main_material": "Main body material，like：solid wood particle board、solid wood、tempered glass，If not specified, it is null",
  "overall_load_kg": number or null（Overall load-bearing requirement kg）,
  "functional_requirements": [
    {"name": "Function name", "desc": "describe", "params": {}}
  ],
  "structure_type": "Structure type，like：4leg frame，If not specified, it is an empty string.",
  "component_list": ["desktop", "table legs", ...],
  "special_constraints": ["rounded table top", "Removable", ...],
  "tool_requirement": "Tool requirements，like：No professional tools required，If not specified, it is an empty string.",
  "assembly_difficulty": "Simple/medium/complex，Judge based on functional complexity",
  "special_assembly_requirements": ["One person can complete assembly", ...],
  "color": "color，If not specified, it is null.",
  "budget_cny": number or null（Budget，Yuan）,
  "missing_required_fields": ["Missing list of required fields，Such as length_cm、main_materialwait"]
}

【Furniture category identification rules】
- table related：computer desk、desk、dining table、desk、work table → categoryunified as"table"
- The current system only supports table categories"""


def parse_design_intent(user_input: str) -> DesignIntentIR:
    """
    Parse user input，Generate standardized DesignIntentIR
    
    parameter:
        user_input: Natural language description or structured input from the user
    return:
        DesignIntentIR: Standardized Design Intent Data Structure
    abnormal:
        ValueError: Thrown when user input is missing a required field，msgContains missing field hints in
        RuntimeError: LLM APIThrows when the call fails
    """
    client = ZhipuAI(api_key=ZHIPU_API_KEY)

    # LLM call with retry
    last_error = None
    for attempt in range(LLM_MAX_RETRIES):
        try:
            logger.info(f"Call GLM-4 to parse the intent（No.{attempt+1}Second-rate）")
            response = client.chat.completions.create(
                model=ZHIPU_MODEL,
                messages=[
                    {"role": "system", "content": INTENT_PARSE_SYSTEM_PROMPT},
                    {"role": "user", "content": f"Please analyze the following furniture design requirements：\n{user_input}"}
                ],
                max_tokens=ZHIPU_MAX_TOKENS,
                temperature=ZHIPU_TEMPERATURE,
            )
            raw_content = response.choices[0].message.content.strip()
            break
        except Exception as e:
            last_error = e
            logger.warning(f"LLMcall failed（No.{attempt+1}Second-rate）: {e}")
            if attempt < LLM_MAX_RETRIES - 1:
                time.sleep(2 ** attempt)  # exponential backoff
    else:
        raise RuntimeError(f"LLM APIcall failed（Retried{LLM_MAX_RETRIES}Second-rate）: {last_error}")

    # Parse JSON output
    parsed = _extract_json(raw_content)
    if parsed is None:
        raise RuntimeError(f"LLMThe return format is illegal，Unable to parse JSON。raw output: {raw_content[:300]}")

    # Check for missing required fields
    missing = parsed.get("missing_required_fields", [])
    critical_missing = []
    if not parsed.get("length_cm"):
        critical_missing.append("length_cm（table length，Unit cm）")
    if not parsed.get("width_cm"):
        critical_missing.append("width_cm（table width，Unit cm）")
    if not parsed.get("height_cm"):
        critical_missing.append("height_cm（table height，Unit cm）")
    if not parsed.get("main_material"):
        critical_missing.append("main_material（Main body material）")
    if not parsed.get("overall_load_kg"):
        critical_missing.append("overall_load_kg（Overall load-bearing requirements，Unit kg）")

    if critical_missing:
        raise ValueError(
            f"The following required parameters are missing，Please add and resubmit：\n" +
            "\n".join(f"  • {f}" for f in critical_missing)
        )

    # BuildDesignIntentIR
    return _build_ir(user_input, parsed)


def _extract_json(text: str) -> Optional[dict]:
    """Extract JSON from LLM output，Handle possible markdown code blocks"""
    # Remove markdown code block tags
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()
    # Remove possible prefix literals
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == 0:
        return None
    try:
        return json.loads(text[start:end])
    except json.JSONDecodeError as e:
        logger.error(f"JSONParsing failed: {e}\noriginal text: {text[:500]}")
        return None


def _build_ir(raw_input: str, parsed: dict) -> DesignIntentIR:
    """Construct the parsed dict into DesignIntentIR"""
    # Feature requirements list
    func_reqs = []
    for f in parsed.get("functional_requirements") or []:
        func_reqs.append(FunctionalRequirement(
            function_name=f.get("name") or "",
            function_desc=f.get("desc") or "",
            constraint_params=f.get("params") or {},
        ))

    # structural constraints
    struct = StructuralConstraints(
        structure_type=parsed.get("structure_type") or "frame type",
        component_list=parsed.get("component_list") or ["desktop", "table legs", "Connector"],
        special_constraints=parsed.get("special_constraints") or [],
    )

    # Assembly constraints
    assembly = AssemblyConstraints(
        tool_requirement=parsed.get("tool_requirement") or "common household tools",
        assembly_difficulty=parsed.get("assembly_difficulty") or "Simple",
        special_requirements=parsed.get("special_assembly_requirements") or [],
    )

    # Extended parameters
    extended = ExtendedParams(
        color_requirement=parsed.get("color"),
        budget_constraint=parsed.get("budget_cny"),
    )

    ir = DesignIntentIR(
        raw_input=raw_input,
        furniture_base_info=FurnitureBaseInfo(
            category=parsed.get("category") or "table",
            sub_category=parsed.get("sub_category") or "",
            overall_dimensions=OverallDimensions(
                length=float(parsed["length_cm"]),
                width=float(parsed["width_cm"]),
                height=float(parsed["height_cm"]),
            ),
            main_material=parsed["main_material"],
            load_requirement=LoadRequirement(
                overall_load=float(parsed.get("overall_load_kg", 50)),
            ),
        ),
        functional_requirements=func_reqs,
        structural_constraints=struct,
        assembly_constraints=assembly,
        extended_params=extended,
    )
    return ir
