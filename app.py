"""
IKEA furniture parametric design system - Streamlit WebUI
Entry file：app.py
Operation mode: streamlit run app.py
"""

import sys
import os
import logging

# Make sure the project root is in the Python path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

# ── Automatically initialize database（if it does not exist）─────────────────────────────────────────────
def _auto_init_db():
    """Automatically detect and initialize the database when WebUI starts，No need to run it manually init_db.py"""
    db_path = os.path.join(PROJECT_ROOT, "data", "ikea_parts.db")
    if not os.path.exists(db_path):
        try:
            sys.path.insert(0, PROJECT_ROOT)
            from data.init_db import init_database
            init_database()
        except Exception as e:
            pass  # If failed，Follow-up get_part_client() A clear error message will be given

_auto_init_db()

import streamlit as st

# ── Basic page configuration ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IKEA Furniture parametric design system | CS10",
    page_icon="🪑",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Lazy loading of heavyweight modules（Accelerate homepage rendering）────────────────────────────────────────
def get_part_client():
    from core.ikea_part_client import IKEAPartClient
    return IKEAPartClient()

def get_structure_reasoner():
    from core.structure_reasoner import StructureReasoner
    client = get_part_client()
    return StructureReasoner(client)

def get_validator():
    from core.engineering_validator import EngineeringValidator
    return EngineeringValidator()

# CADGenerator does not cache，New each time（Contains output path logic）
def get_cad_generator():
    from core.cad_generator import CADGenerator
    return CADGenerator()

def get_manual_generator():
    from core.manual_generator import ManualGenerator
    return ManualGenerator()

logging.basicConfig(level=logging.INFO)

# ── sidebar：System information ──────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c5/Ikea_logo.svg/200px-Ikea_logo.svg.png", width=100)
    st.title("CS10 · furniture design system")
    st.markdown("""
**Core functions**
- 🧠 AIIntent analysis（GLM-4）
- 🔍 IKEA parts library matching
- ✅ Engineering Compliance Verification
- 📐 Parametric CAD generation
- 📋 Assembly instructions generation

---
**data source**：IKEA official public product data（native library）  
**Notice**：Parts prices are subject to the official website
""")

    st.markdown("---")
    try:
        client = get_part_client()
        count = client.get_parts_count()
        st.success(f"✅ Parts library is ready（{count}kind of parts）")
    except Exception as e:
        st.error(f"❌ Parts library initialization failed: {e}\nPlease run first `python3 data/init_db.py`")
        st.stop()

# ── Main page title ────────────────────────────────────────────────────────────────
st.title("🪑 IKEA furniture parametric design system")
st.markdown(
    "Based on IKEA official standard parts library，From design intent to manufacturable solution**End-to-end engineering generation system**"
)
st.markdown("---")

# ── input area ────────────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("📝 Design requirement input")

    input_mode = st.radio(
        "Input method",
        ["natural language description", "Fill in structured parameters", "AI Assistant conversation"],
        horizontal=True,
    )

    user_input_text = ""

    if input_mode == "AI Assistant conversation":
        if "messages" not in st.session_state:
            st.session_state.messages = []

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Describe your furniture needs（For example：white desk，Bearing capacity 50kg...）"):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            user_input_text = prompt

    elif input_mode == "natural language description":
        user_input_text = st.text_area(
            "Please describe your furniture design needs in natural language",
            placeholder=(
                "For example：I want a home desk with a length of 120cm, a width of 60cm and a height of 75cm，"
                "Solid wood particle board for main body，The overall load-bearing capacity is not less than 80kg，with 1 drawer，"
                "Removable，rounded table top，Use IKEA standard parts，One person can complete assembly"
            ),
            height=150,
        )
    else:
        # Structured parameter form
        with st.form("structured_input"):
            c1, c2, c3 = st.columns(3)
            with c1:
                length = st.number_input("table length (cm)", min_value=60.0, max_value=300.0, value=120.0, step=5.0)
            with c2:
                width = st.number_input("table width (cm)", min_value=40.0, max_value=150.0, value=60.0, step=5.0)
            with c3:
                height = st.number_input("table height (cm)", min_value=50.0, max_value=120.0, value=75.0, step=1.0)

            c4, c5 = st.columns(2)
            with c4:
                material = st.selectbox(
                    "Main body material",
                    ["solid wood particle board", "solid wood（beech）", "tempered glass"],
                )
            with c5:
                load = st.number_input("Overall load-bearing requirements (kg)", min_value=20.0, max_value=300.0, value=80.0, step=10.0)

            sub_cat = st.selectbox(
                "table type",
                ["desk", "computer desk", "dining table", "desk", "work table"],
            )

            funcs = st.multiselect(
                "Functional requirements（Multiple selections possible）",
                ["with drawer", "Wiring holes/Wire management", "adjustable height", "Removable"],
            )
            constraints = st.multiselect(
                "structural constraints（Multiple selections possible）",
                ["4table legs", "rounded table top", "White", "black"],
            )
            asm_reqs = st.multiselect(
                "Assembly constraints（Multiple selections possible）",
                ["No professional tools required", "One person can complete assembly"],
            )

            submitted = st.form_submit_button("Generate design solutions", type="primary")

        if submitted:
            func_parts = [f"bring{f}" if not f.startswith("bring") else f for f in funcs]
            user_input_text = (
                f"I want a long one{length}cmWidth{width}cmhigh{height}cmof{sub_cat}，"
                f"For main body{material}，The overall load-bearing capacity is not less than{load}kg，"
                + ("，".join(func_parts) + "，" if func_parts else "")
                + ("，".join(constraints) + "，" if constraints else "")
                + ("，".join(asm_reqs) + "，" if asm_reqs else "")
                + "Use IKEA standard parts"
            )

