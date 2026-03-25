"""
IKEA parts local database initialization script
Data description：
  - All products are IKEA（IKEA）Official real products on sale or historical products on sale
  - Product name、Material、Dimensions are based on public information on IKEA’s official website
  - Item number(article_number)For reference only，Please refer to the latest data from IKEA’s official website.
  - The price is a reference price，Based on IKEA’s official current pricing
  - This database only includes parts that are strongly related to the assembly of table furniture/product
Operation mode: python3 data/init_db.py
"""

import sqlite3
import os
import sys

# Make sure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.api_config import DB_PATH


def init_database():
    """Initialize database，Create a table and insert initial part data"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # ── Create table ──────────────────────────────────────────────────────────────
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS ikea_parts (
        id                      INTEGER PRIMARY KEY AUTOINCREMENT,
        part_id                 TEXT UNIQUE NOT NULL,
        ikea_article_number     TEXT NOT NULL,
        part_name               TEXT NOT NULL,
        part_name_en            TEXT DEFAULT '',
        part_category           TEXT NOT NULL,
        description             TEXT DEFAULT '',
        length_cm               REAL,
        width_cm                REAL,
        height_cm               REAL,
        thickness_cm            REAL,
        max_load_kg             REAL,
        material                TEXT NOT NULL,
        color                   TEXT DEFAULT '',
        surface_treatment       TEXT DEFAULT '',
        compatible_thickness_mm REAL,
        install_method          TEXT DEFAULT '',
        price_cny               REAL,
        ikea_url                TEXT DEFAULT '',
        is_available            INTEGER DEFAULT 1,
        adjustable              INTEGER DEFAULT 0,
        adjust_range_cm         TEXT DEFAULT '',
        requires_tools          TEXT DEFAULT '',
        package_weight_kg       REAL,
        extra_params            TEXT DEFAULT '{}'
    );

    CREATE TABLE IF NOT EXISTS part_compatibility (
        part_id         TEXT NOT NULL,
        compatible_id   TEXT NOT NULL,
        PRIMARY KEY (part_id, compatible_id)
    );
    """)

    # ── IKEA parts data ──────────────────────────────────────────────────────
    # Data source：IKEA China official website public product page（ikea.cn）
    # Last verification date：2024Year
    parts_data = [

        # ================================================================
        # sheet metal parts - desktop (LINNMON / GERTONseries)
        # ================================================================
        {
            "part_id": "PANEL_LINNMON_120_60_W",
            "ikea_article_number": "002.513.09",
            "part_name": "LINNMON Limon desktop White",
            "part_name_en": "LINNMON Table top, white",
            "part_category": "sheet metal parts",
            "description": "Solid wood particle board desktop，White，FITS WITH ADILS、OLOVWaiting for use with table legs",
            "length_cm": 120.0, "width_cm": 60.0, "height_cm": None, "thickness_cm": 3.4,
            "max_load_kg": 50.0,
            "material": "solid wood particle board", "color": "White",
            "surface_treatment": "paper veneer",
            "compatible_thickness_mm": None,
            "install_method": "Bolted to table legs",
            "price_cny": 179.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/linnmon-li-meng-zhuo-mian-bai-se-00251309/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "No tools or Allen keys required",
            "package_weight_kg": 14.0,
        },
        {
            "part_id": "PANEL_LINNMON_150_75_W",
            "ikea_article_number": "103.397.65",
            "part_name": "LINNMON Limon desktop White 150×75cm",
            "part_name_en": "LINNMON Table top, white, 150x75cm",
            "part_category": "sheet metal parts",
            "description": "Solid wood particle board desktop，White，150×75cm，Suitable for wider work surfaces or dining tables",
            "length_cm": 150.0, "width_cm": 75.0, "height_cm": None, "thickness_cm": 3.4,
            "max_load_kg": 50.0,
            "material": "solid wood particle board", "color": "White",
            "surface_treatment": "paper veneer",
            "install_method": "Bolted to table legs",
            "price_cny": 249.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/linnmon-li-meng-zhuo-mian-bai-se-10339765/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Allen wrench",
            "package_weight_kg": 19.0,
        },
        {
            "part_id": "PANEL_LINNMON_100_60_W",
            "ikea_article_number": "903.397.61",
            "part_name": "LINNMON Limon desktop White 100×60cm",
            "part_name_en": "LINNMON Table top, white, 100x60cm",
            "part_category": "sheet metal parts",
            "description": "Solid wood particle board desktop，White，100×60cm，The first choice for small apartments",
            "length_cm": 100.0, "width_cm": 60.0, "height_cm": None, "thickness_cm": 3.4,
            "max_load_kg": 50.0,
            "material": "solid wood particle board", "color": "White",
            "surface_treatment": "paper veneer",
            "install_method": "Bolted to table legs",
            "price_cny": 149.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/linnmon-li-meng-zhuo-mian-bai-se-90339761/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Allen wrench",
            "package_weight_kg": 11.0,
        },
        {
            "part_id": "PANEL_LINNMON_120_60_BB",
            "ikea_article_number": "702.513.15",
            "part_name": "LINNMON Limon desktop dark brown 120×60cm",
            "part_name_en": "LINNMON Table top, black-brown, 120x60cm",
            "part_category": "sheet metal parts",
            "description": "Solid wood particle board desktop，dark brown，120×60cm，dark style",
            "length_cm": 120.0, "width_cm": 60.0, "height_cm": None, "thickness_cm": 3.4,
            "max_load_kg": 50.0,
            "material": "solid wood particle board", "color": "dark brown",
            "surface_treatment": "paper veneer",
            "install_method": "Bolted to table legs",
            "price_cny": 179.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/linnmon-li-meng-zhuo-mian-hei-he-se-70251315/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Allen wrench",
            "package_weight_kg": 14.0,
        },
        {
            "part_id": "PANEL_GERTON_155_75",
            "ikea_article_number": "104.839.62",
            "part_name": "GERTON Girton desktop solid woodbeech",
            "part_name_en": "GERTON Table top, beech, 155x75cm",
            "part_category": "sheet metal parts",
            "description": "Solid beech tabletop，155×75cm，natural wood grain，High load bearing，Suitable for heavy use scenarios",
            "length_cm": 155.0, "width_cm": 75.0, "height_cm": None, "thickness_cm": 3.0,
            "max_load_kg": 75.0,
            "material": "solid wood", "color": "beech wood color",
            "surface_treatment": "clear varnish",
            "install_method": "Bolted to table legs or brackets",
            "price_cny": 999.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/gerton-ge-dun-zhuo-mian-shan-mao-ju-10483962/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Allen wrench",
            "package_weight_kg": 30.0,
        },

        # ================================================================
        # Structural parts - table legs (ADILS / OLOV / CAPITAseries)
        # ================================================================
        {
            "part_id": "STRUCT_ADILS_LEG_BLK",
            "ikea_article_number": "702.513.83",
            "part_name": "ADILS Addis table legs black",
            "part_name_en": "ADILS Leg, black",
            "part_category": "Structural parts",
            "description": "Steel round tube table legs，Height 70cm，black，Suitable for most IKEA desktops such as LINNMON，One leg can bear about 50kg，4The whole table with legs can bear a load of 200kg",
            "length_cm": None, "width_cm": None, "height_cm": 70.0, "thickness_cm": None,
            "max_load_kg": 50.0,
            "material": "steel", "color": "black",
            "surface_treatment": "powder coating",
            "install_method": "Screw directly into the desktop embedded nuts，No additional tools required",
            "price_cny": 30.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/adils-a-di-si-zhuo-tui-hei-se-70251383/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "No tools required（Hand twist）",
            "package_weight_kg": 1.5,
        },
        {
            "part_id": "STRUCT_ADILS_LEG_WHT",
            "ikea_article_number": "202.513.81",
            "part_name": "ADILS Addis table legs White",
            "part_name_en": "ADILS Leg, white",
            "part_category": "Structural parts",
            "description": "Steel round tube table legs，Height 70cm，White，Pairs perfectly with white table tops",
            "length_cm": None, "width_cm": None, "height_cm": 70.0, "thickness_cm": None,
            "max_load_kg": 50.0,
            "material": "steel", "color": "White",
            "surface_treatment": "powder coating",
            "install_method": "Screw directly into the desktop embedded nuts，No additional tools required",
            "price_cny": 30.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/adils-a-di-si-zhuo-tui-bai-se-20251381/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "No tools required（Hand twist）",
            "package_weight_kg": 1.5,
        },
        {
            "part_id": "STRUCT_OLOV_ADJ_BLK",
            "ikea_article_number": "302.537.16",
            "part_name": "OLOV Orlov Adjustable table legs black",
            "part_name_en": "OLOV Leg, black, adjustable",
            "part_category": "Structural parts",
            "description": "Steel height-adjustable table legs，Height range 60-90cm，black，Suitable for tables that require flexible height adjustment",
            "length_cm": None, "width_cm": None, "height_cm": 75.0, "thickness_cm": None,
            "max_load_kg": 50.0,
            "material": "steel", "color": "black",
            "surface_treatment": "powder coating",
            "install_method": "Screw in the desktop embedded nuts，Rotate bottom to adjust height",
            "price_cny": 69.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/olov-ao-luo-fu-ke-diao-shi-zhuo-tui-hei-se-30253716/",
            "is_available": 1, "adjustable": 1,
            "adjust_range_cm": "60-90",
            "requires_tools": "No tools required（Hand twist adjustment）",
            "package_weight_kg": 2.5,
        },
        {
            "part_id": "STRUCT_OLOV_ADJ_WHT",
            "ikea_article_number": "902.537.14",
            "part_name": "OLOV Orlov Adjustable table legs White",
            "part_name_en": "OLOV Leg, white, adjustable",
            "part_category": "Structural parts",
            "description": "Steel height-adjustable table legs，Height range 60-90cm，White",
            "length_cm": None, "width_cm": None, "height_cm": 75.0, "thickness_cm": None,
            "max_load_kg": 50.0,
            "material": "steel", "color": "White",
            "surface_treatment": "powder coating",
            "install_method": "Screw in the desktop embedded nuts，Rotate bottom to adjust height",
            "price_cny": 69.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/olov-ao-luo-fu-ke-diao-shi-zhuo-tui-bai-se-90253714/",
            "is_available": 1, "adjustable": 1,
            "adjust_range_cm": "60-90",
            "requires_tools": "No tools required（Hand twist adjustment）",
            "package_weight_kg": 2.5,
        },
        {
            "part_id": "STRUCT_CAPITA_LEG_10CM",
            "ikea_article_number": "902.816.69",
            "part_name": "CAPITA Cabida table legs stainless steel color",
            "part_name_en": "CAPITA Leg, stainless steel color",
            "part_category": "Structural parts",
            "description": "Stainless steel color table legs，Height 10cm，Usually used to raise the bottom of the cabinet，Can also be used in combination of 4 as low table legs",
            "length_cm": None, "width_cm": None, "height_cm": 10.0, "thickness_cm": None,
            "max_load_kg": 100.0,
            "material": "Stainless steel", "color": "stainless steel color",
            "surface_treatment": "Brushed",
            "install_method": "Self-tapping screws are installed on the bottom of the cabinet",
            "price_cny": 99.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/capita-ka-bi-da-zhuo-tui-bu-xiu-gang-se-90281669/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Phillips screwdriver",
            "package_weight_kg": 0.5,
        },

        # ================================================================
        # Functional parts - Drawer unit (ALEXseries)
        # ================================================================
        {
            "part_id": "FUNC_ALEX_DRAWER_WHITE",
            "ikea_article_number": "104.736.43",
            "part_name": "ALEX Alex Drawer unit White",
            "part_name_en": "ALEX Drawer unit, white",
            "part_category": "Functional parts",
            "description": "Solid wood particle board drawer unit，36×70×58cm（Width×high×deep），Contains 5 drawers，Can be placed under the desktop。Notice：The product itself has legs，Can be used directly on the floor",
            "length_cm": 36.0, "width_cm": 58.0, "height_cm": 70.0, "thickness_cm": None,
            "max_load_kg": 40.0,
            "material": "solid wood particle board", "color": "White",
            "surface_treatment": "paper veneer",
            "install_method": "Stand independently next to or below the desktop，Need to be matched with table legs of sufficient height",
            "price_cny": 699.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/alex-ya-li-ke-si-chou-ti-dan-yuan-bai-se-10473643/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Allen wrench（When assembling）",
            "package_weight_kg": 28.0,
        },
        {
            "part_id": "FUNC_ALEX_DRAWER_GREY",
            "ikea_article_number": "404.791.90",
            "part_name": "ALEX Alex Drawer unit grey",
            "part_name_en": "ALEX Drawer unit, grey",
            "part_category": "Functional parts",
            "description": "Solid wood particle board drawer unit，36×70×58cm，Contains 5 drawers，grey",
            "length_cm": 36.0, "width_cm": 58.0, "height_cm": 70.0, "thickness_cm": None,
            "max_load_kg": 40.0,
            "material": "solid wood particle board", "color": "grey",
            "surface_treatment": "paper veneer",
            "install_method": "Stand independently next to or below the desktop",
            "price_cny": 699.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/alex-ya-li-ke-si-chou-ti-dan-yuan-hui-se-40479190/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Allen wrench",
            "package_weight_kg": 28.0,
        },

        # ================================================================
        # Functional parts - Wiring holes / Cable management
        # ================================================================
        {
            "part_id": "FUNC_SIGNUM_CABLE",
            "ikea_article_number": "502.822.87",
            "part_name": "SIGNUM signham Wire Management Rails silver",
            "part_name_en": "SIGNUM Cable management, horizontal, silver color",
            "part_category": "Functional parts",
            "description": "Horizontal wire management rails，Can be installed under the desktop，Organize and organize wires，70cm long，silver",
            "length_cm": 70.0, "width_cm": 8.0, "height_cm": 6.0, "thickness_cm": None,
            "max_load_kg": None,
            "material": "steel", "color": "silver",
            "surface_treatment": "chrome plated",
            "install_method": "Screws are fixed under the table（Includes mounting screws）",
            "price_cny": 49.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/signum-xi-ge-na-mu-dian-xian-guan-li-dao-gui-shui-ping-yin-se-50282287/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Phillips screwdriver",
            "package_weight_kg": 0.9,
        },

        # ================================================================
        # Connector - IKEAUniversal hardware connectors
        # ================================================================
        {
            "part_id": "CONN_EKBY_BRACKET",
            "ikea_article_number": "000.627.85",
            "part_name": "EKBY ikeby bracket White",
            "part_name_en": "EKBY Bracket, white",
            "part_category": "Connector",
            "description": "Steel L-shaped bracket，Suitable for 16-19mm thick plates，For fixing the shelf to the wall，Each load-bearing 25kg",
            "length_cm": 19.0, "width_cm": 19.0, "height_cm": None, "thickness_cm": None,
            "max_load_kg": 25.0,
            "material": "steel", "color": "White",
            "surface_treatment": "powder coating",
            "compatible_thickness_mm": 16.0,
            "install_method": "Wall expansion screw fixation，Use with shelves",
            "price_cny": 15.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/ekby-ai-ke-bi-tuo-jia-bai-se-00062785/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "electric drill、Phillips screwdriver",
            "package_weight_kg": 0.3,
        },
        {
            "part_id": "CONN_FIXA_SCREWS",
            "ikea_article_number": "601.229.90",
            "part_name": "FIXA Fixa screw set",
            "part_name_en": "FIXA Screw set",
            "part_category": "Connector",
            "description": "Universal furniture assembly screw set，Contains various sizes of screws and nuts，Suitable for most IKEA panel furniture panel thicknesses（16-18mm），Approximately 160 pieces per set",
            "length_cm": None, "width_cm": None, "height_cm": None, "thickness_cm": None,
            "max_load_kg": None,
            "material": "steel", "color": "metallic color",
            "surface_treatment": "galvanized",
            "compatible_thickness_mm": 16.0,
            "install_method": "Screw in the screwdriver，Suitable for wooden panels",
            "price_cny": 35.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/fixa-fei-ke-sa-luo-si-tao-zhuang-60122990/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "Phillips screwdriver",
            "package_weight_kg": 0.3,
        },
        {
            "part_id": "CONN_ADILS_BOLT",
            "ikea_article_number": "117.936.36",
            "part_name": "ADILS Addis Table leg fixing bolt set",
            "part_name_en": "ADILS leg mounting hardware",
            "part_category": "Connector",
            "description": "Dedicated to ADILS/OLOVFixing bolts for connecting table legs to LINNMON and other tabletops，Each set contains 4 bolts，Suitable for desktop embedded nuts",
            "length_cm": None, "width_cm": None, "height_cm": None, "thickness_cm": None,
            "max_load_kg": 50.0,
            "material": "steel", "color": "metallic color",
            "surface_treatment": "galvanized",
            "compatible_thickness_mm": 34.0,
            "install_method": "Hand twist（No tools required）",
            "price_cny": 15.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "No tools required",
            "package_weight_kg": 0.2,
        },

        # ================================================================
        # Auxiliary materials - foot pads / Anti-slip
        # ================================================================
        {
            "part_id": "AUX_FIXA_FOOTPAD",
            "ikea_article_number": "703.028.10",
            "part_name": "FIXA Fixa Self-adhesive feet transparent",
            "part_name_en": "FIXA Self-adhesive floor protector, transparent",
            "part_category": "Auxiliary materials",
            "description": "EVAMaterial self-adhesive foot pads，Transparent color，Diameter 25mm，20 pieces in a set，Prevent table legs from scratching the floor、reduce noise",
            "length_cm": None, "width_cm": None, "height_cm": 0.4, "thickness_cm": None,
            "max_load_kg": None,
            "material": "EVA", "color": "transparent",
            "surface_treatment": "Self-adhesive adhesive",
            "install_method": "Peel off the adhesive and stick directly to the bottom of the table legs",
            "price_cny": 10.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/fixa-fei-ke-sa-zi-zhan-shi-jiao-dian-tou-ming-70302810/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "No tools required",
            "package_weight_kg": 0.1,
        },
        {
            "part_id": "AUX_FIXA_FELT_PAD",
            "ikea_article_number": "002.917.41",
            "part_name": "FIXA Fixa Felt floor mats White",
            "part_name_en": "FIXA Felt pads, white",
            "part_category": "Auxiliary materials",
            "description": "Wool felt floor mats，White，multiple sizes，A set of 69 pieces，Effectively protect wood/tile floor",
            "length_cm": None, "width_cm": None, "height_cm": None, "thickness_cm": None,
            "max_load_kg": None,
            "material": "wool felt", "color": "White",
            "surface_treatment": "Self-adhesive adhesive",
            "install_method": "Peel off the adhesive tape and stick it on the bottom of the furniture",
            "price_cny": 19.0,
            "ikea_url": "https://www.ikea.cn/cn/zh/p/fixa-fei-ke-sa-zhan-zhi-jiao-dian-bai-se-00291741/",
            "is_available": 1, "adjustable": 0,
            "requires_tools": "No tools required",
            "package_weight_kg": 0.1,
        },
    ]

    # ── Insert data ──────────────────────────────────────────────────────────
    insert_sql = """
    INSERT OR REPLACE INTO ikea_parts (
        part_id, ikea_article_number, part_name, part_name_en, part_category,
        description, length_cm, width_cm, height_cm, thickness_cm,
        max_load_kg, material, color, surface_treatment,
        compatible_thickness_mm, install_method, price_cny, ikea_url,
        is_available, adjustable, adjust_range_cm, requires_tools, package_weight_kg
    ) VALUES (
        :part_id, :ikea_article_number, :part_name, :part_name_en, :part_category,
        :description, :length_cm, :width_cm, :height_cm, :thickness_cm,
        :max_load_kg, :material, :color, :surface_treatment,
        :compatible_thickness_mm, :install_method, :price_cny, :ikea_url,
        :is_available, :adjustable, :adjust_range_cm, :requires_tools, :package_weight_kg
    )
    """

    inserted = 0
    for p in parts_data:
        # Make sure all fields exist
        defaults = {
            "adjust_range_cm": "", "requires_tools": "",
            "surface_treatment": "", "install_method": "",
            "color": "", "description": "", "part_name_en": "",
            "ikea_url": "", "compatible_thickness_mm": None,
            "package_weight_kg": None,
        }
        for k, v in defaults.items():
            p.setdefault(k, v)
        cur.execute(insert_sql, p)
        inserted += 1

    conn.commit()
    conn.close()
    print(f"✅ Database initialization completed：{DB_PATH}")
    print(f"   total insertion {inserted} Part data")
    return DB_PATH


if __name__ == "__main__":
    init_database()
