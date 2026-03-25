"""
Part classification and retrieval rule configuration
Define standard fields for each category of parts、Search priority、Matching rules
"""

# Furniture structure disassembly template（by category）
# each entry: {Component name: {Role, Parts classification, Is it required?, quantity rule, Search priority fields}}
FURNITURE_STRUCTURE_TEMPLATES = {
    "table": [
        {
            "component": "desktop",
            "role": "main bearing surface",
            "part_category": "sheet metal parts",
            "required": True,
            "quantity": 1,
            "search_fields": ["length_cm", "width_cm", "material", "max_load_kg"],
            "install_order": 3,
        },
        {
            "component": "table legs",
            "role": "vertical support",
            "part_category": "Structural parts",
            "required": True,
            "quantity": 4,  # Default 4 table legs，Can be overridden by design intent
            "search_fields": ["height_cm", "material", "max_load_kg", "adjustable"],
            "install_order": 1,
        },
        {
            "component": "Connector",
            "role": "Parts connection and fixation",
            "part_category": "Connector",
            "required": True,
            "quantity": 8,  # default，Adjust according to actual parts matching
            "search_fields": ["compatible_thickness_mm", "material"],
            "install_order": 2,
        },
        {
            "component": "foot pads",
            "role": "Bottom anti-skid protection",
            "part_category": "Auxiliary materials",
            "required": False,
            "quantity": 4,
            "search_fields": ["material"],
            "install_order": 4,
        },
    ]
}

# Feature mapping：User functional requirements keywords -> Corresponding parts classification and search conditions
FUNCTION_PART_MAPPING = {
    "drawer": {
        "part_category": "Functional parts",
        "keywords": ["drawer", "drawer"],
        "search_fields": ["width_cm", "height_cm", "material"],
    },
    "Wiring holes": {
        "part_category": "Functional parts",
        "keywords": ["routing", "wire hole", "cable"],
        "search_fields": ["material"],
    },
    "adjustable height": {
        "part_category": "Structural parts",
        "keywords": ["Adjustable", "adjustable", "lifting"],
        "search_fields": ["adjustable", "adjust_range_cm"],
    },
    "pulley": {
        "part_category": "Functional parts",
        "keywords": ["pulley", "casters", "caster"],
        "search_fields": ["material", "max_load_kg"],
    },
}

# Material retrieval keyword standardized mapping
MATERIAL_KEYWORD_MAP = {
    "solid wood particle board": ["particle board", "particleboard", "solid wood particles", "particle board", "particleboard"],
    "solid wood": ["solid wood", "solid wood", "solid beech", "solid wood"],
    "birch": ["birch", "birch", "white birch"],
    "tempered glass": ["tempered glass", "tempered glass", "Glass"],
    "steel": ["steel", "steel", "carbon steel"],
    "Stainless steel": ["Stainless steel", "stainless steel"],
    "Aluminum alloy": ["Aluminum alloy", "aluminum", "aluminium"],
}
