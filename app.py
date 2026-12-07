import streamlit as st
import pandas as pd
import plotly.express as px
import html
import re

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Dashboard WIP Retanning", layout="wide")
st.title("📊 Dashboard Inventory Control - WIP Retanning")

# --- KONEKSI LANGSUNG KE GOOGLE SHEETS (AMBIL SEMUA BARIS) ---
SHEET_ID = "1vdi-eF27WHpqUUTIJOvShgQAEPssuAG87pCaOnnQ31Y"
GID = "0"
url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"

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

def format_tgl_indo(dt, multiline=False):
    hari = HARI_INDO[dt.weekday()]
    tgl = f"{dt.day} {BULAN_INDO[dt.month]} {dt.year}"
    if multiline:
        return f"<span style='font-size:11px; color:#93c5fd;'>{hari}</span><br>{tgl}"
    return f"{hari}, {tgl}"

PALETTE_PO = [
    ("#DBEAFE", "#1E3A8A"), ("#FEF3C7", "#78350F"), ("#DCFCE7", "#14532D"),
    ("#FCE7F3", "#831843"), ("#E0E7FF", "#312E81"), ("#FFEDD5", "#7C2D12"),
    ("#CCFBF1", "#134E4A"), ("#F3E8FF", "#581C87"), ("#FEE2E2", "#7F1D1D"),
    ("#ECFCCB", "#365314"), ("#CFFAFE", "#164E63"), ("#FAE8FF", "#701A75"),
    ("#FEF9C3", "#713F12"), ("#E2E8F0", "#0F172A"), ("#D1FAE5", "#064E3B"),
    ("#FFE4E6", "#881337")
]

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

def parse_indo_date(series, default_year=2026):
    bulan_map = {
        r'\bMei\b': 'May', r'\bAgu\b': 'Aug', r'\bAgs\b': 'Aug',
        r'\bOkt\b': 'Oct', r'\bDes\b': 'Dec', r'\bJan\b': 'Jan',
        r'\bFeb\b': 'Feb', r'\bMar\b': 'Mar', r'\bApr\b': 'Apr',
        r'\bJun\b': 'Jun', r'\bJul\b': 'Jul', r'\bSep\b': 'Sep'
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

@st.cache_data(ttl=60)
def load_data():
    df = pd.read_csv(url, dtype=str)
    
    if any("<!DOCTYPE html>" in str(col) or "<html" in str(col) for col in df.columns):
        return None
        
    df.columns = df.columns.str.strip()
    
    # Ambil Kolom AE (index ke-30) secara langsung untuk jadwal Drum Retanning
    if df.shape[1] > 30:
        df['Drum_AE'] = df.iloc[:, 30].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
        df.loc[df['Drum_AE'].isin(['nan', 'None', '<NA>', '']), 'Drum_AE'] = pd.NA
    else:
        df['Drum_AE'] = pd.NA
    
    # Hapus baris total/filter di baris ke-2 (yang kolom WIP & Article-nya kosong)
    df = df[df['WIP'].notna() | df['Article'].notna()].copy()
    
    # Bersihkan spasi berlebih pada kolom teks agar filter rapi
    text_cols = ['PO', 'Warna', 'Origin', 'Grade', 'Article', 'Status Planning', 'Posisi', 'WIP', 'Status Produksi']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA)
            df.loc[df[col].isin(['nan', 'None', '<NA>', '']), col] = pd.NA
    
    # Bersihkan tipe data angka
    for col in ['Lembar', 'Sqft', 'LD Stock']:
        if col in df.columns:
            df[col] = df[col].apply(parse_indo_number)
            
    # Bersihkan tipe data tanggal proses
    date_cols = [
        'Tanggal Retanning', 'Tanggal Bongkar Retanning',
        'Tanggal Pilling Retanning', 'Tanggal Hanging', 'Tanggal Bongkar Hanging'
    ]
    for col in date_cols:
        if col in df.columns:
            df[col] = parse_indo_date(df[col])
            
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Gagal membaca data dari Google Sheets: {e}")
    st.stop()

if df is None or df.empty:
    st.warning("⚠️ Data belum terbaca. Pastikan akses Google Sheets diatur ke **Anyone with the link (Viewer)**.")
    st.stop()

# ==========================================
# FILTER INTERAKTIF (KOSONG = TAMPIL SEMUA)
# ==========================================
st.sidebar.header("🔍 Filter Data")
st.sidebar.caption("Klik atau ketik untuk mencari. Biarkan kosong untuk menampilkan semua data.")

po_list = sorted(df['PO'].dropna().unique())
sel_po = st.sidebar.multiselect("Cari / Pilih Nomor PO", options=po_list, default=[], placeholder="Ketik atau pilih Nomor PO...")

wip_list = sorted(df['WIP'].dropna().unique())
sel_wip = st.sidebar.multiselect("Status WIP", options=wip_list, default=[], placeholder="Pilih Status WIP...")

art_list = sorted(df['Article'].dropna().unique())
sel_art = st.sidebar.multiselect("Article", options=art_list, default=[], placeholder="Pilih Article...")

warna_list = sorted(df['Warna'].dropna().unique())
sel_warna = st.sidebar.multiselect("Warna", options=warna_list, default=[], placeholder="Ketik atau pilih Warna...")

origin_list = sorted(df['Origin'].dropna().unique())
sel_origin = st.sidebar.multiselect("Origin", options=origin_list, default=[], placeholder="Pilih Origin...")

grade_list = sorted(df['Grade'].dropna().unique())
sel_grade = st.sidebar.multiselect("Grade", options=grade_list, default=[], placeholder="Pilih Grade...")

plan_list = sorted(df['Status Planning'].dropna().unique())
sel_plan = st.sidebar.multiselect("Status Planning", options=plan_list, default=[], placeholder="Pilih Status Planning...")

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

# ==========================================
# 1. KARTU RINGKASAN KPI (PALET #4E8D9C & #85C79A + BORDER)
# ==========================================
st.subheader("📌 Ringkasan Utama (KPI)")

def render_kpi_card(label, value, border_hex, bg_rgba, accent_hex):
    return f"""
    <div style="
        border: 2px solid {border_hex};
        border-left: 7px solid {border_hex};
        background-color: {bg_rgba};
        border-radius: 10px;
        padding: 16px 18px;
        margin-bottom: 8px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    ">
        <div style="
            font-size: 13px;
            font-weight: 600;
            color: {accent_hex};
            letter-spacing: 0.3px;
            margin-bottom: 6px;
            text-transform: uppercase;
        ">{label}</div>
        <div style="
            font-size: 28px;
            font-weight: 700;
            line-height: 1.2;
        ">{value}</div>
    </div>
    """

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(
        render_kpi_card(
            "Total Lot / PO",
            f"{len(df_filtered):,}",
            border_hex="#