with col2:
    st.subheader("ℹ️ IKEA parts library coverage")
    st.markdown("""
**Desktop series**
- LINNMON Limon：100×60、120×60、150×75cm，solid wood particle board
- GERTON Girton：155×75cm，solid beech

**Table leg series**
- ADILS Addis：70cmfixed height，Steel
- OLOV Orlov：60-90cmadjustable，Steel
- CAPITA Cabida：10cm，Stainless steel

**Functional parts**
- ALEX Alex：Drawer unit（36cmWidth）
- SIGNUM signham：Wire Management Rails

**Connector & Auxiliary materials**
- FIXA Fixa：screw set、foot pads
""")
    st.info("💡 Parts data is based on public information on IKEA’s official website。If there are any changes, please refer to the official website（ikea.cn）Subject to。")

# ── Generate button（Only displayed in natural language mode）────────────────────────────────────────────
if input_mode == "natural language description":
    run_btn = st.button("🚀 Generate design solutions", type="primary", disabled=not user_input_text.strip())
elif input_mode == "AI Assistant conversation":
    run_btn = bool(user_input_text.strip())
else:
    run_btn = submitted and bool(user_input_text.strip())

st.markdown("---")

# ── Main process ────────────────────────────────────────────────────────────────────
if run_btn and user_input_text.strip():
    from utils.error_utils import format_error_for_user

    # status tracking
    progress = st.progress(0, text="In preparation...")
    status_area = st.empty()

    # Session stateStore results
    if "result" not in st.session_state:
        st.session_state.result = {}

    try:
        # ── Step 1: Analyze design intent ─────────────────────────────────────────
        progress.progress(10, text="🧠 Parsing design intent（GLM-4）...")
        status_area.info("AI is being called to analyze your design requirements，Please wait（About 10-20 seconds）...")

        from core.intent_parser import parse_design_intent
        ir = parse_design_intent(user_input_text)

        progress.progress(30, text="✅ Design intent analysis completed")
        st.session_state.result["ir"] = ir

        # Display analysis results
        with st.expander("📋 Design intent analysis results（Foldable）", expanded=True):
            st.success(f"✅ Parsing completed：{ir.to_summary()}")
            col_a, col_b = st.columns(2)
            with col_a:
                st.json({
                    "furniture type": ir.furniture_base_info.category,
                    "subtype": ir.furniture_base_info.sub_category,
                    "size": {
                        "long": f"{ir.furniture_base_info.overall_dimensions.length}cm",
                        "Width": f"{ir.furniture_base_info.overall_dimensions.width}cm",
                        "high": f"{ir.furniture_base_info.overall_dimensions.height}cm",
                    },
                    "Main body material": ir.furniture_base_info.main_material,
                    "Load-bearing requirements": f"{ir.furniture_base_info.load_requirement.overall_load}kg",
                })
            with col_b:
                st.json({
                    "Functional requirements": [f.function_name for f in ir.functional_requirements],
                    "structural constraints": ir.structural_constraints.special_constraints,
                    "Assembly constraints": ir.assembly_constraints.special_requirements,
                    "color requirements": ir.extended_params.color_requirement or "not specified",
                })

        # ── Step 2: parts matching ─────────────────────────────────────────────
        progress.progress(45, text="🔍 Matching IKEA parts from parts library...")
        status_area.info("Retrieving matching parts from IKEA parts database...")

        reasoner = get_structure_reasoner()
        solution = reasoner.reason(ir)
        st.session_state.result["solution"] = solution

        progress.progress(60, text="✅ Part matching completed")

        # ── Step 3: Project verification ─────────────────────────────────────────────
        progress.progress(65, text="✅ Engineering compliance check in progress...")
        status_area.info("Load bearing in progress、size、assembly、Full-dimensional verification of material compatibility...")

        validator = get_validator()
        report = validator.validate(solution, ir)
        st.session_state.result["report"] = report

        if not report.passed:
            progress.progress(70, text="❌ Project verification failed")
            st.error("## ❌ Project verification failed，Please adjust design parameters")
            for item in report.failed_items:
                st.error(f"• {item}")
            st.warning("**Modification suggestions：**")
            for sug in report.suggestions:
                st.info(f"💡 {sug}")
            st.stop()

        progress.progress(75, text="✅ All engineering verification passed")
        with st.expander("🔧 Engineering verification report", expanded=False):
            st.success("✅ All verification passed")
            col1v, col2v = st.columns(2)
            with col1v:
                st.markdown(f"- {'✅' if report.load_check else '❌'} Load-bearing verification")
                st.markdown(f"- {'✅' if report.dimension_check else '❌'} Size matching check")
            with col2v:
                st.markdown(f"- {'✅' if report.assembly_check else '❌'} Assemblyability check")
                st.markdown(f"- {'✅' if report.material_check else '❌'} Material compatibility check")

        # ── Step 4: Generate BOM ──────────────────────────────────────────────
        progress.progress(80, text="📋 Generating BOM list of materials...")
        status_area.info("Generating standardized bill of materials...")

        from utils.data_utils import generate_bom
        bom_md, bom_json, bom_md_path, bom_json_path = generate_bom(solution, ir)
        st.session_state.result["bom_md"] = bom_md
        st.session_state.result["bom_json"] = bom_json

        # ── Step 5: Generate CAD ──────────────────────────────────────────────
        progress.progress(85, text="📐 Generating parametric CAD files（STEPFormat）...")
        status_area.info("Using CadQuery to generate a 3D model，Slow first run（About 30-60 seconds）...")

        cad_gen = get_cad_generator()
        cad_result = cad_gen.generate(solution, ir)
        st.session_state.result["cad"] = cad_result

        # ── Step 6: Generate assembly instructions ───────────────────────────────────────
        progress.progress(93, text="📖 Generating assembly instructions...")
        status_area.info("Generating standardized assembly instructions...")

        manual_gen = get_manual_generator()
        manual_content, manual_path = manual_gen.generate(solution, ir)
        st.session_state.result["manual"] = manual_content
        st.session_state.result["manual_path"] = manual_path

        progress.progress(100, text="✅ All generated！")
        status_area.success("🎉 All deliverables generated！")

        if input_mode == "AI Assistant conversation":
            msg = "✅ Design plan has been generated！Please view the BOM below、CADDocumentation and assembly instructions。"
            with st.chat_message("assistant"):
                st.markdown(msg)
            if len(st.session_state.messages) == 0 or st.session_state.messages[-1]["content"] != msg:
                st.session_state.messages.append({"role": "assistant", "content": msg})

    except ValueError as e:
        progress.progress(0, text="")
        st.error(format_error_for_user(e))
        st.stop()
    except RuntimeError as e:
        progress.progress(0, text="")
        st.error(format_error_for_user(e))
        st.stop()
    except Exception as e:
        progress.progress(0, text="")
        st.error(format_error_for_user(e))
        st.stop()

