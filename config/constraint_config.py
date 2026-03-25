"""
Project verification rule configuration
All thresholds can be modified in this file，No need to change business logic code
"""

# ============================================================
# Load-bearing verification configuration
# ============================================================
LOAD_SAFETY_FACTOR = 1.2          # safety redundancy factor：The actual load-bearing capacity must be≥required value×1.2
MIN_LEG_LOAD_KG = 20.0            # Minimum load-bearing requirements for a single table leg（kg）

# ============================================================
# Size match verification configuration
# ============================================================
DIMENSION_TOLERANCE_CM = 0.5      # Overall dimensional deviation tolerance（cm）
CONNECTOR_THICKNESS_TOLERANCE_MM = 2.0  # Connectors adapted to plate thickness tolerances（mm）

# ============================================================
# Assemblability check configuration
# ============================================================
MAX_ASSEMBLY_MINUTES_SINGLE_PERSON = 180  # Maximum acceptable assembly time for one person（minute）
MIN_CLEARANCE_CM = 2.0            # Minimum operating distance for parts installation（cm）

# ============================================================
# Material Compatibility Rules
# Format: {Material A: [List of compatible connector materials]}
# ============================================================
MATERIAL_COMPATIBILITY = {
    "solid wood particle board": ["steel", "Stainless steel", "zinc alloy", "nylon", "plastic"],
    "solid wood": ["steel", "Stainless steel", "brass", "zinc alloy"],
    "tempered glass": ["steel", "Stainless steel", "Aluminum alloy"],
    "steel": ["steel", "Stainless steel", "zinc alloy"],
    "Stainless steel": ["steel", "Stainless steel", "zinc alloy"],
    "birch": ["steel", "Stainless steel", "brass", "zinc alloy"],
    "bamboo": ["steel", "Stainless steel", "brass"],
}

# ============================================================
# Supported furniture categories（Current version）
# ============================================================
SUPPORTED_CATEGORIES = ["table", "computer desk", "desk", "dining table", "desk", "work table"]

# ============================================================
# Tool constraint mapping
# ============================================================
PROFESSIONAL_TOOLS = ["electric drill", "welder", "table saw", "Angle grinder"]  # regarded as"Professional tools"，If the user requires no professional tools, check this item
COMMON_TOOLS = ["Phillips screwdriver", "Slotted screwdriver", "Allen wrench", "hammer", "Rubber hammer"]
