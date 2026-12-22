import streamlit as st
import pandas as pd
import plotly.express as px
import base64
import datetime
import html
import math
import os
import re

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="DASHBOARD RETANNING", layout="wide", initial_sidebar_state="expanded")

# --- PALET WARNA UTAMA ---
COLOR_NAVY = "#123458"
COLOR_TEAL = "#4E8D9C"
COLOR_MINT = "#85C79A"
COLOR_CREAM = "#EDF7BD"
COLOR_AMBER = "#D97706"
COLOR_CORAL = "#C0392B"

# --- STATE NAVIGASI SIDEBAR (STATUS DRUM PALING ATAS) ---
MENU_OPTIONS = ["Status Drum", "WIP Produksi", "Hasil Produksi", "Analisa Hasil Finish"]
if "menu_pilihan" not in st.session_state or st.session_state.menu_pilihan not in MENU_OPTIONS:
    st.session_state.menu_pilihan = "Status Drum"

# --- CSS GLOBAL (KONTEN UTAMA + SIDEBAR GAYA DARK ADMIN COMPACT) ---
st.markdown(
    f"""
    <style>
    /* Styling kotak berbingkai agar selaras dengan palet utama */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        border: 2px solid {COLOR_TEAL} !important;
        border-left: 6px solid {COLOR_NAVY} !important;
        background-color: rgba(237, 247, 189, 0.22) !important;
        border-radius: 10px !important;
        padding: 10px 12px !important;
        box-shadow: 0 2px 6px rgba(18, 52, 88, 0.08) !important;
    }}
    /* Warna tag pilihan multiselect */
    span[data-baseweb="tag"] {{
        background-color: {COLOR_NAVY} !important;
        color: {COLOR_CREAM} !important;
    }}
    /* Merapikan jarak label filter agar tetap proporsional */
    div[data-testid="stMultiSelect"] label p,
    div[data-testid="stSlider"] label p {{
        font-size: 13px !important;
        font-weight: 600 !important;
        color: {COLOR_NAVY} !important;
    }}
    /* Warna aksen slider agar serasi dengan palet utama */
    div[data-testid="stSlider"] div[role="slider"] {{
        background-color: {COLOR_NAVY} !important;
        border-color: {COLOR_NAVY} !important;
    }}

    /* =========================================================================
       SIDEBAR GAYA DARK PANEL RAPAT
       ========================================================================= */
    section[data-testid="stSidebar"] {{
        background-color: #1d2327 !important;
        min-width: 225px !important;
        max-width: 245px !important;
        border-right: 1px solid #101517 !important;
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding: 0 !important;
        background-color: #1d2327 !important;
        height: 100vh !important;
        display: flex !important;
        flex-direction: column !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{
        padding: 10px 12px 0px 12px !important;
        min-height: 28px !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
        padding: 0 !important;
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div:first-child {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        gap: 0rem !important;
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}
    section[data-testid="stSidebar"] .element-container {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    /* Header RETANNING CONTROL: tanpa background hitam, naik ke atas, rata tengah, garis putih di bawah */
    .wp-sidebar-header {{
        background-color: transparent !important;
        color: #ffffff;
        padding: 4px 14px 16px 14px;
        margin: 0 14px 24px 14px;
        font-size: 16.5px;
        font-weight: 800;
        letter-spacing: 0.9px;
        border-bottom: 1.5px solid #ffffff;
        text-align: center;
    }}
    /* Tombol menu sidebar (Non-aktif = Secondary, Aktif = Primary) */
    section[data-testid="stSidebar"] div.stButton > button {{
        width: 100% !important;
        border-radius: 0px !important;
        border: none !important;
        border-top: 1px solid #262c30 !important;
        border-bottom: 1px solid #262c30 !important;
        padding: 11px 18px !important;
        margin: 0 !important;
        text-align: left !important;
        justify-content: flex-start !important;
        font-size: 14px !important;
        line-height: 1.3 !important;
        box-shadow: none !important;
        transition: background-color 0.15s ease, color 0.15s ease !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button p {{
        font-size: 14px !important;
        margin: 0 !important;
        text-align: left !important;
    }}
    /* Menu tidak aktif */
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
        background-color: #1d2327 !important;
        color: #f0f0f1 !important;
        font-weight: 500 !important;
        border-left: 4px solid transparent !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{
        background-color: #101517 !important;
        color: #72aee6 !important;
        border-left: 4px solid #72aee6 !important;
    }}
    /* Menu aktif */
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
        background-color: #2271b1 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border-left: 4px solid #72aee6 !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"]:hover {{
        background-color: #135e96 !important;
        color: #ffffff !important;
    }}
    /* Dorong elemen terakhir (footer) ke paling bawah sidebar */
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:last-child {{
        margin-top: auto !important;
    }}
    .wp-sidebar-footer {{
        padding: 14px 18px 18px 18px;
        font-size: 11px;
        color: #9ca3af;
        border-top: 1px solid #2c3338;
        line-height: 1.45;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# --- RENDER SIDEBAR MENU NAVIGASI ---
with st.sidebar:
    st.markdown(
        "<div class='wp-sidebar-header'>RETANNING CONTROL</div>",
        unsafe_allow_html=True
    )

    for nama_menu in MENU_OPTIONS:
        is_active = (st.session_state.menu_pilihan == nama_menu)
        if st.button(
            nama_menu,
            key=f"nav_{nama_menu}",
            type="primary" if is_active else "secondary",
            use_container_width=True
        ):
            st.session_state.menu_pilihan = nama_menu
            st.rerun()

    if st.button("🔄 Refresh Data Sekarang", key="btn_manual_refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown(
        "<div class='wp-sidebar-footer'>Divisi Tannery<br>Monitoring Produksi Retanning<br>Auto-refresh: setiap 1 jam</div>",
        unsafe_allow_html=True
    )

menu_pilihan = st.session_state.menu_pilihan

# --- KONSTANTA SUMBER DATA GOOGLE SHEETS ---
SHEET_ID_WIP = "1vdi-eF27WHpqUUTIJOvShgQAEPssuAG87pCaOnnQ31Y"
GID_WIP = "0"
url_wip = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_WIP}/export?format=csv&gid={GID_WIP}"

SHEET_ID_DRUM_STATUS = "1Rkn12DAZyyKTqMWp8fofwkMucggzbPwJtM1cQT-kkYQ"
GID_DRUM_STATUS = "200942384"  # Sheet 'Isi Drum'
url_drum_status_csv = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_DRUM_STATUS}/export?format=csv&gid={GID_DRUM_STATUS}"
url_drum_status_gviz = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_DRUM_STATUS}/gviz/tq?tqx=out:csv&sheet=Isi%20Drum"

SHEET_ID_HASIL = "12GAm9i3e0cKmBkQAWo4BtFIdQMbCFrftQNU-nllRMec"
GID_HASIL = "0"  # Tab 'Retanning'
url_hasil = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_HASIL}/export?format=csv&gid={GID_HASIL}"

SHEET_ID_FINISH = "1hdlzpoYx6CAnTRKrKFyWw9wcKyoyShXoyhbrUU8KPAI"
url_finish_gviz = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_FINISH}/gviz/tq?tqx=out:csv&sheet=MASTER%20DATA"
url_finish_csv = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_FINISH}/export?format=csv"
url_finish_xlsx = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_FINISH}/export?format=xlsx"

TARGET_MINGGUAN_SQFT = 404_000
TARGET_BULANAN_SQFT = 1_320_000
TARGET_LOKASI_BULANAN = {
    "Gedung A": 660_000,
    "Gedung C": 356_000,
    "Huni": 600_000,
}

DRUM_ORDER = [
    "Drum 1", "Drum 2", "Drum 3", "Drum 4", "Drum 5", "Drum 6",
    "Drum 7", "Drum 8", "Drum 9", "Drum 10", "Drum 11",
    "Drum 1 B", "Drum 2 B", "Drum 3 B", "Drum 4 B", "Drum 5 B",
    "Drum 6 B", "Drum 7 B", "Drum 8 B", "Drum 9 B",
    "Huni 1", "Huni 2", "Huni 3", "Huni 4", "Huni 5"
]

HARI_INDO = {
    0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis",
    4: "Jumat", 5: "Sabtu", 6: "Minggu"
}

BULAN_INDO = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
}

URUTAN_BULAN_SINGKAT = [
    "Jan", "January", "Januari",
    "Feb", "February", "Februari",
    "Mar", "March", "Maret",
    "Apr", "April",
    "Mei", "May",
    "Jun", "June", "Juni",
    "Jul", "July", "Juli",
    "Agu", "Ags", "Aug", "August", "Agustus",
    "Sep", "September",
    "Okt", "Oct", "October", "Oktober",
    "Nov", "November",
    "Des", "Dec", "December", "Desember"
]

BULAN_KE_ANGKA = {
    "jan": 1, "january": 1, "januari": 1,
    "feb": 2, "february": 2, "februari": 2,
    "mar": 3, "march": 3, "maret": 3,
    "apr": 4, "april": 4,
    "mei": 5, "may": 5,
    "jun": 6, "june": 6, "juni": 6,
    "jul": 7, "july": 7, "juli": 7,
    "agu": 8, "ags": 8, "aug": 8, "august": 8, "agustus": 8,
    "sep": 9, "september": 9,
    "okt": 10, "oct": 10, "october": 10, "oktober": 10,
    "nov": 11, "november": 11,
    "des": 12, "dec": 12, "december": 12, "desember": 12
}

KUARTAL_DEFINISI = [
    ("Q1 (Januari – Maret)", [(1, "Jan"), (2, "Feb"), (3, "Mar")]),
    ("Q2 (April – Juni)", [(4, "Apr"), (5, "Mei"), (6, "Jun")]),
    ("Q3 (Juli – September)", [(7, "Jul"), (8, "Agu"), (9, "Sep")]),
    ("Q4 (Oktober – Desember)", [(10, "Okt"), (11, "Nov"), (12, "Des")]),
]

PALETTE_PO = [
    ("#EDF7BD", "#123458"), ("#D5ECE8", "#123458"), ("#DCF3E3", "#123458"),
    ("#DCE6F2", "#123458"), ("#E3F1D5", "#123458"), ("#CBE4E8", "#123458"),
    ("#D2ECD9", "#123458"), ("#E8F4C8", "#123458"), ("#D8E8EE", "#123458"),
    ("#CDE9DF", "#123458")
]

# --- FUNGSI BANTU FILTER SALING MENGIKUTI (CASCADING / CROSS-FILTER) ---
def get_cascading_options(df_source, target_col, active_filters, key_name, sort_fn=None):
    """
    Menghasilkan opsi unik untuk target_col berdasarkan baris data yang lolos
    seluruh filter aktif lainnya (selain target_col), sehingga opsi filter saling mengikuti.
    """
    df_sub = df_source
    for col_name, selected_vals in active_filters.items():
        if col_name != target_col and selected_vals:
            df_sub = df_sub[df_sub[col_name].isin(selected_vals)]

    raw_vals = df_sub[target_col].dropna().unique().tolist()
    current_vals = st.session_state.get(key_name, [])
    combined_vals = list(dict.fromkeys(raw_vals + [v for v in current_vals if v not in raw_vals]))

    if sort_fn is not None:
        return sorted(combined_vals, key=sort_fn)
    return sorted(combined_vals)

def reset_filter_keys(key_list, slider_keys=None):
    for k in key_list:
        if k in st.session_state:
            st.session_state[k] = []
    if slider_keys:
        for sk in slider_keys:
            if sk in st.session_state:
                del st.session_state[sk]

def urutan_tahap_wip(nama_wip):
    s = str(nama_wip).strip().upper()
    if "STOCK" in s:
        return (1, s)
    if "ON PROCESS" in s or "PROSES" in s:
        return (2, s)
    if "PILLING" in s or "PILING" in s:
        return (3, s)
    if "HANGING" in s:
        return (5, s)
    return (4, s)

def get_rolling_4_weeks(df_hasil_src):
    now_wib = pd.Timestamp.now(tz="Asia/Jakarta").date()
    cal_iso = now_wib.isocalendar()
    anchor_yw = (int(cal_iso.year), int(cal_iso.week))

    sqft_by_yw = {}
    if df_hasil_src is not None and not df_hasil_src.empty:
        df_valid = df_hasil_src[
            (~df_hasil_src['Jenis_PO_AH'].str.contains('TRIAL', na=False)) &
            (df_hasil_src['Week'].notna())
        ].copy()

        def to_int_safe(v):
            if pd.isna(v):
                return None
            s = re.sub(r'[^\d]', '', str(v))
            return int(s) if s else None

        df_valid['w_num'] = df_valid['Week'].apply(to_int_safe)
        df_valid['y_num'] = df_valid['Tahun'].apply(to_int_safe) if 'Tahun' in df_valid.columns else None
        df_valid['y_num'] = df_valid['y_num'].fillna(anchor_yw[0]).astype(int)
        df_valid = df_valid[df_valid['w_num'].notna() & (df_valid['w_num'] >= 1) & (df_valid['w_num'] <= 53)].copy()
        df_valid['w_num'] = df_valid['w_num'].astype(int)

        if not df_valid.empty:
            grouped = df_valid.groupby(['y_num', 'w_num'])['Sqft'].sum()
            sqft_by_yw = grouped.to_dict()
            max_data_yw = max(sqft_by_yw.keys())
            if max_data_yw > anchor_yw:
                anchor_yw = max_data_yw

    y_anc, w_anc = anchor_yw
    try:
        anchor_monday = datetime.date.fromisocalendar(y_anc, w_anc, 1)
    except ValueError:
        anchor_monday = datetime.date.fromisocalendar(y_anc, 52, 1) + datetime.timedelta(days=7)

    hasil_4_week = []
    for offset in range(4):
        dt_w = anchor_monday - datetime.timedelta(weeks=offset)
        iso_w = dt_w.isocalendar()
        yw_key = (int(iso_w.year), int(iso_w.week))
        sqft_val = float(sqft_by_yw.get(yw_key, 0.0))
        pct_val = (sqft_val / TARGET_MINGGUAN_SQFT) * 100 if TARGET_MINGGUAN_SQFT > 0 else 0.0
        hasil_4_week.append({
            "tahun": yw_key[0],
            "week": yw_key[1],
            "sqft": sqft_val,
            "persen": pct_val
        })
    return hasil_4_week

def format_tgl_indo(dt, multiline=False):
    hari = HARI_INDO[dt.weekday()]
    tgl = f"{dt.day} {BULAN_INDO[dt.month]} {dt.year}"
    if multiline:
        return f"<span style='font-size:11px; color:{COLOR_CREAM};'>{hari}</span><br>{tgl}"
    return f"{hari}, {tgl}"

def parse_indo_number(val):
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if not s or s.lower() in ['nan', 'none', '-']:
        return 0.0
    if ',' in s and '.' in s:
        if s.rfind(',') > s.rfind('.'):
            s = s.replace('.', '').replace(',', '.')
        else:
            s = s.replace(',', '')
    elif '.' in s:
        parts = s.split('.')
        if len(parts[-1]) == 3 and all(p.isdigit() for p in parts):
            s = s.replace('.', '')
    elif ',' in s:
        s = s.replace(',', '.')
    s = re.sub(r'[^\d.-]', '', s)
    try:
        return float(s) if s else 0.0
    except ValueError:
        return 0.0

def parse_percent_value(val):
    if pd.isna(val):
        return float('nan')
    if isinstance(val, (int, float)):
        v = float(val)
        return v * 100.0 if abs(v) <= 1.0 else v
    s = str(val).strip()
    if not s or s.lower() in ['nan', 'none', '-', '#value!', '#div/0!', '#n/a', '#ref!']:
        return float('nan')
    has_pct = '%' in s
    s_clean = s.replace('%', '').strip()
    if ',' in s_clean and '.' in s_clean:
        if s_clean.rfind(',') > s_clean.rfind('.'):
            s_clean = s_clean.replace('.', '').replace(',', '.')
        else:
            s_clean = s_clean.replace(',', '')
    elif ',' in s_clean:
        s_clean = s_clean.replace(',', '.')
    s_clean = re.sub(r'[^\d.-]', '', s_clean)
    if not s_clean:
        return float('nan')
    try:
        num = float(s_clean)
        if not has_pct and abs(num) <= 1.0:
            num = num * 100.0
        return num
    except ValueError:
        return float('nan')

def parse_indo_date(series, default_year=2026):
    bulan_map = {
        r'\bJanuari\b': 'Jan', r'\bFebruari\b': 'Feb', r'\bMaret\b': 'Mar',
        r'\bApril\b': 'Apr', r'\bMei\b': 'May', r'\bJuni\b': 'Jun',
        r'\bJuli\b': 'Jul', r'\bAgustus\b': 'Aug', r'\bAgu\b': 'Aug',
        r'\bAgs\b': 'Aug', r'\bSeptember\b': 'Sep', r'\bOktober\b': 'Oct',
        r'\bOkt\b': 'Oct', r'\bNovember\b': 'Nov', r'\bDesember\b': 'Dec',
        r'\bDes\b': 'Dec'
    }

    def convert_one(raw_val):
        if pd.isna(raw_val):
            return pd.NaT
        val = str(raw_val).strip()
        if not val or val.lower() in ['nan', 'none', 'nat', '<na>', '-']:
            return pd.NaT

        for indo, eng in bulan_map.items():
            val = re.sub(indo, eng, val, flags=re.IGNORECASE)

        val = re.sub(r'^00\d{2}-', f'{default_year}-', val)
        val = re.sub(r'([/-])00\d{2}$', rf'\g<1>{default_year}', val)

        if re.match(r'^\d{4}-\d{1,2}-\d{1,2}', val):
            return pd.to_datetime(val[:10], format='%Y-%m-%d', errors='coerce')

        if not re.search(r'\b\d{2,4}$', val):
            val = f"{val}-{default_year}"

        return pd.to_datetime(val, dayfirst=True, errors='coerce')

    return series.apply(convert_one)

def render_header(judul_halaman, show_banner=True):
    img_path = "Animasi 3D Retanning.png"
    if show_banner and os.path.exists(img_path):
        with open(img_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode("utf-8")
        st.markdown(
            f"""
            <div style="width: 100%; margin-bottom: 14px;">
                <img src="data:image/png;base64,{img_base64}"
                     style="width: 100%; height: 250px; object-fit: cover; object-position: center 8%;
                            border-radius: 12px; border: 2px solid {COLOR_NAVY};
                            box-shadow: 0 4px 12px rgba(18, 52, 88, 0.18);" />
            </div>
            """,
            unsafe_allow_html=True
        )
    st.markdown(
        f"<h1 style='margin: 0 0 6px 0; padding: 0; letter-spacing: 0.6px; color: {COLOR_NAVY};'>{judul_halaman}</h1>",
        unsafe_allow_html=True
    )
    st.divider()

def render_kpi_card(label, value, border_hex, bg_rgba, accent_hex, subtext=None, compact=False):
    sub_html = (
        f"<div style='font-size: 11px; color: {COLOR_NAVY}; opacity: 0.85; margin-top: 3px;'>{subtext}</div>"
        if subtext else ""
    )
    pad = "8px 10px" if compact else "16px 18px"
    lbl_size = "11px" if compact else "12px"
    val_size = "17px" if compact else "26px"
    return f"""
    <div style="
        border: 2px solid {border_hex};
        border-left: 5px solid {border_hex};
        background-color: {bg_rgba};
        border-radius: 8px;
        padding: {pad};
        margin-top: 4px;
        margin-bottom: 4px;
        box-shadow: 0 2px 5px rgba(18, 52, 88, 0.08);
    ">
        <div style="
            font-size: {lbl_size};
            font-weight: 700;
            color: {accent_hex};
            letter-spacing: 0.2px;
            margin-bottom: 2px;
            text-transform: uppercase;
        ">{label}</div>
        <div style="
            font-size: {val_size};
            font-weight: 700;
            color: {COLOR_NAVY};
            line-height: 1.2;
        ">{value}</div>
        {sub_html}
    </div>
    """

def render_drum_util_card(lokasi_nama, persen_val, avg_bulanan, target_bulanan, total_sqft, n_bulan, border_hex, bg_rgba):
    bar_width = min(100.0, max(0.0, persen_val))
    return f"""
    <div style="
        border: 2px solid {border_hex};
        border-left: 6px solid {border_hex};
        background-color: {bg_rgba};
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        box-shadow: 0 2px 5px rgba(18, 52, 88, 0.07);
    ">
        <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4px;">
            <span style="font-size: 14px; font-weight: 700; color: {COLOR_NAVY}; text-transform: uppercase;">
                {lokasi_nama}
            </span>
            <span style="font-size: 22px; font-weight: 800; color: {COLOR_NAVY};">
                {persen_val:.1f}%
            </span>
        </div>
        <div style="width: 100%; height: 8px; background-color: rgba(18, 52, 88, 0.12); border-radius: 99px; overflow: hidden; margin-bottom: 6px;">
            <div style="width: {bar_width:.1f}%; height: 100%; background-color: {border_hex}; border-radius: 99px;"></div>
        </div>
        <div style="font-size: 11.5px; color: {COLOR_NAVY}; line-height: 1.4;">
            Rata-rata: <b>{avg_bulanan:,.0f}</b> / {target_bulanan:,.0f} Sqft/bln<br>
            Total Akumulasi ({n_bulan} bln aktif): <b>{total_sqft:,.0f} Sqft</b>
        </div>
    </div>
    """

@st.cache_data(ttl=3600)
def load_data_status_drum():
    df_raw = None
    last_err = None
    for url in [url_drum_status_csv, url_drum_status_gviz]:
        try:
            temp = pd.read_csv(url, header=None, dtype=str)
            if temp is not None and len(temp) >= 2 and not any("<!DOCTYPE html>" in str(c) or "<html" in str(c) for c in temp.iloc[0]):
                df_raw = temp
                break
        except Exception as e:
            last_err = e

    if df_raw is None:
        if last_err is not None:
            raise last_err
        return []

    records = []
    headers = df_raw.iloc[0].tolist()
    values = df_raw.iloc[1].tolist()
    extra_row = df_raw.iloc[2].tolist() if len(df_raw) >= 3 else [""] * len(headers)

    for name_raw, val_raw, row3_raw in zip(headers, values, extra_row):
        drum_name = "" if pd.isna(name_raw) else str(name_raw).strip()
        if not drum_name or drum_name.lower() == "nan":
            continue
        isi_val = "" if pd.isna(val_raw) else str(val_raw).strip()
        if isi_val.lower() in ["nan", "none", "<na>"]:
            isi_val = ""

        info_row3 = "" if pd.isna(row3_raw) else str(row3_raw).strip()
        if info_row3.lower() in ["nan", "none", "<na>", "-"]:
            info_row3 = ""

        name_upper = drum_name.upper()
        if "PUTIH" in name_upper:
            lokasi = "Gedung A"
        elif "HUNI" in name_upper:
            lokasi = "Huni"
        elif "WARNA" in name_upper:
            lokasi = "Gedung C"
        else:
            lokasi = "Lainnya"

        val_upper = isi_val.upper()
        if not isi_val or val_upper == "KOSONG" or val_upper == "-":
            status = "KOSONG"
            display_val = "KOSONG"
        elif "PERBAIKAN" in val_upper or "MAINTENANCE" in val_upper or "RUSAK" in val_upper:
            status = "PERBAIKAN"
            display_val = isi_val.upper()
        else:
            status = "ISI"
            display_val = isi_val

        records.append({
            "drum": drum_name,
            "lokasi": lokasi,
            "isi": display_val,
            "info_row3": info_row3,
            "status": status
        })

    return records

def render_status_drum_board(records):
    total_drum = len(records)
    jml_isi = sum(1 for r in records if r["status"] == "ISI")
    jml_kosong = sum(1 for r in records if r["status"] == "KOSONG")
    jml_perbaikan = sum(1 for r in records if r["status"] == "PERBAIKAN")

    css = """
    <style>
    @keyframes live-pulse {
        0%, 100% {
            opacity: 1;
            transform: scale(1);
        }
        50% {
            opacity: 0.2;
            transform: scale(0.85);
        }
    }
    @keyframes double-blink {
        0%, 100% {
            opacity: 1;
            transform: scale(1);
        }
        12% {
            opacity: 0.1;
            transform: scale(0.85);
        }
        24% {
            opacity: 1;
            transform: scale(1);
        }
        36% {
            opacity: 0.1;
            transform: scale(0.85);
        }
        48% {
            opacity: 1;
            transform: scale(1);
        }
        80% {
            opacity: 1;
            transform: scale(1);
        }
    }
    @keyframes hazard-blink {
        0%, 49% {
            opacity: 1;
            box-shadow: 0 0 7px rgba(245, 158, 11, 0.9);
        }
        50%, 100% {
            opacity: 0.15;
            box-shadow: none;
        }
    }
    .ind-summary-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 14px;
    }
    .ind-summary-pill {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 8px 14px;
        border-radius: 6px;
        font-family: 'Segoe UI', Tahoma, sans-serif;
        font-size: 12.5px;
        font-weight: 700;
        letter-spacing: 0.4px;
        border: 1.5px solid #cbd5e1;
        background: #ffffff;
        color: #1e293b;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
    }
    .ind-dot {
        width: 11px;
        height: 11px;
        border-radius: 50%;
        display: inline-block;
        flex-shrink: 0;
    }
    .ind-dot-isi {
        background: #16a34a;
        animation: live-pulse 1.6s ease-in-out infinite;
    }
    .ind-dot-kosong {
        background: #dc2626;
        animation: double-blink 1.8s ease-in-out infinite;
    }
    .ind-dot-perbaikan {
        background: #f59e0b;
        animation: hazard-blink 1s steps(1, end) infinite;
    }
    .ind-zone-box {
        background: #f1f5f9;
        border: 2px solid #334155;
        border-radius: 10px;
        padding: 12px 14px 16px 14px;
        margin-bottom: 16px;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.6), 0 2px 6px rgba(15, 23, 42, 0.08);
    }
    .ind-zone-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 2px solid #cbd5e1;
        padding-bottom: 7px;
        margin-bottom: 14px;
        font-family: 'Segoe UI', Tahoma, sans-serif;
    }
    .ind-zone-title {
        font-size: 14.5px;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: 0.8px;
        text-transform: uppercase;
    }
    .ind-zone-sub {
        font-size: 11.5px;
        font-weight: 700;
        color: #475569;
        background: #e2e8f0;
        padding: 2px 9px;
        border-radius: 4px;
        letter-spacing: 0.3px;
    }
    .ind-drum-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(185px, 1fr));
        gap: 12px;
    }
    .drum-unit-card {
        background: #ffffff;
        border: 2px solid;
        border-radius: 10px;
        padding: 8px 10px 10px 10px;
        text-align: center;
        font-family: 'Segoe UI', Tahoma, sans-serif;
        box-shadow: 0 2px 5px rgba(15, 23, 42, 0.10);
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    .drum-unit-card.status-isi {
        border-color: #16a34a;
        background: #f8fafc;
    }
    .drum-unit-card.status-red {
        border-color: #dc2626;
        background: #fef2f2;
    }
    .drum-unit-card.status-hazard {
        border-color: #d97706;
        background: #fffbeb;
    }
    .drum-unit-title {
        width: 100%;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.3px;
        margin-bottom: 4px;
        padding-bottom: 4px;
        border-bottom: 1px dashed #cbd5e1;
    }
    .drum-unit-card.status-isi .drum-unit-title { color: #123458; }
    .drum-unit-card.status-red .drum-unit-title { color: #991b1b; border-bottom-color: #fecaca; }
    .drum-unit-card.status-hazard .drum-unit-title { color: #92400e; border-bottom-color: #fde68a; }
    .drum-svg-wrap {
        width: 100%;
        max-width: 170px;
        margin: 2px auto;
    }
    .drum-unit-partai {
        font-size: 13px;
        font-weight: 800;
        line-height: 1.25;
        margin-top: 2px;
        word-break: break-word;
        min-height: 24px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .drum-unit-card.status-isi .drum-unit-partai { color: #0f172a; }
    .drum-unit-card.status-red .drum-unit-partai { color: #991b1b; }
    .drum-unit-card.status-hazard .drum-unit-partai { color: #92400e; }
    .drum-unit-row3 {
        font-size: 11.5px;
        font-weight: 800;
        line-height: 1.25;
        margin-top: 2px;
        margin-bottom: 2px;
        word-break: break-word;
        min-height: 16px;
        color: #1e293b;
    }
    .drum-unit-card.status-red .drum-unit-row3 { color: #991b1b; }
    .drum-unit-card.status-hazard .drum-unit-row3 { color: #92400e; }
    .drum-unit-badge {
        margin-top: 4px;
        font-size: 9.5px;
        font-weight: 800;
        letter-spacing: 0.6px;
        padding: 2px 8px;
        border-radius: 4px;
        text-transform: uppercase;
    }
    .drum-unit-card.status-isi .drum-unit-badge {
        background: #dcfce7;
        color: #166534;
        border: 1px solid #86efac;
    }
    .drum-unit-card.status-red .drum-unit-badge {
        background: #fee2e2;
        color: #991b1b;
        border: 1px solid #fca5a5;
    }
    .drum-unit-card.status-hazard .drum-unit-badge {
        background: #fef3c7;
        color: #92400e;
        border: 1px solid #fcd34d;
    }
    </style>
    """

    def make_drum_svg(is_active):
        if is_active:
            body_fill = "#1f6f50"
            body_highlight = "#34a075"
            body_shadow = "#123458"
            hoop_color = "#123458"
            frame_color = "#334155"
            door_fill = "#dcfce7"
            door_stroke = "#123458"
        else:
            body_fill = "#dc2626"
            body_highlight = "#ef4444"
            body_shadow = "#991b1b"
            hoop_color = "#7f1d1d"
            frame_color = "#450a0a"
            door_fill = "#fee2e2"
            door_stroke = "#7f1d1d"

        return (
            f'<svg viewBox="0 0 180 96" xmlns="http://www.w3.org/2000/svg" class="drum-svg-wrap">'
            f'  <polygon points="14,48 28,48 34,88 8,88" fill="{frame_color}" rx="2"/>'
            f'  <polygon points="152,48 166,48 172,88 146,88" fill="{frame_color}" rx="2"/>'
            f'  <rect x="4" y="86" width="34" height="5" rx="2" fill="{frame_color}"/>'
            f'  <rect x="142" y="86" width="34" height="5" rx="2" fill="{frame_color}"/>'
            f'  <rect x="12" y="39" width="22" height="10" rx="2" fill="#475569"/>'
            f'  <rect x="146" y="39" width="22" height="10" rx="2" fill="#475569"/>'
            f'  <rect x="30" y="12" width="120" height="64" rx="14" fill="{body_fill}" stroke="{hoop_color}" stroke-width="2.5"/>'
            f'  <rect x="34" y="16" width="112" height="13" rx="6" fill="{body_highlight}" opacity="0.55"/>'
            f'  <rect x="34" y="59" width="112" height="13" rx="6" fill="{body_shadow}" opacity="0.45"/>'
            f'  <line x1="31" y1="30" x2="149" y2="30" stroke="{body_shadow}" stroke-width="1" opacity="0.45"/>'
            f'  <line x1="31" y1="44" x2="149" y2="44" stroke="{body_shadow}" stroke-width="1" opacity="0.45"/>'
            f'  <line x1="31" y1="58" x2="149" y2="58" stroke="{body_shadow}" stroke-width="1" opacity="0.45"/>'
            f'  <rect x="44" y="11" width="6" height="66" rx="1.5" fill="{hoop_color}"/>'
            f'  <rect x="66" y="11" width="5" height="66" rx="1.5" fill="{hoop_color}"/>'
            f'  <rect x="109" y="11" width="5" height="66" rx="1.5" fill="{hoop_color}"/>'
            f'  <rect x="130" y="11" width="6" height="66" rx="1.5" fill="{hoop_color}"/>'
            f'  <rect x="75" y="29" width="30" height="30" rx="5" fill="{door_fill}" stroke="{door_stroke}" stroke-width="2.5"/>'
            f'  <line x1="75" y1="44" x2="105" y2="44" stroke="{door_stroke}" stroke-width="1.5"/>'
            f'  <circle cx="90" cy="36" r="2.2" fill="{door_stroke}"/>'
            f'  <circle cx="90" cy="52" r="2.2" fill="{door_stroke}"/>'
            f'  <rect x="62" y="88" width="56" height="3.5" rx="1.5" fill="#94a3b8"/>'
            f'</svg>'
        )

    summary_html = f"""
    <div class="ind-summary-bar">
        <div class="ind-summary-pill" style="border-left: 5px solid #123458;">
            TOTAL DRUM: <span style="font-size:15px; color:#123458;">{total_drum}</span>
        </div>
        <div class="ind-summary-pill" style="border-left: 5px solid #16a34a;">
            <span class="ind-dot ind-dot-isi"></span>
            TERISI: <span style="font-size:15px; color:#166534;">{jml_isi}</span>
        </div>
        <div class="ind-summary-pill" style="border-left: 5px solid #dc2626;">
            <span class="ind-dot ind-dot-kosong"></span>
            KOSONG: <span style="font-size:15px; color:#b91c1c;">{jml_kosong}</span>
        </div>
        <div class="ind-summary-pill" style="border-left: 5px solid #d97706;">
            <span class="ind-dot ind-dot-perbaikan"></span>
            PERBAIKAN: <span style="font-size:15px; color:#92400e;">{jml_perbaikan}</span>
        </div>
    </div>
    """

    zonas = [
        ("Gedung A", "DRUM PUTIH (D. Putih 1 – 11)"),
        ("Huni", "DRUM HUNI (D. Huni 1 – 5)"),
        ("Gedung C", "DRUM WARNA (D. Warna 1 – 9)"),
    ]

    zones_html = ""
    for lok_key, lok_label in zonas:
        items = [r for r in records if r["lokasi"] == lok_key]
        if not items:
            continue
        isi_count = sum(1 for r in items if r["status"] == "ISI")
        cards_html = ""
        for item in items:
            st_key = item["status"]
            if st_key == "ISI":
                card_cls = "status-isi"
                dot_cls = "ind-dot-isi"
                badge_text = "PROSES / ISI"
                is_active = True
            elif st_key == "KOSONG":
                card_cls = "status-red"
                dot_cls = "ind-dot-kosong"
                badge_text = "KOSONG"
                is_active = False
            else:
                card_cls = "status-hazard"
                dot_cls = "ind-dot-perbaikan"
                badge_text = "PERBAIKAN"
                is_active = False

            row3_html = (
                f'  <div class="drum-unit-row3">{html.escape(item["info_row3"])}</div>'
                if item.get("info_row3") else '  <div class="drum-unit-row3"></div>'
            )

            cards_html += (
                f'<div class="drum-unit-card {card_cls}">'
                f'  <div class="drum-unit-title">'
                f'    <span>{html.escape(item["drum"])}</span>'
                f'    <span class="ind-dot {dot_cls}" style="width:9px; height:9px;"></span>'
                f'  </div>'
                f'  {make_drum_svg(is_active)}'
                f'  <div class="drum-unit-partai">{html.escape(item["isi"])}</div>'
                f'{row3_html}'
                f'  <div class="drum-unit-badge">{badge_text}</div>'
                f'</div>'
            )

        zones_html += (
            f'<div class="ind-zone-box">'
            f'  <div class="ind-zone-header">'
            f'    <span class="ind-zone-title">🏭 {lok_key} &nbsp;•&nbsp; {lok_label}</span>'
            f'    <span class="ind-zone-sub">Terisi {isi_count} / {len(items)} Drum</span>'
            f'  </div>'
            f'  <div class="ind-drum-grid">{cards_html}</div>'
            f'</div>'
        )

    st.markdown(css + summary_html + zones_html, unsafe_allow_html=True)

@st.fragment(run_every="1h")
def auto_status_drum_section():
    waktu_update = pd.Timestamp.now(tz="Asia/Jakarta").strftime("%d %b %Y, %H:%M WIB")
    st.caption(
        f"Informasi real-time isi drum di lapangan (Sheet: Isi Drum) — Hijau: Terisi • Merah: Kosong • Oranye: Perbaikan  |  "
        f"🔄 Auto-refresh setiap 1 jam (Update terakhir: {waktu_update})"
    )
    try:
        drum_status_records = load_data_status_drum()
        if drum_status_records:
            render_status_drum_board(drum_status_records)
        else:
            st.warning("⚠️ Data Status Drum belum terbaca. Pastikan akses Google Sheets diatur ke **Anyone with the link (Viewer)**.")
    except Exception as e:
        st.error(f"Gagal membaca data Status Drum dari Google Sheets: {e}")

@st.cache_data(ttl=3600)
def load_data_wip():
    df = pd.read_csv(url_wip, dtype=str)
    if any("<!DOCTYPE html>" in str(col) or "<html" in str(col) for col in df.columns):
        return None
    df.columns = df.columns.str.strip()

    if df.shape[1] > 30:
        df['Drum_AE'] = df.iloc[:, 30].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
        df.loc[df['Drum_AE'].isin(['nan', 'None', '<NA>', '']), 'Drum_AE'] = pd.NA
    else:
        df['Drum_AE'] = pd.NA

    df = df[df['WIP'].notna() | df['Article'].notna()].copy()

    text_cols = ['PO', 'Warna', 'Origin', 'Grade', 'Article', 'Status Planning', 'Posisi', 'WIP', 'Status Produksi']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
            df.loc[df[col].isin(['nan', 'None', '<NA>', '']), col] = pd.NA

    for col in ['Lembar', 'Sqft', 'LD Stock']:
        if col in df.columns:
            df[col] = df[col].apply(parse_indo_number)

    date_cols = [
        'Tanggal Retanning', 'Tanggal Bongkar Retanning',
        'Tanggal Pilling Retanning', 'Tanggal Hanging', 'Tanggal Bongkar Hanging'
    ]
    for col in date_cols:
        if col in df.columns:
            df[col] = parse_indo_date(df[col])

    return df

@st.cache_data(ttl=3600)
def load_data_hasil():
    df = pd.read_csv(url_hasil, dtype=str)
    if any("<!DOCTYPE html>" in str(col) or "<html" in str(col) for col in df.columns):
        return None
    df.columns = df.columns.str.strip()

    if df.shape[1] > 31:
        bulan_af = df.iloc[:, 31].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
        bulan_af[bulan_af.isin(['nan', 'None', '<NA>', ''])] = pd.NA
        df['Bulan_AF'] = bulan_af
        df['Bulan'] = bulan_af
    else:
        df['Bulan_AF'] = df['Bulan'] if 'Bulan' in df.columns else pd.NA

    if df.shape[1] > 33:
        kolom_ah = df.iloc[:, 33].fillna('').astype(str).str.strip().str.upper()
    elif 'Jenis PO' in df.columns:
        kolom_ah = df['Jenis PO'].fillna('').astype(str).str.strip().str.upper()
    else:
        kolom_ah = pd.Series([''] * len(df), index=df.index)
    df['Jenis_PO_AH'] = kolom_ah

    if df.shape[1] > 34:
        kolom_ai = df.iloc[:, 34].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
        kolom_ai[kolom_ai.isin(['nan', 'None', '<NA>', ''])] = pd.NA
        df['Lokasi_AI'] = kolom_ai
    elif 'Lokasi' in df.columns:
        df['Lokasi_AI'] = df['Lokasi'].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
    else:
        df['Lokasi_AI'] = pd.NA

    if df.shape[1] > 38:
        kolom_am = df.iloc[:, 38].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
        kolom_am[kolom_am.isin(['nan', 'None', '<NA>', '', '-'])] = pd.NA
        df['Detail_AM'] = kolom_am
    else:
        df['Detail_AM'] = pd.NA

    df = df[df['Jenis_PO_AH'] != '#VALUE!'].copy()
    df = df[df['Lokasi_AI'].fillna('').astype(str).str.strip().str.upper() != 'LAB'].copy()
    df = df[df['Lot'].notna() | df['Artikel'].notna()].copy()

    text_cols = [
        'Tahun', 'Bulan', 'Bulan_AF', 'Week', 'Lot', 'Code', 'Lot Pecahan',
        'Artikel', 'Artikel Tanpa Origin', 'Origin', 'Jenis',
        'Finish Grade', 'Drum', 'Operator I', 'Operator II', 'Jenis PO', 'Lokasi', 'No PU', 'Keterangan PU'
    ]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
            df.loc[df[col].isin(['nan', 'None', '<NA>', '']), col] = pd.NA

    if 'Jenis' in df.columns:
        df['Jenis'] = df['Jenis'].apply(lambda x: x.title() if pd.notna(x) else pd.NA)

    for col in ['Lembar', 'Sqft', 'Real Weight', 'Weight']:
        if col in df.columns:
            df[col] = df[col].apply(parse_indo_number)

    for col in ['Tanggal Proses', 'Tanggal Bongkar']:
        if col in df.columns:
            df[col] = parse_indo_date(df[col])

    return df

@st.cache_data(ttl=3600)
def load_data_finish():
    df_raw = None
    last_err = None

    for csv_url in [url_finish_gviz, url_finish_csv]:
        try:
            temp_df = pd.read_csv(csv_url, dtype=str)
            if not any("<!DOCTYPE html>" in str(col) or "<html" in str(col) for col in temp_df.columns):
                df_raw = temp_df
                break
        except Exception as e:
            last_err = e

    if df_raw is None:
        try:
            df_raw = pd.read_excel(url_finish_xlsx, sheet_name="MASTER DATA", dtype=str)
        except Exception as e:
            if last_err is not None:
                raise last_err
            raise e

    if df_raw is None or df_raw.empty:
        return None

    df_raw.columns = df_raw.columns.astype(str).str.strip()
    header_lookup = {col.strip().upper(): col for col in df_raw.columns}

    col_specs = {
        "Partai": (["PARTAI"], 0),
        "Artikel": (["ARTIKEL"], 1),
        "Origin": (["ORIGIN"], 2),
        "Grade Finish": (["GRADE FINISH"], 3),
        "Jenis": (["JENIS"], 4),
        "Lembar": (["LEMBAR"], 5),
        "Sqft": (["SQFT"], 6),
        "Grade Pickle": (["GRADE PICKLE"], 7),
        "Status": (["STATUS"], 8),
        "%Ingrade": (["%INGRADE", "INGRADE%"], 14),
        "%Downgrade": (["%DOWNGRADE", "DOWNGRADE%"], 18),
        "%Outspec": (["%OUTSPEC", "OUTSPEC%"], 20),
        "%Outgrade": (["%OUTGRADE", "OUTGRADE%"], 22),
        "%Susut": (["%SUSUT", "SUSUT%"], 26),
        "S1%": (["S1%"], 28),
        "S2%": (["S2%"], 30),
        "S3%": (["S3%"], 32),
        "Tebal%": (["TEBAL%"], 34),
        "Tipis%": (["TIPIS%"], 36),
        "Tebal Punggung%": (["TEBAL PUNGGUNG%"], 38),
        "Standar%": (["STANDAR%"], 40),
        "Lighter%": (["LIGHTER%"], 42),
        "Darker%": (["DARKER%"], 44),
        "WTO Muda%": (["WTO MUDA%"], 46),
        "WTO Tua%": (["WTO TUA%"], 48),
        "R%": (["R%"], 60),
        "RPK%": (["RPK%"], 68),
        "RPS%": (["RPS%"], 70),
        "Rapuh%": (["RAPUH%"], 72),
    }

    data_dict = {}
    for clean_name, (aliases, fallback_idx) in col_specs.items():
        matched_series = None
        for alias in aliases:
            if alias in header_lookup:
                matched_series = df_raw[header_lookup[alias]]
                break
        if matched_series is None:
            if fallback_idx < df_raw.shape[1]:
                matched_series = df_raw.iloc[:, fallback_idx]
            else:
                matched_series = pd.Series([pd.NA] * len(df_raw), index=df_raw.index)
        data_dict[clean_name] = matched_series

    df = pd.DataFrame(data_dict)

    text_cols = ["Partai", "Artikel", "Origin", "Grade Finish", "Jenis", "Grade Pickle", "Status"]
    for col in text_cols:
        df[col] = df[col].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
        df.loc[df[col].isin(["nan", "None", "<NA>", "", "-"]), col] = pd.NA

    df = df[df["Partai"].notna()].copy()
    df = df[~df["Partai"].str.upper().isin(["PARTAI", "TOTAL", "GRAND TOTAL", "RATA-RATA", "AVERAGE"])].copy()

    if "Jenis" in df.columns:
        df["Jenis"] = df["Jenis"].apply(lambda x: x.title() if pd.notna(x) else pd.NA)
    if "Status" in df.columns:
        df["Status"] = df["Status"].apply(lambda x: x.upper() if pd.notna(x) else pd.NA)

    for num_col in ["Lembar", "Sqft"]:
        df[num_col] = df[num_col].apply(parse_indo_number)

    pct_cols = [
        "%Ingrade", "%Downgrade", "%Outspec", "%Outgrade",
        "%Susut",
        "S1%", "S2%", "S3%",
        "Tebal%", "Tipis%", "Tebal Punggung%",
        "Standar%", "Lighter%", "Darker%", "WTO Muda%", "WTO Tua%",
        "R%",
        "RPK%", "RPS%", "Rapuh%"
    ]
    for p_col in pct_cols:
        df[p_col] = df[p_col].apply(parse_percent_value)

    return df


# ==============================================================================
# HALAMAN 1: STATUS DRUM (TANPA BANNER FOTO, AUTO-REFRESH 1 JAM)
# ==============================================================================
if menu_pilihan == "Status Drum":
    render_header("STATUS DRUM", show_banner=False)
    auto_status_drum_section()


# ==============================================================================
# HALAMAN 2: WIP PRODUKSI
# ==============================================================================
elif menu_pilihan == "WIP Produksi":
    render_header("DASHBOARD WIP RETANNING")

    try:
        df = load_data_wip()
    except Exception as e:
        st.error(f"Gagal membaca data dari Google Sheets: {e}")
        st.stop()

    if df is None or df.empty:
        st.warning("⚠️ Data belum terbaca. Pastikan akses Google Sheets diatur ke **Anyone with the link (Viewer)**.")
        st.stop()

    # --- 1. DATA WIP (SCORECARD PALING ATAS) ---
    st.subheader("📌 Data WIP")
    kpi_placeholder = st.container()

    st.write("")

    # --- FILTER DATA WIP (CASCADING / SALING MENGIKUTI) ---
    wip_filter_keys = [
        "wip_f_po", "wip_f_wip", "wip_f_art", "wip_f_warna",
        "wip_f_origin", "wip_f_grade", "wip_f_plan"
    ]
    for k in wip_filter_keys:
        if k not in st.session_state:
            st.session_state[k] = []

    wip_active_filters = {
        "PO": st.session_state["wip_f_po"],
        "WIP": st.session_state["wip_f_wip"],
        "Article": st.session_state["wip_f_art"],
        "Warna": st.session_state["wip_f_warna"],
        "Origin": st.session_state["wip_f_origin"],
        "Grade": st.session_state["wip_f_grade"],
        "Status Planning": st.session_state["wip_f_plan"],
    }

    with st.container(border=True):
        hdr_f1, btn_f1 = st.columns([5.5, 1.0])
        with hdr_f1:
            st.markdown(
                f"<div style='font-size:15px; font-weight:700; color:{COLOR_NAVY}; margin-bottom:4px;'>"
                f"🔍 FILTER DATA WIP <span style='font-size:12px; font-weight:500; color:{COLOR_TEAL};'>"
                "(Opsi filter otomatis saling mengikuti data yang dipilih)</span></div>",
                unsafe_allow_html=True
            )
        with btn_f1:
            st.button(
                "🔄 Reset Filter",
                key="reset_wip_btn",
                use_container_width=True,
                on_click=reset_filter_keys,
                args=(wip_filter_keys,)
            )

        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        with f_col1:
            po_list = get_cascading_options(df, "PO", wip_active_filters, "wip_f_po")
            sel_po = st.multiselect("Cari / Pilih Nomor PO", options=po_list, key="wip_f_po", placeholder="Ketik atau pilih PO...")
        with f_col2:
            wip_list = get_cascading_options(df, "WIP", wip_active_filters, "wip_f_wip")
            sel_wip = st.multiselect("Status WIP", options=wip_list, key="wip_f_wip", placeholder="Pilih Status WIP...")
        with f_col3:
            art_list = get_cascading_options(df, "Article", wip_active_filters, "wip_f_art")
            sel_art = st.multiselect("Article", options=art_list, key="wip_f_art", placeholder="Pilih Article...")
        with f_col4:
            warna_list = get_cascading_options(df, "Warna", wip_active_filters, "wip_f_warna")
            sel_warna = st.multiselect("Warna", options=warna_list, key="wip_f_warna", placeholder="Ketik atau pilih Warna...")

        f_col5, f_col6, f_col7, _ = st.columns(4)
        with f_col5:
            origin_list = get_cascading_options(df, "Origin", wip_active_filters, "wip_f_origin")
            sel_origin = st.multiselect("Origin", options=origin_list, key="wip_f_origin", placeholder="Pilih Origin...")
        with f_col6:
            grade_list = get_cascading_options(df, "Grade", wip_active_filters, "wip_f_grade")
            sel_grade = st.multiselect("Grade", options=grade_list, key="wip_f_grade", placeholder="Pilih Grade...")
        with f_col7:
            plan_list = get_cascading_options(df, "Status Planning", wip_active_filters, "wip_f_plan")
            sel_plan = st.multiselect("Status Planning", options=plan_list, key="wip_f_plan", placeholder="Pilih Status Planning...")

    df_filtered = df.copy()
    if sel_po:
        df_filtered = df_filtered[df_filtered['PO'].isin(sel_po)]
    if sel_wip:
        df_filtered = df_filtered[df_filtered['WIP'].isin(sel_wip)]
    if sel_art:
        df_filtered = df_filtered[df_filtered['Article'].isin(sel_art)]
    if sel_warna:
        df_filtered = df_filtered[df_filtered['Warna'].isin(sel_warna)]
    if sel_origin:
        df_filtered = df_filtered[df_filtered['Origin'].isin(sel_origin)]
    if sel_grade:
        df_filtered = df_filtered[df_filtered['Grade'].isin(sel_grade)]
    if sel_plan:
        df_filtered = df_filtered[df_filtered['Status Planning'].isin(sel_plan)]

    with kpi_placeholder:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(render_kpi_card("Total Lot / PO", f"{len(df_filtered):,}", COLOR_NAVY, "rgba(18, 52, 88, 0.08)", COLOR_NAVY), unsafe_allow_html=True)
        with c2:
            st.markdown(render_kpi_card("Total Lembar", f"{df_filtered['Lembar'].sum():,.0f}", COLOR_TEAL, "rgba(78, 141, 156, 0.12)", COLOR_TEAL), unsafe_allow_html=True)
        with c3:
            st.markdown(render_kpi_card("Total Sqft", f"{df_filtered['Sqft'].sum():,.0f}", COLOR_MINT, "rgba(133, 199, 154, 0.18)", COLOR_NAVY), unsafe_allow_html=True)
        with c4:
            ld_val = f"{df_filtered['LD Stock'].mean():.1f} Hari" if not df_filtered.empty else "0.0 Hari"
            st.markdown(render_kpi_card("Rata-rata LD Stock", ld_val, COLOR_TEAL, "rgba(237, 247, 189, 0.45)", COLOR_NAVY), unsafe_allow_html=True)

    st.divider()

    # --- 2. MONITORING STATUS PRODUKSI & WIP (SCORECARD 4 WEEK + TABEL 1 BARIS RAPAT) ---
    st.subheader("🏭 Monitoring Status Produksi & WIP (Posisi RETANNING)")

    st.markdown(
        f"<div style='font-size: 13.5px; font-weight: 700; color: {COLOR_NAVY}; margin-bottom: 4px;'>"
        f"📈 Persentase Pencapaian Target / Week — 4 Week Terakhir (Target: {TARGET_MINGGUAN_SQFT:,.0f} Sqft / Week)</div>",
        unsafe_allow_html=True
    )
    try:
        df_hasil_week_src = load_data_hasil()
    except Exception:
        df_hasil_week_src = None

    rolling_weeks = get_rolling_4_weeks(df_hasil_week_src)
    wk_cols = st.columns(4, gap="small")
    wk_styles = [
        (COLOR_NAVY, "rgba(18, 52, 88, 0.08)"),
        (COLOR_TEAL, "rgba(78, 141, 156, 0.14)"),
        (COLOR_MINT, "rgba(133, 199, 154, 0.22)"),
        (COLOR_TEAL, "rgba(237, 247, 189, 0.50)"),
    ]
    for idx_w, w_info in enumerate(rolling_weeks):
        b_hex, bg_rgba = wk_styles[idx_w % len(wk_styles)]
        status_tag = " • Berjalan" if idx_w == 0 else ""
        with wk_cols[idx_w]:
            st.markdown(
                render_kpi_card(
                    label=f"Week {w_info['week']} ({w_info['tahun']}{status_tag})",
                    value=f"{w_info['persen']:.1f}%",
                    border_hex=b_hex,
                    bg_rgba=bg_rgba,
                    accent_hex=COLOR_NAVY,
                    subtext=f"{w_info['sqft']:,.0f} / {TARGET_MINGGUAN_SQFT:,.0f} Sqft",
                    compact=False
                ),
                unsafe_allow_html=True
            )

    st.write("")
    st.caption("Rincian PO aktif per tahapan WIP pada posisi RETANNING (Stock hingga Hanging; tidak termasuk posisi Tanning dan status Selesai).")

    df_wip_retanning = df_filtered[
        (df_filtered['Posisi'].fillna('').astype(str).str.strip().str.upper() == 'RETANNING') &
        (df_filtered['WIP'].fillna('').astype(str).str.strip().str.upper() != 'SELESAI') &
        (df_filtered['WIP'].notna())
    ].copy()

    mon_col1, _ = st.columns([1.4, 2.6])
    with mon_col1:
        mon_art_options = sorted(df_wip_retanning['Article'].dropna().unique())
        sel_art_mon = st.multiselect(
            "Filter Article (Khusus Tabel Monitoring WIP)",
            options=mon_art_options,
            default=[],
            placeholder="Semua Article..."
        )

    df_wip_mon_tbl = df_wip_retanning.copy()
    if sel_art_mon:
        df_wip_mon_tbl = df_wip_mon_tbl[df_wip_mon_tbl['Article'].isin(sel_art_mon)]

    if not df_wip_mon_tbl.empty:
        df_wip_mon_tbl['_wip_key'] = df_wip_mon_tbl['WIP'].astype(str).str.strip().str.upper()
        wip_groups_map = {}
        for _, row in df_wip_mon_tbl.iterrows():
            k = row['_wip_key']
            if k not in wip_groups_map:
                wip_groups_map[k] = str(row['WIP']).strip()

        sorted_wip_keys = sorted(wip_groups_map.keys(), key=urutan_tahap_wip)
        kolom_tampil = ['PO', 'Warna', 'Article', 'Grade', 'Lembar', 'Sqft']
        kolom_ada = [c for c in kolom_tampil if c in df_wip_mon_tbl.columns]

        grid_cols = st.columns(len(sorted_wip_keys), gap="small")
        for idx_col, w_key in enumerate(sorted_wip_keys):
            w_label = wip_groups_map[w_key]
            df_stage = df_wip_mon_tbl[df_wip_mon_tbl['_wip_key'] == w_key][kolom_ada].sort_values('PO')

            with grid_cols[idx_col]:
                with st.container(border=True):
                    st.markdown(
                        f"<div style='font-size: 14px; font-weight: 700; color: {COLOR_NAVY}; margin-bottom: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;' title='{html.escape(w_label)}'>"
                        f"📌 {html.escape(w_label)}</div>",
                        unsafe_allow_html=True
                    )
                    st.dataframe(
                        df_stage,
                        use_container_width=True,
                        height=250,
                        hide_index=True,
                        column_config={
                            "Lembar": st.column_config.NumberColumn("Lembar", format="%,.0f"),
                            "Sqft": st.column_config.NumberColumn("Sqft", format="%,.2f"),
                        }
                    )
                    sc_po, sc_sqft = st.columns(2, gap="small")
                    with sc_po:
                        st.markdown(
                            render_kpi_card(
                                "Jumlah PO",
                                f"{len(df_stage):,}",
                                COLOR_NAVY,
                                "rgba(18, 52, 88, 0.08)",
                                COLOR_NAVY,
                                compact=True
                            ),
                            unsafe_allow_html=True
                        )
                    with sc_sqft:
                        st.markdown(
                            render_kpi_card(
                                "Total Sqft",
                                f"{df_stage['Sqft'].sum():,.2f}",
                                COLOR_TEAL,
                                "rgba(78, 141, 156, 0.14)",
                                COLOR_NAVY,
                                compact=True
                            ),
                            unsafe_allow_html=True
                        )
    else:
        st.info("Tidak ada lot aktif di posisi RETANNING pada filter yang dipilih.")

    st.divider()

    # --- 3. TIMELINE JADWAL DRUM RETANNING (GANTT MATRIX) ---
    st.subheader("📅 Timeline Proses Produksi Retanning per Drum")
    st.caption("Jadwal penggunaan Drum berdasarkan Tanggal Retanning hingga Tanggal Bongkar Retanning (warna blok berubah mengikuti pergantian Nomor PO).")

    df_drum_src = df_filtered[
        df_filtered['Drum_AE'].isin(DRUM_ORDER) &
        df_filtered['Tanggal Retanning'].notna()
    ].copy()

    if not df_drum_src.empty:
        df_drum_src['_orig_idx'] = range(len(df_drum_src))
        df_drum_src = df_drum_src.sort_values(['Tanggal Retanning', '_orig_idx'], ascending=[True, True])

        po_color_map = {}
        for po_val in df_drum_src['PO'].fillna('-').astype(str):
            if po_val not in po_color_map:
                po_color_map[po_val] = PALETTE_PO[len(po_color_map) % len(PALETTE_PO)]

        schedule = {}
        all_dates = []

        for _, row in df_drum_src.iterrows():
            drum = row['Drum_AE']
            start_dt = row['Tanggal Retanning'].normalize()
            end_dt = row['Tanggal Bongkar Retanning'].normalize() if pd.notna(row['Tanggal Bongkar Retanning']) else start_dt
            if end_dt < start_dt:
                end_dt = start_dt

            warna_str = str(row['Warna']) if pd.notna(row['Warna']) else "-"
            po_str = str(row['PO']) if pd.notna(row['PO']) else "-"
            label = f"{warna_str} ({po_str})"

            for d in pd.date_range(start_dt, end_dt, freq='D'):
                all_dates.append(d)
                key = (drum, d)
                if key not in schedule:
                    schedule[key] = (start_dt, [(label, po_str)])
                else:
                    prev_start, prev_items = schedule[key]
                    if start_dt > prev_start:
                        schedule[key] = (start_dt, [(label, po_str)])
                    elif start_dt == prev_start:
                        if (label, po_str) not in prev_items:
                            prev_items.append((label, po_str))

        min_date = min(all_dates).date()
        max_date = max(all_dates).date()

        if min_date == max_date:
            tgl_mulai = min_date
            tgl_selesai = max_date
            st.info(f"Menampilkan jadwal untuk tanggal: **{format_tgl_indo(pd.to_datetime(min_date))}**")
        else:
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                tgl_mulai = st.date_input("Dari Tanggal:", value=min_date, min_value=min_date, max_value=max_date)
            with col_d2:
                tgl_selesai = st.date_input("Sampai Tanggal:", value=max_date, min_value=min_date, max_value=max_date)

        if not tgl_mulai or not tgl_selesai:
            st.warning("Silakan pilih tanggal mulai dan tanggal selesai.")
        elif tgl_mulai > tgl_selesai:
            st.warning("Tanggal mulai tidak boleh lebih besar dari tanggal selesai.")
        else:
            date_cols = pd.date_range(pd.to_datetime(tgl_mulai), pd.to_datetime(tgl_selesai), freq='D')

            css = f"""
            <style>
            .gantt-wrapper {{
                width: 100%;
                overflow-x: auto;
                max-height: 760px;
                overflow-y: auto;
                border: 2px solid {COLOR_TEAL};
                border-radius: 8px;
                background: #ffffff;
            }}
            .gantt-table {{
                border-collapse: separate;
                border-spacing: 0;
                width: max-content;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                font-size: 12px;
            }}
            .gantt-table th, .gantt-table td {{
                border-right: 1px solid #cbd5e1;
                border-bottom: 1px solid #cbd5e1;
                padding: 8px 10px;
                text-align: center;
                vertical-align: middle;
            }}
            .gantt-table thead th {{
                position: sticky;
                top: 0;
                background: {COLOR_TEAL};
                color: #ffffff;
                font-weight: 600;
                z-index: 2;
                min-width: 155px;
                white-space: nowrap;
                line-height: 1.3;
            }}
            .gantt-table thead th.sticky-col {{
                left: 0;
                z-index: 4;
                min-width: 105px;
                background: {COLOR_NAVY};
            }}
            .gantt-table tbody td.sticky-col {{
                position: sticky;
                left: 0;
                background: #f4f9f9;
                color: {COLOR_NAVY};
                font-weight: 700;
                text-align: left;
                z-index: 3;
                min-width: 105px;
                border-right: 2px solid {COLOR_TEAL};
            }}
            .gantt-cell-filled {{
                font-weight: 600;
                line-height: 1.35;
                min-width: 155px;
                max-width: 185px;
                word-wrap: break-word;
            }}
            .gantt-cell-empty {{
                background: #ffffff;
                color: #cbd5e1;
                min-width: 155px;
            }}
            </style>
            """

            header_cells = '<th class="sticky-col">Drum</th>'
            for d in date_cols:
                header_cells += f"<th>{format_tgl_indo(d, multiline=True)}</th>"

            body_rows = ""
            for drum in DRUM_ORDER:
                row_html = f'<tr><td class="sticky-col">{html.escape(drum)}</td>'
                for d in date_cols:
                    entry = schedule.get((drum, d))
                    if entry:
                        _, items = entry
                        bg_color, txt_color = po_color_map.get(items[-1][1], ("#EDF7BD", "#123458"))
                        cell_text = " / ".join(html.escape(lbl) for lbl, _ in items)
                        tooltip = f"{drum} | {format_tgl_indo(d)} | {cell_text}"
                        row_html += (
                            f'<td class="gantt-cell-filled" title="{tooltip}" '
                            f'style="background-color:{bg_color}; color:{txt_color};">{cell_text}</td>'
                        )
                    else:
                        row_html += '<td class="gantt-cell-empty">-</td>'
                row_html += "</tr>"
                body_rows += row_html

            full_html = f'{css}<div class="gantt-wrapper"><table class="gantt-table"><thead><tr>{header_cells}</tr></thead><tbody>{body_rows}</tbody></table></div>'
            st.markdown(full_html, unsafe_allow_html=True)
    else:
        st.info("Tidak ada data jadwal Drum Retanning pada filter yang dipilih.")

    st.divider()

    with st.expander("📋 Lihat Tabel Detail Data WIP"):
        st.dataframe(df_filtered, use_container_width=True)


# ==============================================================================
# HALAMAN 3: HASIL PRODUKSI (SHEET 'Retanning')
# ==============================================================================
elif menu_pilihan == "Hasil Produksi":
    render_header("DASHBOARD HASIL PRODUKSI RETANNING")

    try:
        df_hasil_all = load_data_hasil()
    except Exception as e:
        st.error(f"Gagal membaca data Hasil Produksi dari Google Sheets: {e}")
        st.stop()

    if df_hasil_all is None or df_hasil_all.empty:
        st.warning("⚠️ Data Hasil Produksi belum terbaca. Pastikan akses Google Sheets diatur ke **Anyone with the link (Viewer)**.")
        st.stop()

    df_hasil = df_hasil_all[~df_hasil_all['Jenis_PO_AH'].str.contains('TRIAL', na=False)].copy()

    # --- 1. SCORECARD DATA HASIL PRODUKSI ---
    st.subheader("📌 Data Hasil Produksi (Retanning)")
    kpi_hasil_placeholder = st.container()

    st.write("")

    # --- FILTER DATA HASIL PRODUKSI (CASCADING / SALING MENGIKUTI) ---
    hasil_filter_keys = [
        "hsl_f_tahun", "hsl_f_bulan", "hsl_f_week",
        "hsl_f_lot", "hsl_f_artikel", "hsl_f_origin", "hsl_f_jenis"
    ]
    for k in hasil_filter_keys:
        if k not in st.session_state:
            st.session_state[k] = []

    hasil_active_filters = {
        "Tahun": st.session_state["hsl_f_tahun"],
        "Bulan_AF": st.session_state["hsl_f_bulan"],
        "Week": st.session_state["hsl_f_week"],
        "Lot": st.session_state["hsl_f_lot"],
        "Artikel": st.session_state["hsl_f_artikel"],
        "Origin": st.session_state["hsl_f_origin"],
        "Jenis": st.session_state["hsl_f_jenis"],
    }

    with st.container(border=True):
        hdr_hf, btn_hf = st.columns([5.5, 1.0])
        with hdr_hf:
            st.markdown(
                f"<div style='font-size:15px; font-weight:700; color:{COLOR_NAVY}; margin-bottom:4px;'>"
                f"🔍 FILTER DATA HASIL PRODUKSI <span style='font-size:12px; font-weight:500; color:{COLOR_TEAL};'>"
                "(Opsi filter otomatis saling mengikuti data yang dipilih • Lokasi Lab &amp; #VALUE! dikecualikan)</span></div>",
                unsafe_allow_html=True
            )
        with btn_hf:
            st.button(
                "🔄 Reset Filter",
                key="reset_hasil_btn",
                use_container_width=True,
                on_click=reset_filter_keys,
                args=(hasil_filter_keys,)
            )

        hf1, hf2, hf3, hf4, hf5, hf6, hf7 = st.columns([0.85, 0.85, 0.8, 1.25, 1.55, 0.9, 0.9])

        with hf1:
            tahun_list = sorted(
                get_cascading_options(df_hasil, "Tahun", hasil_active_filters, "hsl_f_tahun"),
                reverse=True
            )
            sel_tahun = st.multiselect("Tahun", options=tahun_list, key="hsl_f_tahun", placeholder="Semua")
        with hf2:
            bulan_list = get_cascading_options(
                df_hasil,
                "Bulan_AF",
                hasil_active_filters,
                "hsl_f_bulan",
                sort_fn=lambda x: URUTAN_BULAN_SINGKAT.index(x) if x in URUTAN_BULAN_SINGKAT else 99
            )
            sel_bulan = st.multiselect("Bulan", options=bulan_list, key="hsl_f_bulan", placeholder="Semua")
        with hf3:
            week_list = get_cascading_options(
                df_hasil,
                "Week",
                hasil_active_filters,
                "hsl_f_week",
                sort_fn=lambda x: (0, int(float(x))) if str(x).replace('.', '', 1).isdigit() else (1, str(x))
            )
            sel_week = st.multiselect("Week", options=week_list, key="hsl_f_week", placeholder="Semua")
        with hf4:
            lot_list = get_cascading_options(df_hasil, "Lot", hasil_active_filters, "hsl_f_lot")
            sel_lot = st.multiselect("Lot", options=lot_list, key="hsl_f_lot", placeholder="Cari Lot...")
        with hf5:
            art_h_list = get_cascading_options(df_hasil, "Artikel", hasil_active_filters, "hsl_f_artikel")
            sel_art_h = st.multiselect("Artikel", options=art_h_list, key="hsl_f_artikel", placeholder="Cari Artikel...")
        with hf6:
            orig_h_list = get_cascading_options(df_hasil, "Origin", hasil_active_filters, "hsl_f_origin")
            sel_orig_h = st.multiselect("Origin", options=orig_h_list, key="hsl_f_origin", placeholder="Semua")
        with hf7:
            jenis_list = get_cascading_options(df_hasil, "Jenis", hasil_active_filters, "hsl_f_jenis")
            sel_jenis = st.multiselect("Jenis", options=jenis_list, key="hsl_f_jenis", placeholder="Semua")

    def apply_common_filters(df_src, include_year=True):
        out = df_src.copy()
        if include_year and sel_tahun:
            out = out[out['Tahun'].isin(sel_tahun)]
        if sel_bulan:
            out = out[out['Bulan_AF'].isin(sel_bulan)]
        if sel_week:
            out = out[out['Week'].isin(sel_week)]
        if sel_lot:
            out = out[out['Lot'].isin(sel_lot)]
        if sel_art_h:
            out = out[out['Artikel'].isin(sel_art_h)]
        if sel_orig_h:
            out = out[out['Origin'].isin(sel_orig_h)]
        if sel_jenis:
            out = out[out['Jenis'].isin(sel_jenis)]
        return out

    df_h_no_year = apply_common_filters(df_hasil, include_year=False)
    df_h_filtered = apply_common_filters(df_hasil, include_year=True)
    df_h_all_filtered = apply_common_filters(df_hasil_all, include_year=True)

    with kpi_hasil_placeholder:
        hc1, hc2, hc3, hc4 = st.columns(4)
        with hc1:
            st.markdown(render_kpi_card("Total Lot Selesai", f"{len(df_h_filtered):,}", COLOR_NAVY, "rgba(18, 52, 88, 0.08)", COLOR_NAVY), unsafe_allow_html=True)
        with hc2:
            st.markdown(render_kpi_card("Total Lembar", f"{df_h_filtered['Lembar'].sum():,.0f}", COLOR_TEAL, "rgba(78, 141, 156, 0.12)", COLOR_TEAL), unsafe_allow_html=True)
        with hc3:
            st.markdown(render_kpi_card("Total Sqft", f"{df_h_filtered['Sqft'].sum():,.0f}", COLOR_MINT, "rgba(133, 199, 154, 0.18)", COLOR_NAVY), unsafe_allow_html=True)
        with hc4:
            rata_sqft = (df_h_filtered['Sqft'].sum() / len(df_h_filtered)) if not df_h_filtered.empty else 0.0
            st.markdown(render_kpi_card("Rata-rata Sqft / Lot", f"{rata_sqft:,.1f}", COLOR_TEAL, "rgba(237, 247, 189, 0.45)", COLOR_NAVY), unsafe_allow_html=True)

    st.divider()

    # --- 2. GRAFIK TOTAL SQFT PER BULAN & SCORECARD PERSENTASE PER KUARTAL (JAN - DES) ---
    st.subheader("📊 Grafik Ringkasan Hasil Produksi Retanning")

    if not df_h_filtered.empty and df_h_filtered['Bulan_AF'].notna().any():
        bulanan = df_h_filtered[df_h_filtered['Bulan_AF'].notna()].groupby('Bulan_AF', as_index=False)['Sqft'].sum()
        bulanan = bulanan.rename(columns={'Bulan_AF': 'Bulan'})
        bulanan['urutan'] = bulanan['Bulan'].apply(lambda x: URUTAN_BULAN_SINGKAT.index(x) if x in URUTAN_BULAN_SINGKAT else 99)
        bulanan = bulanan.sort_values('urutan')
        bulanan['Label_Sqft'] = bulanan['Sqft'].apply(lambda v: f"{v:,.0f}")

        st.markdown("**Total Sqft per Bulan**")
        fig_bln = px.bar(
            bulanan,
            x='Bulan',
            y='Sqft',
            text='Label_Sqft',
            color_discrete_sequence=[COLOR_TEAL],
            height=360
        )
        fig_bln.update_traces(textposition='outside', marker_line_color=COLOR_NAVY, marker_line_width=1)
        fig_bln.update_layout(
            margin=dict(t=25, b=15, l=10, r=10),
            yaxis_title="Total Sqft",
            xaxis_title=""
        )
        st.plotly_chart(fig_bln, use_container_width=True)

        st.markdown("**Persentase Pencapaian Target Produksi per Kuartal — Januari – Desember (Target: 1.320.000 Sqft / Bulan)**")
        df_q_src = df_h_filtered[df_h_filtered['Bulan_AF'].notna()].copy()
        df_q_src['bulan_num'] = df_q_src['Bulan_AF'].apply(
            lambda b: BULAN_KE_ANGKA.get(str(b).strip().lower(), 99)
        )
        sqft_per_bulan_num = df_q_src.groupby('bulan_num')['Sqft'].sum().to_dict()

        q_row1 = st.columns(2)
        q_row2 = st.columns(2)
        q_containers = [q_row1[0], q_row1[1], q_row2[0], q_row2[1]]

        for q_idx, (q_title, bulan_items) in enumerate(KUARTAL_DEFINISI):
            with q_containers[q_idx]:
                with st.container(border=True):
                    st.markdown(
                        f"<div style='text-align:center; font-size:15px; font-weight:700; color:{COLOR_NAVY}; margin-bottom:8px;'>"
                        f"{q_title}</div>",
                        unsafe_allow_html=True
                    )
                    m_cols = st.columns(3)
                    for m_idx, (b_num, b_nama) in enumerate(bulan_items):
                        sqft_val = sqft_per_bulan_num.get(b_num, 0.0)
                        persen_val = (sqft_val / TARGET_BULANAN_SQFT) * 100
                        border_c = COLOR_NAVY if m_idx == 0 else (COLOR_TEAL if m_idx == 1 else COLOR_MINT)
                        bg_c = (
                            "rgba(18, 52, 88, 0.08)" if m_idx == 0
                            else ("rgba(78, 141, 156, 0.14)" if m_idx == 1 else "rgba(133, 199, 154, 0.22)")
                        )
                        with m_cols[m_idx]:
                            st.markdown(
                                render_kpi_card(
                                    b_nama,
                                    f"{persen_val:.1f}%",
                                    border_c,
                                    bg_c,
                                    COLOR_NAVY,
                                    subtext=f"{sqft_val:,.0f} Sqft",
                                    compact=True
                                ),
                                unsafe_allow_html=True
                            )
    else:
        st.info("Tidak ada data bulanan pada filter yang dipilih.")

    st.divider()

    # --- 3. GRAFIK LINE PENGERJAAN PER WEEK (%) & 3 PIE CHART SHEEP VS GOAT (2024 - 2026) ---
    col_week, col_pie_area = st.columns([1.1, 1.4])

    with col_week:
        st.markdown(f"**Pengerjaan per Week (% Target: {TARGET_MINGGUAN_SQFT:,.0f} Sqft)**")
        if not df_h_filtered.empty and df_h_filtered['Week'].notna().any():
            mingguan = df_h_filtered[df_h_filtered['Week'].notna()].groupby('Week', as_index=False)['Sqft'].sum()
            mingguan['week_num'] = mingguan['Week'].apply(
                lambda x: int(float(x)) if str(x).replace('.', '', 1).isdigit() else 999
            )
            mingguan = mingguan.sort_values(['week_num', 'Week'])
            mingguan['Week_Label'] = mingguan['Week'].apply(lambda w: f"W{w}")
            mingguan['Persen'] = (mingguan['Sqft'] / TARGET_MINGGUAN_SQFT) * 100
            mingguan['Label_Persen'] = mingguan['Persen'].apply(lambda p: f"{p:.1f}%")

            fig_week = px.line(
                mingguan,
                x='Week_Label',
                y='Persen',
                text='Label_Persen',
                markers=True,
                height=390
            )
            fig_week.update_traces(
                line=dict(color=COLOR_TEAL, width=3),
                marker=dict(color=COLOR_NAVY, size=9, line=dict(color=COLOR_CREAM, width=1.5)),
                textposition='top center',
                textfont=dict(size=10, color=COLOR_NAVY),
                hovertemplate="<b>%{x}</b><br>Pencapaian: %{y:.1f}%<extra></extra>"
            )
            max_w_y = max(115.0, mingguan['Persen'].max() * 1.18) if not mingguan.empty else 100.0
            fig_week.update_layout(
                margin=dict(t=30, b=20, l=10, r=10),
                xaxis_title="Week",
                yaxis_title="Persentase Pencapaian (%)",
                yaxis_ticksuffix="%",
                yaxis_range=[0, max_w_y]
            )
            st.plotly_chart(fig_week, use_container_width=True)
        else:
            st.info("Tidak ada data Week pada filter yang dipilih.")

    with col_pie_area:
        with st.container(border=True):
            st.markdown(
                f"<div style='text-align: center; font-size: 16px; font-weight: 700; color: {COLOR_NAVY}; margin-bottom: 6px;'>"
                "Komposisi Sheep &amp; Goat per Tahun (2024 – 2026)</div>",
                unsafe_allow_html=True
            )
            pie_cols = st.columns(3)
            tahun_target = ["2024", "2025", "2026"]

            for idx, thn in enumerate(tahun_target):
                with pie_cols[idx]:
                    df_thn = df_h_no_year[
                        (df_h_no_year['Tahun'] == thn) &
                        (df_h_no_year['Jenis'].isin(['Sheep', 'Goat']))
                    ]
                    if not df_thn.empty:
                        pie_df = df_thn.groupby('Jenis', as_index=False)['Sqft'].sum()
                        fig_pie = px.pie(
                            pie_df,
                            names='Jenis',
                            values='Sqft',
                            hole=0.38,
                            color='Jenis',
                            color_discrete_map={
                                "Sheep": COLOR_TEAL,
                                "Goat": COLOR_MINT
                            },
                            title=f"Tahun {thn}",
                            height=345
                        )
                        fig_pie.update_traces(
                            textposition='inside',
                            textinfo='percent+label',
                            insidetextorientation='radial',
                            marker=dict(line=dict(color=COLOR_NAVY, width=1.2))
                        )
                        fig_pie.update_layout(
                            margin=dict(t=40, b=10, l=5, r=5),
                            showlegend=False,
                            title_x=0.5,
                            title_font=dict(color=COLOR_NAVY)
                        )
                        st.plotly_chart(fig_pie, use_container_width=True)
                    else:
                        st.markdown(f"<div style='text-align:center; font-weight:600; color:{COLOR_NAVY}; margin-top:8px;'>Tahun {thn}</div>", unsafe_allow_html=True)
                        st.info(f"Data {thn} kosong")

    st.divider()

    # --- 4. TOTAL SQFT PENGERJAAN (PO VS PU VS TRIAL PRODUKSI) & TABEL LIST PU (KOLOM AM) ---
    st.subheader("⚖️ Perbandingan Total Sqft (PO vs PU vs TRIAL PRODUKSI) & List Detail PU")

    def map_kategori_ah(val):
        s = str(val).strip().upper()
        if 'TRIAL' in s:
            return 'TRIAL PRODUKSI'
        if s == 'PO':
            return 'PO'
        if s == 'PU':
            return 'PU'
        return None

    df_ah_comp = df_h_all_filtered.copy()
    df_ah_comp['Kategori_AH'] = df_ah_comp['Jenis_PO_AH'].apply(map_kategori_ah)
    df_ah_comp = df_ah_comp[df_ah_comp['Kategori_AH'].notna()].copy()

    kategori_urutan = ['PO', 'PU', 'TRIAL PRODUKSI']
    summary_ah = (
        df_ah_comp.groupby('Kategori_AH', as_index=False)
        .agg(Total_Sqft=('Sqft', 'sum'))
    )
    template_ah = pd.DataFrame({'Kategori_AH': kategori_urutan})
    summary_ah = template_ah.merge(summary_ah, on='Kategori_AH', how='left').fillna({'Total_Sqft': 0.0})

    sum_sqft_all = summary_ah['Total_Sqft'].sum()
    summary_ah['Pct_Sqft'] = (summary_ah['Total_Sqft'] / sum_sqft_all * 100) if sum_sqft_all > 0 else 0.0
    summary_ah['Label_Sqft'] = summary_ah.apply(lambda r: f"{r['Total_Sqft']:,.0f} ({r['Pct_Sqft']:.1f}%)", axis=1)

    ah_color_map = {
        "PO": COLOR_NAVY,
        "PU": COLOR_TEAL,
        "TRIAL PRODUKSI": COLOR_MINT
    }

    col_ah_left, col_pu_right = st.columns([1.15, 1.15])

    with col_ah_left:
        st.markdown("**Total Sqft Pengerjaan: PO vs PU vs TRIAL PRODUKSI (Kolom AH)**")
        fig_ah_sqft = px.bar(
            summary_ah,
            x='Kategori_AH',
            y='Total_Sqft',
            color='Kategori_AH',
            text='Label_Sqft',
            color_discrete_map=ah_color_map,
            height=410
        )
        fig_ah_sqft.update_traces(textposition='outside', marker_line_color=COLOR_NAVY, marker_line_width=1)
        max_sqft_ah = max(100, summary_ah['Total_Sqft'].max() * 1.22)
        fig_ah_sqft.update_layout(
            margin=dict(t=25, b=15, l=10, r=10),
            xaxis_title="",
            yaxis_title="Total Sqft (Sum)",
            yaxis_range=[0, max_sqft_ah],
            showlegend=False
        )
        st.plotly_chart(fig_ah_sqft, use_container_width=True)

    with col_pu_right:
        df_pu_only = df_h_all_filtered[df_h_all_filtered['Jenis_PO_AH'] == 'PU'].copy()
        total_pu_count = len(df_pu_only)
        st.markdown(f"**List PU Dikerjakan — Detail Kolom AM (Total: {total_pu_count:,} PU)**")

        if not df_pu_only.empty:
            df_pu_only['Detail_PU_AM'] = df_pu_only['Detail_AM'].fillna('(Kosong / Belum Diisi)')
            pu_summary_am = (
                df_pu_only.groupby('Detail_PU_AM', as_index=False)
                .agg(
                    Count=('Lot', 'count'),
                    Total_Sqft=('Sqft', 'sum')
                )
                .sort_values(['Count', 'Detail_PU_AM'], ascending=[False, True])
            )
            pu_summary_am = pu_summary_am.rename(columns={'Detail_PU_AM': 'Detail PU (Kolom AM)'})

            st.dataframe(
                pu_summary_am,
                use_container_width=True,
                height=410,
                hide_index=True,
                column_config={
                    "Detail PU (Kolom AM)": st.column_config.TextColumn("Detail PU (Kolom AM)", width="large"),
                    "Count": st.column_config.NumberColumn("Count", format="%,d"),
                    "Total Sqft": st.column_config.NumberColumn("Total Sqft", format="%,.2f"),
                }
            )
        else:
            st.info("Tidak ada data pengerjaan PU pada filter yang dipilih.")

    st.divider()

    # --- 5. STACKED CHART LOKASI (GEDUNG A, GEDUNG C, HUNI) PER BULAN & OVERALL % PEMAKAIAN DRUM ---
    st.subheader("🏢 Distribusi Lokasi Produksi per Bulan & Overall % Pemakaian Drum")
    col_stack, col_util_drum = st.columns([1.45, 1.0])

    lokasi_target = ["Gedung A", "Gedung C", "Huni"]

    def norm_lokasi_ai(val):
        if pd.isna(val):
            return None
        s = str(val).strip().lower()
        if s == "gedung a":
            return "Gedung A"
        if s == "gedung c":
            return "Gedung C"
        if s == "huni":
            return "Huni"
        return None

    df_loc_src = df_h_filtered.copy()
    df_loc_src['Lokasi_Clean'] = df_loc_src['Lokasi_AI'].apply(norm_lokasi_ai)
    df_loc_src = df_loc_src[
        df_loc_src['Lokasi_Clean'].isin(lokasi_target) &
        df_loc_src['Bulan_AF'].notna()
    ].copy()

    with col_stack:
        st.markdown("**Total Sqft per Bulan berdasarkan Lokasi: Gedung A, Gedung C, dan Huni (Target: 1.320.000 Sqft)**")
        if not df_loc_src.empty:
            loc_bulanan = (
                df_loc_src.groupby(['Bulan_AF', 'Lokasi_Clean'], as_index=False)['Sqft']
                .sum()
                .rename(columns={'Bulan_AF': 'Bulan', 'Lokasi_Clean': 'Lokasi'})
            )
            loc_bulanan['urutan'] = loc_bulanan['Bulan'].apply(
                lambda x: URUTAN_BULAN_SINGKAT.index(x) if x in URUTAN_BULAN_SINGKAT else 99
            )
            loc_bulanan = loc_bulanan.sort_values(['urutan', 'Lokasi'])
            loc_bulanan['Label_Segmen'] = loc_bulanan['Sqft'].apply(lambda v: f"{v:,.0f}" if v > 0 else "")

            total_per_bln_loc = loc_bulanan.groupby('Bulan')['Sqft'].sum().max()
            max_y_stack = max(TARGET_BULANAN_SQFT * 1.15, total_per_bln_loc * 1.18)

            fig_stack = px.bar(
                loc_bulanan,
                x='Bulan',
                y='Sqft',
                color='Lokasi',
                text='Label_Segmen',
                barmode='stack',
                category_orders={'Lokasi': lokasi_target},
                color_discrete_map={
                    "Gedung A": COLOR_NAVY,
                    "Gedung C": COLOR_TEAL,
                    "Huni": COLOR_MINT
                },
                height=440
            )
            fig_stack.update_traces(textposition='inside', insidetextanchor='middle')
            fig_stack.add_hline(
                y=TARGET_BULANAN_SQFT,
                line_dash="dash",
                line_color=COLOR_NAVY,
                line_width=2,
                annotation_text="Target: 1.320.000 Sqft",
                annotation_position="top right",
                annotation_font=dict(color=COLOR_NAVY, size=12)
            )
            fig_stack.update_layout(
                margin=dict(t=30, b=20, l=10, r=10),
                xaxis_title="",
                yaxis_title="Total Sqft",
                yaxis_range=[0, max_y_stack],
                legend_title="Lokasi (Kolom AI)"
            )
            st.plotly_chart(fig_stack, use_container_width=True)
        else:
            st.info("Tidak ada data Lokasi Gedung A, Gedung C, atau Huni pada filter yang dipilih.")

    with col_util_drum:
        with st.container(border=True):
            st.markdown(
                f"<div style='text-align: center; font-size: 16px; font-weight: 700; color: {COLOR_NAVY}; margin-bottom: 4px;'>"
                "⚙️ Overall % Pemakaian Drum per Lokasi</div>"
                f"<div style='text-align: center; font-size: 11.5px; color: {COLOR_TEAL}; margin-bottom: 10px;'>"
                "Rata-rata Realisasi Bulanan vs Kapasitas Target / Bulan</div>",
                unsafe_allow_html=True
            )

            if not df_loc_src.empty:
                periode_unik = df_loc_src[['Tahun', 'Bulan_AF']].dropna().drop_duplicates()
                jumlah_bulan_aktif = max(1, len(periode_unik))
                sqft_per_lokasi = df_loc_src.groupby('Lokasi_Clean')['Sqft'].sum().to_dict()
            else:
                jumlah_bulan_aktif = 1
                sqft_per_lokasi = {}

            lokasi_styles = {
                "Gedung A": (COLOR_NAVY, "rgba(18, 52, 88, 0.08)"),
                "Gedung C": (COLOR_TEAL, "rgba(78, 141, 156, 0.14)"),
                "Huni": (COLOR_MINT, "rgba(133, 199, 154, 0.24)"),
            }

            for lok_nama in lokasi_target:
                target_bln = TARGET_LOKASI_BULANAN[lok_nama]
                tot_sqft_lok = sqft_per_lokasi.get(lok_nama, 0.0)
                avg_bln_lok = tot_sqft_lok / jumlah_bulan_aktif
                pct_util = (avg_bln_lok / target_bln) * 100 if target_bln > 0 else 0.0
                b_hex, bg_rgba = lokasi_styles[lok_nama]

                st.markdown(
                    render_drum_util_card(
                        lokasi_nama=lok_nama,
                        persen_val=pct_util,
                        avg_bulanan=avg_bln_lok,
                        target_bulanan=target_bln,
                        total_sqft=tot_sqft_lok,
                        n_bulan=jumlah_bulan_aktif,
                        border_hex=b_hex,
                        bg_rgba=bg_rgba
                    ),
                    unsafe_allow_html=True
                )


# ==============================================================================
# HALAMAN 4: ANALISA HASIL FINISH (SHEET 'MASTER DATA')
# ==============================================================================
elif menu_pilihan == "Analisa Hasil Finish":
    render_header("ANALISA HASIL FINISH")

    try:
        df_fin = load_data_finish()
    except Exception as e:
        st.error(f"Gagal membaca data Analisa Hasil Finish dari Google Sheets: {e}")
        st.stop()

    if df_fin is None or df_fin.empty:
        st.warning("⚠️ Data Analisa Hasil Finish belum terbaca. Pastikan akses Google Sheets diatur ke **Anyone with the link (Viewer)**.")
        st.stop()

    # --- 1. FILTER DATA CASCADING + RANGE SLIDER SQFT ---
    fin_filter_keys = [
        "fin_f_partai", "fin_f_artikel", "fin_f_origin",
        "fin_f_gfinish", "fin_f_gpickle", "fin_f_status"
    ]
    for k in fin_filter_keys:
        if k not in st.session_state:
            st.session_state[k] = []

    sqft_min_global = int(math.floor(df_fin["Sqft"].min())) if not df_fin["Sqft"].isna().all() else 0
    sqft_max_global = int(math.ceil(df_fin["Sqft"].max())) if not df_fin["Sqft"].isna().all() else 10000
    if sqft_max_global <= sqft_min_global:
        sqft_max_global = sqft_min_global + 1

    if "fin_f_sqft_range" not in st.session_state:
        st.session_state["fin_f_sqft_range"] = (sqft_min_global, sqft_max_global)
    else:
        cur_min, cur_max = st.session_state["fin_f_sqft_range"]
        clamped_min = max(sqft_min_global, min(int(cur_min), sqft_max_global))
        clamped_max = max(clamped_min, min(int(cur_max), sqft_max_global))
        st.session_state["fin_f_sqft_range"] = (clamped_min, clamped_max)

    aktif_min_sqft, aktif_max_sqft = st.session_state["fin_f_sqft_range"]
    df_fin_sqft_base = df_fin[
        (df_fin["Sqft"] >= aktif_min_sqft) &
        (df_fin["Sqft"] <= aktif_max_sqft)
    ]

    fin_active_filters = {
        "Partai": st.session_state["fin_f_partai"],
        "Artikel": st.session_state["fin_f_artikel"],
        "Origin": st.session_state["fin_f_origin"],
        "Grade Finish": st.session_state["fin_f_gfinish"],
        "Grade Pickle": st.session_state["fin_f_gpickle"],
        "Status": st.session_state["fin_f_status"],
    }

    with st.container(border=True):
        hdr_ff, btn_ff = st.columns([5.5, 1.0])
        with hdr_ff:
            st.markdown(
                f"<div style='font-size:15px; font-weight:700; color:{COLOR_NAVY}; margin-bottom:4px;'>"
                f"🔍 FILTER DATA ANALISA HASIL FINISH <span style='font-size:12px; font-weight:500; color:{COLOR_TEAL};'>"
                "(Opsi filter otomatis saling mengikuti data yang dipilih)</span></div>",
                unsafe_allow_html=True
            )
        with btn_ff:
            st.button(
                "🔄 Reset Filter",
                key="reset_finish_btn",
                use_container_width=True,
                on_click=reset_filter_keys,
                args=(fin_filter_keys, ["fin_f_sqft_range"])
            )

        ff1, ff2, ff3, ff4 = st.columns(4)
        with ff1:
            partai_opts = get_cascading_options(df_fin_sqft_base, "Partai", fin_active_filters, "fin_f_partai")
            sel_partai = st.multiselect("Partai", options=partai_opts, key="fin_f_partai", placeholder="Pilih Partai...")
        with ff2:
            artikel_opts = get_cascading_options(df_fin_sqft_base, "Artikel", fin_active_filters, "fin_f_artikel")
            sel_artikel_fin = st.multiselect("Artikel", options=artikel_opts, key="fin_f_artikel", placeholder="Pilih Artikel...")
        with ff3:
            origin_opts = get_cascading_options(df_fin_sqft_base, "Origin", fin_active_filters, "fin_f_origin")
            sel_origin_fin = st.multiselect("Origin", options=origin_opts, key="fin_f_origin", placeholder="Pilih Origin...")
        with ff4:
            gfinish_opts = get_cascading_options(df_fin_sqft_base, "Grade Finish", fin_active_filters, "fin_f_gfinish")
            sel_gfinish = st.multiselect("Grade Finish", options=gfinish_opts, key="fin_f_gfinish", placeholder="Pilih Grade Finish...")

        ff5, ff6, ff_sqft = st.columns([1.0, 1.0, 2.0])
        with ff5:
            gpickle_opts = get_cascading_options(df_fin_sqft_base, "Grade Pickle", fin_active_filters, "fin_f_gpickle")
            sel_gpickle = st.multiselect("Grade Pickle", options=gpickle_opts, key="fin_f_gpickle", placeholder="Pilih Grade Pickle...")
        with ff6:
            status_opts = get_cascading_options(df_fin_sqft_base, "Status", fin_active_filters, "fin_f_status")
            sel_status_fin = st.multiselect("Status", options=status_opts, key="fin_f_status", placeholder="Pilih Status...")
        with ff_sqft:
            sel_sqft_range = st.slider(
                "Rentang Sqft (Min – Max)",
                min_value=sqft_min_global,
                max_value=sqft_max_global,
                step=1,
                key="fin_f_sqft_range"
            )

    df_fin_filtered = df_fin[
        (df_fin["Sqft"] >= sel_sqft_range[0]) &
        (df_fin["Sqft"] <= sel_sqft_range[1])
    ].copy()
    if sel_partai:
        df_fin_filtered = df_fin_filtered[df_fin_filtered["Partai"].isin(sel_partai)]
    if sel_artikel_fin:
        df_fin_filtered = df_fin_filtered[df_fin_filtered["Artikel"].isin(sel_artikel_fin)]
    if sel_origin_fin:
        df_fin_filtered = df_fin_filtered[df_fin_filtered["Origin"].isin(sel_origin_fin)]
    if sel_gfinish:
        df_fin_filtered = df_fin_filtered[df_fin_filtered["Grade Finish"].isin(sel_gfinish)]
    if sel_gpickle:
        df_fin_filtered = df_fin_filtered[df_fin_filtered["Grade Pickle"].isin(sel_gpickle)]
    if sel_status_fin:
        df_fin_filtered = df_fin_filtered[df_fin_filtered["Status"].isin(sel_status_fin)]

    if df_fin_filtered.empty:
        st.info("Tidak ada data yang sesuai dengan kombinasi filter yang dipilih.")
        st.stop()

    # Ringkasan singkat jumlah partai aktif
    c_top1, c_top2, c_top3 = st.columns(3)
    with c_top1:
        st.markdown(render_kpi_card("Jumlah Partai Terpilih", f"{df_fin_filtered['Partai'].nunique():,}", COLOR_NAVY, "rgba(18, 52, 88, 0.08)", COLOR_NAVY, compact=True), unsafe_allow_html=True)
    with c_top2:
        st.markdown(render_kpi_card("Total Lembar", f"{df_fin_filtered['Lembar'].sum():,.0f}", COLOR_TEAL, "rgba(78, 141, 156, 0.12)", COLOR_TEAL, compact=True), unsafe_allow_html=True)
    with c_top3:
        st.markdown(render_kpi_card("Total Sqft", f"{df_fin_filtered['Sqft'].sum():,.0f}", COLOR_MINT, "rgba(133, 199, 154, 0.18)", COLOR_NAVY, compact=True), unsafe_allow_html=True)

    st.divider()

    # Agregasi per Nomor Partai (menjaga urutan kemunculan data)
    df_fin_filtered["_order"] = range(len(df_fin_filtered))
    partai_order = (
        df_fin_filtered.groupby("Partai", as_index=False)["_order"]
        .min()
        .sort_values("_order")["Partai"]
        .tolist()
    )

    def render_finish_line_section(judul_grafik, metrik_cols, color_map, chart_key):
        st.subheader(judul_grafik)
        agg_df = (
            df_fin_filtered.groupby("Partai", as_index=False)[metrik_cols]
            .mean()
        )
        agg_df["Partai"] = pd.Categorical(agg_df["Partai"], categories=partai_order, ordered=True)
        agg_df = agg_df.sort_values("Partai")

        # Hitung rata-rata persentase keseluruhan dari baris terfilter
        avg_values = {col: df_fin_filtered[col].mean(skipna=True) for col in metrik_cols}

        # --- SCORECARD RATA-RATA PERSENTASE DI ATAS GRAFIK (HORIZONTAL) ---
        card_cols = st.columns(len(metrik_cols), gap="small")
        for idx_m, m_col in enumerate(metrik_cols):
            val_avg = avg_values.get(m_col, float("nan"))
            val_str = f"{val_avg:.2f}%" if pd.notna(val_avg) else "0.00%"
            c_hex = color_map.get(m_col, COLOR_NAVY)
            with card_cols[idx_m]:
                st.markdown(
                    render_kpi_card(
                        label=f"Rata-rata {m_col}",
                        value=val_str,
                        border_hex=c_hex,
                        bg_rgba="rgba(255, 255, 255, 0.90)",
                        accent_hex=COLOR_NAVY,
                        compact=True
                    ),
                    unsafe_allow_html=True
                )

        # --- FILTER KOMBINASI METRIK KHUSUS GRAFIK (UNTUK GRAFIK MULTI-GARIS) ---
        if len(metrik_cols) > 1:
            selected_metriks = st.multiselect(
                "Tampilkan Garis Metrik pada Grafik:",
                options=metrik_cols,
                default=metrik_cols,
                key=f"chart_metric_filter_{chart_key}",
                placeholder="Pilih metrik yang ingin ditampilkan..."
            )
            if not selected_metriks:
                st.info("Pilih minimal satu metrik pada filter di atas untuk menampilkan grafik.")
                st.divider()
                return
        else:
            selected_metriks = metrik_cols

        # --- GRAFIK GARIS LEBAR PENUH DENGAN UNIFIED HOVER & DATA LABEL KONDISIONAL (1-20 DATA) ---
        long_df = agg_df.melt(
            id_vars=["Partai"],
            value_vars=selected_metriks,
            var_name="Kategori",
            value_name="Persen"
        ).dropna(subset=["Persen"])

        if not long_df.empty:
            jumlah_partai_tampil = long_df["Partai"].nunique()
            tampilkan_data_label = (1 <= jumlah_partai_tampil <= 20)

            max_val = float(long_df["Persen"].max())
            max_y = max(5.0, max_val * (1.22 if tampilkan_data_label else 1.15))

            if tampilkan_data_label:
                long_df["Label_Persen"] = long_df["Persen"].apply(lambda v: f"{v:.1f}%")
                fig = px.line(
                    long_df,
                    x="Partai",
                    y="Persen",
                    color="Kategori",
                    text="Label_Persen",
                    markers=True,
                    color_discrete_map=color_map,
                    category_orders={"Partai": partai_order, "Kategori": selected_metriks},
                    height=440
                )
                fig.update_traces(
                    mode="lines+markers+text",
                    line=dict(width=2.5),
                    marker=dict(size=7),
                    textposition="top center",
                    textfont=dict(size=10, color=COLOR_NAVY),
                    connectgaps=True,
                    hovertemplate="%{y:.2f}%<extra>%{fullData.name}</extra>"
                )
            else:
                fig = px.line(
                    long_df,
                    x="Partai",
                    y="Persen",
                    color="Kategori",
                    markers=True,
                    color_discrete_map=color_map,
                    category_orders={"Partai": partai_order, "Kategori": selected_metriks},
                    height=440
                )
                fig.update_traces(
                    mode="lines+markers",
                    line=dict(width=2.5),
                    marker=dict(size=7),
                    connectgaps=True,
                    hovertemplate="%{y:.2f}%<extra>%{fullData.name}</extra>"
                )

            fig.update_layout(
                margin=dict(t=40, b=45, l=15, r=15),
                hovermode="x unified",
                hoverlabel=dict(
                    bgcolor="rgba(255, 255, 255, 0.96)",
                    bordercolor=COLOR_NAVY,
                    font=dict(size=12.5, color=COLOR_NAVY)
                ),
                xaxis_title="Nomor Partai (Lot)",
                xaxis=dict(
                    type="category",
                    tickangle=-45
                ),
                yaxis_title="Persentase (%)",
                yaxis_ticksuffix="%",
                yaxis_range=[0, max_y],
                legend_title="",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Data persentase tidak tersedia pada filter ini.")

        st.divider()

    # --- GRAFIK 1: %Ingrade, %Downgrade, %Outspec, %Outgrade ---
    render_finish_line_section(
        "1️⃣ Grafik Grade (%Ingrade, %Downgrade, %Outspec, %Outgrade)",
        ["%Ingrade", "%Downgrade", "%Outspec", "%Outgrade"],
        {
            "%Ingrade": COLOR_NAVY,
            "%Downgrade": COLOR_AMBER,
            "%Outspec": COLOR_TEAL,
            "%Outgrade": COLOR_CORAL,
        },
        chart_key="grade"
    )

    # --- GRAFIK 2: %Susut ---
    render_finish_line_section(
        "2️⃣ Grafik Susut (%Susut)",
        ["%Susut"],
        {
            "%Susut": COLOR_TEAL,
        },
        chart_key="susut"
    )

    # --- GRAFIK 3: S1%, S2%, S3% ---
    render_finish_line_section(
        "3️⃣ Grafik Seleksi Size (S1%, S2%, S3%)",
        ["S1%", "S2%", "S3%"],
        {
            "S1%": COLOR_NAVY,
            "S2%": COLOR_TEAL,
            "S3%": COLOR_MINT,
        },
        chart_key="size"
    )

    # --- GRAFIK 4: Tebal%, Tipis%, Tebal Punggung% ---
    render_finish_line_section(
        "4️⃣ Grafik Ketebalan (Tebal%, Tipis%, Tebal Punggung%)",
        ["Tebal%", "Tipis%", "Tebal Punggung%"],
        {
            "Tebal%": COLOR_NAVY,
            "Tipis%": COLOR_TEAL,
            "Tebal Punggung%": COLOR_AMBER,
        },
        chart_key="ketebalan"
    )

    # --- GRAFIK 5: Standar%, Lighter%, Darker%, WTO Muda%, WTO Tua% ---
    render_finish_line_section(
        "5️⃣ Grafik Warna / Shade (Standar%, Lighter%, Darker%, WTO Muda%, WTO Tua%)",
        ["Standar%", "Lighter%", "Darker%", "WTO Muda%", "WTO Tua%"],
        {
            "Standar%": COLOR_NAVY,
            "Lighter%": COLOR_MINT,
            "Darker%": COLOR_TEAL,
            "WTO Muda%": COLOR_AMBER,
            "WTO Tua%": COLOR_CORAL,
        },
        chart_key="warna"
    )

    # --- GRAFIK 6: R% ---
    render_finish_line_section(
        "6️⃣ Grafik Reject (R%)",
        ["R%"],
        {
            "R%": COLOR_CORAL,
        },
        chart_key="reject"
    )

    # --- GRAFIK 7: RPK%, RPS%, Rapuh% ---
    render_finish_line_section(
        "7️⃣ Grafik Rincian Reject Fisik (RPK%, RPS%, Rapuh%)",
        ["RPK%", "RPS%", "Rapuh%"],
        {
            "RPK%": COLOR_NAVY,
            "RPS%": COLOR_TEAL,
            "Rapuh%": COLOR_CORAL,
        },
        chart_key="reject_fisik"
    )

    with st.expander("📋 Lihat Tabel Detail Data Hasil Finish"):
        st.dataframe(df_fin_filtered.drop(columns=["_order"], errors="ignore"), use_container_width=True)
