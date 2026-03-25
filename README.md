# IKEA Furniture parametric design system（CS10）

Based on IKEA official standard parts library，From user design intent to manufacturable furniture solutions**End-to-end engineering generation system**。

## System functions

1. **AIIntent analysis**：Use GLM-4 to analyze natural language design requirements，Generate structured design intent（DesignIntentIR）
2. **IKEA parts matching**：From local SQLite repository（Based on IKEA official public data）Retrieve matching parts，**Don’t make up any data**
3. **Engineering Compliance Verification**：load bearing、size、Assemblability、Full-dimensional quantitative verification of material compatibility
4. **Parametric CAD generation**：Use CadQuery to generate a 3D model in STEP format，AutoCAD available/SolidWorks/Fusion360Open
5. **BOMbill of materials**：Standardized Markdown+JSONFormat bill of materials
6. **Assembly instructions**：Step-by-step Markdown format assembly guide

## Environmental requirements

- Python 3.9+（macOS/Linux/Windows）
- About 500MB disk space（CadQueryDependence is large）

## quick start

### 1. clone/Download project

```bash
cd ikea-furniture-generative-system
```

### 2. Install dependencies（It is recommended to use a virtual environment，Avoid polluting the global environment）

It is recommended to create and activate a virtual environment first：
```bash
# Create a virtual environment
python3 -m venv venv

# Activate virtual environment (macOS / Linux)
source venv/bin/activate
# Windows Users please use: venv\Scripts\activate
```

After activating the virtual environment，Install required dependencies：
```bash
pip install -r requirements.txt
# If the installation fails due to network reasons etc.，Can be executed manually：
# pip install zhipuai pydantic streamlit pandas requests httpx python-dotenv Jinja2 cadquery
```

### 3. Initialize parts database

```bash
python3 data/init_db.py
```

Output example：
```
✅ Database initialization completed：.../data/ikea_parts.db
   total insertion 18 Part data
```

### 4. Start WebUI

```bash
cd ikea-furniture-generative-system
streamlit run app.py
```

Browser access：http://localhost:8501

### 5. Run integration tests（Optional）

```bash
PYTHONPATH=. python3 tests/test_end2end.py
```

## Project structure

```
ikea-furniture-generative-system/
├── README.md
├── requirements.txt
├── app.py                       # Streamlit WebUI main entrance
├── config/
│   ├── api_config.py            # Wisdom spectrum AI & Database configuration
│   ├── constraint_config.py     # Project verification threshold configuration
│   └── part_category_config.py  # Part classification and matching rules
├── core/
│   ├── intent_parser.py         # Design intent analysis（GLM-4）
│   ├── ikea_part_client.py      # IKEA parts database access
│   ├── structure_reasoner.py    # Structural reasoning and part matching
│   ├── engineering_validator.py # Engineering Compliance Verification
│   ├── cad_generator.py         # STEPFormat CAD generation
│   └── manual_generator.py      # Assembly instructions generation
├── models/
│   ├── design_intent.py         # DesignIntentIR data structure
│   ├── part_model.py            # Part data structure
│   └── structure_model.py       # Structural scheme data structure
├── utils/
│   ├── data_utils.py            # BOMBuild tools
│   └── error_utils.py           # Error handling tools
├── data/
│   ├── init_db.py               # Database initialization script
│   └── ikea_parts.db            # Local parts database（Run init_db.pygenerate）
├── tests/
│   └── test_end2end.py          # Integration testing
└── output/
    ├── bom/                     # BOMoutput file
    ├── cad/                     # STEPFile output
    └── manual/                  # Assembly instructions output
```

## Supported IKEA parts

| series | product | Specification |
|------|------|------|
| LINNMON Limon | desktop（White/dark brown） | 100×60、120×60、150×75cm，solid wood particle board |
| GERTON Girton | desktop | 155×75cm，solid beech |
| ADILS Addis | table legs | 70cmfixed height，Steel |
| OLOV Orlov | Adjustable table legs | 60-90cmAdjustable，Steel |
| CAPITA Cabida | table legs | 10cm，Stainless steel |
| ALEX Alex | Drawer unit | 36cmWidth，5drawer |
| SIGNUM signham | Wire management | 70cmguide |
| FIXA Fixa | foot pads/screw | Various |

> ⚠️ **Data description**：Part name、Material、Dimensions are based on product information published on IKEA’s official website。Item number and price[IKEA official website（ikea.cn）](https://www.ikea.cn)The latest data shall prevail。

## Load-bearing constraints description

The system uses 1.2×Safety redundancy coefficient for load-bearing verification：
- LINNMONDesktop rated 50kg → highest support**41kg**design requirements
- GERTONDesktop rated 75kg → highest support**62kg**design requirements
- If higher load bearing is required，It is recommended to use commercial grade customized desktop

## Configuration instructions

All configuration items are in `config/` under directory：
- `api_config.py`：Wisdom spectrum AI API Key（Configured by default）、Database path
- `constraint_config.py`：safety factor、Engineering verification thresholds such as dimensional tolerances
- `part_category_config.py`：furniture structure template、Feature mapping rules

## technology stack

| module | technology |
|------|------|
| AIIntent analysis | Wisdom spectrum AI GLM-4-Flash |
| data storage | SQLite |
| Data verification | Pydantic v2 |
| CADgenerate | CadQuery 2.x（STEPFormat） |
| WebUI | Streamlit |
| Data processing | Pandas |

## license

This project is COMP5703 CS10 Course Project，For academic research only。Parts data is quoted from IKEA official public information，Copyright belongs to IKEA。