# ── Show deliverables ─────────────────────────────────────────────────────────────────
if st.session_state.get("result", {}).get("bom_md"):
    result = st.session_state.result
    solution = result.get("solution")
    ir = result.get("ir")

    st.header("📦 Three core deliverables")

    tab1, tab2, tab3 = st.tabs(["📋 BOMbill of materials", "📐 CADdesign files", "📖 Assembly instructions"])

    # ── Tab 1: BOM ──────────────────────────────────────────────────────
    with tab1:
        st.markdown(result["bom_md"])
        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button(
                "⬇️ download BOM Markdown",
                data=result["bom_md"].encode("utf-8"),
                file_name="bom.md",
                mime="text/markdown",
            )
        with col_dl2:
            st.download_button(
                "⬇️ download BOM JSON",
                data=result["bom_json"].encode("utf-8"),
                file_name="bom.json",
                mime="application/json",
            )

    # ── Tab 2: CAD ──────────────────────────────────────────────────────
    with tab2:
        cad = result.get("cad", {})
        step_path = cad.get("step_file_path", "")

        if step_path and os.path.exists(step_path):
            st.success(f"✅ STEPFile generated successfully")
            with open(step_path, "rb") as f:
                st.download_button(
                    "⬇️ download STEP document（AutoCAD available/SolidWorks/Fusion360Open）",
                    data=f.read(),
                    file_name=os.path.basename(step_path),
                    mime="application/octet-stream",
                )

        st.markdown(cad.get("assembly_tree", ""))
        st.markdown("---")
        st.markdown(cad.get("param_table", ""))

    # ── Tab 3: Assembly instructions ────────────────────────────────────────────────
    with tab3:
        st.markdown(result.get("manual", ""))
        st.download_button(
            "⬇️ Download assembly instructions Markdown",
            data=result["manual"].encode("utf-8"),
            file_name="assembly_manual.md",
            mime="text/markdown",
        )
