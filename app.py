import streamlit as st
import pandas as pd
import plotly.express as px
from urllib.parse import quote
import re

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Dashboard WIP Retanning", layout="wide")
st.title("📊 Dashboard Inventory Control - WIP Retanning")

# --- KONEKSI LANGSUNG KE GOOGLE SHEETS ---
SHEET_ID = "1vdi-eF27WHpqUUTIJOvShgQAEPssuAG87pCaOnnQ31Y"
SHEET_NAME = "WIP"
url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={quote(SHEET_NAME)}&headers=1"

def parse_indo_number(val):
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if not s or s.lower() in ['nan', 'none', '-']:
        return 0.0
    # Format Indonesia: 1.234.567,89 -> hapus titik ribuan, ubah koma jadi titik desimal
    if ',' in s and '.' in s:
        if s.rfind(',') > s.rfind('.'):
            s = s.replace('.', '').replace(',', '.')
        else:
            s = s.replace(',', '')
    elif '.' in s:
        parts = s.split('.')
        # Jika setelah titik ada 3 digit (misal 1.710 atau 3.566), itu pemisah ribuan
        if len(parts[-1]) == 3 and all(p.isdigit() for p in parts):
            s = s.replace('.', '')
    elif ',' in s:
        s = s.replace(',', '.')
    s = re.sub(r'[^\d.-]', '', s)
    try:
        return float(s) if s else 0.0
    except ValueError:
        return 0.0

def parse_indo_date(series):
    s = series.astype(str).str.strip()
    # Ubah singkatan bulan Indonesia ke Inggris agar terbaca otomatis
    bulan_map = {
        r'\bMei\b': 'May', r'\bAgu\b': 'Aug', r'\bAgs\b': 'Aug',
        r'\bOkt\b': 'Oct', r'\bDes\b': 'Dec', r'\bJan\b': 'Jan',
        r'\bFeb\b': 'Feb', r'\bMar\b': 'Mar', r'\bApr\b': 'Apr',
        r'\bJun\b': 'Jun', r'\bJul\b': 'Jul', r'\bSep\b': 'Sep'
    }
    for indo, eng in bulan_map.items():
        s = s.str.replace(indo, eng, regex=True, case=False)
    return pd.to_datetime(s, dayfirst=True, errors='coerce')

@st.cache_data(ttl=60)
def load_data():
    df = pd.read_csv(url, dtype=str)  # Baca sebagai teks dulu agar titik ribuan tidak rusak
    
    if any("<!DOCTYPE html>" in str(col) or "<html" in str(col) for col in df.columns):
        return None
        
    df.columns = df.columns.str.strip()
    
    # Hapus baris total di baris paling atas (yang kolom WIP & Article-nya kosong)
    df = df[df['WIP'].notna() | df['Article'].notna()].copy()
    
    # Bersihkan angka dengan format Indonesia
    for col in ['Lembar', 'Sqft', 'LD Stock']:
        if col in df.columns:
            df[col] = df[col].apply(parse_indo_number)
            
    # Bersihkan tanggal proses (Kolom Z sampai AD)
    date_cols = [
        'Tanggal Retanning', 'Tanggal Bongkar Retanning',
        'Tanggal Pilling Retanning', 'Tanggal Hanging', 'Tanggal Bongkar Hanging'
    ]
    for col in date_cols:
        if col in df.columns:
            df[col] = parse_indo_date(df[col])
            
    # Ambil 4 digit tahun (misal 2025, 2026) langsung dari kolom TAHUN PO
    if 'TAHUN PO' in df.columns:
        df['Tahun'] = df['TAHUN PO'].astype(str).str.extract(r'(20\d{2})')[0].fillna('Lainnya')
    else:
        df['Tahun'] = 'Semua'
        
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Gagal membaca data dari Google Sheets: {e}")
    st.stop()

if df is None or df.empty:
    st.warning("⚠️ Data belum terbaca. Pastikan akses Google Sheets sudah diatur ke **Anyone with the link (Viewer)**.")
    st.stop()

# ==========================================
# 4. FILTER INTERAKTIF (SIDEBAR)
# ==========================================
st.sidebar.header("🔍 Filter Data")

tahun_list = sorted(df['Tahun'].unique())
sel_tahun = st.sidebar.multiselect("Tahun PO", tahun_list, default=tahun_list)

wip_list = sorted(df['WIP'].dropna().unique())
sel_wip = st.sidebar.multiselect("Status WIP (Kolom W)", wip_list, default=wip_list)

prod_list = sorted(df['Status Produksi'].dropna().unique())
sel_prod = st.sidebar.multiselect("Status Produksi", prod_list, default=prod_list)

art_list = sorted(df['Article'].dropna().unique())
sel_art = st.sidebar.multiselect("Article", art_list, default=art_list)

search_po = st.sidebar.text_input("Cari Nomor PO (opsional)", "")

df_filtered = df[
    (df['Tahun'].isin(sel_tahun)) &
    (df['WIP'].isin(sel_wip)) &
    (df['Status Produksi'].isin(sel_prod)) &
    (df['Article'].isin(sel_art))
]

if search_po:
    df_filtered = df_filtered[df_filtered['PO'].astype(str).str.contains(search_po, case=False, na=False)]

# ==========================================
# 1. KARTU RINGKASAN KPI
# ==========================================
st.subheader("📌 Ringkasan Utama (KPI)")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Lot / PO", f"{len(df_filtered):,}")
c2.metric("Total Lembar", f"{df_filtered['Lembar'].sum():,.0f}")
c3.metric("Total Sqft", f"{df_filtered['Sqft'].sum():,.0f}")
c4.metric("Rata-rata LD Stock", f"{df_filtered['LD Stock'].mean():.1f} Hari")

st.divider()

# ==========================================
# 2. MONITORING STATUS PRODUKSI & WIP (KOLOM W)
# ==========================================
st.subheader("🏭 Monitoring Status Produksi & WIP (Kolom W)")
col_kiri, col_kanan = st.columns(2)

with col_kiri:
    wip_summary = df_filtered.groupby('WIP', as_index=False).agg(
        Jumlah_PO=('PO', 'count'),
        Total_Sqft=('Sqft', 'sum')
    ).sort_values('Jumlah_PO', ascending=False)
    
    fig_wip = px.bar(
        wip_summary, x='WIP', y='Jumlah_PO', color='WIP',
        text='Jumlah_PO', title="Jumlah Lot / PO Berdasarkan Status WIP (Kolom W)"
    )
    fig_wip.update_traces(textposition='outside')
    st.plotly_chart(fig_wip, use_container_width=True)

with col_kanan:
    prod_wip = df_filtered.groupby(['Status Produksi', 'WIP'], as_index=False).agg(
        Total_Sqft=('Sqft', 'sum')
    )
    fig_prod = px.bar(
        prod_wip, x='Status Produksi', y='Total_Sqft', color='WIP',
        barmode='group', title="Distribusi Sqft: Status Produksi vs WIP"
    )
    st.plotly_chart(fig_prod, use_container_width=True)

st.divider()

# ==========================================
# 3. GANTT CHART TIMELINE PROSES (KOLOM Z - AD)
# ==========================================
st.subheader("📅 Timeline Proses Produksi (Gantt Chart Kolom Z – AD)")
st.caption("Menampilkan jadwal proses per PO: Retanning (Z–AA), Pilling (AB), dan Hanging (AC–AD).")

df_dates = df_filtered.dropna(subset=['Tanggal Retanning']).sort_values('Tanggal Retanning', ascending=False)

jumlah_tampil = st.slider("Jumlah PO terbaru yang ditampilkan di Gantt Chart:", min_value=5, max_value=50, value=15)
df_gantt_src = df_dates.head(jumlah_tampil)

gantt_rows = []
for _, row in df_gantt_src.iterrows():
    label_po = f"{row['PO']} ({row['Warna']})"
    
    # Tahap 1: Retanning (Kolom Z ke Kolom AA)
    if pd.notna(row['Tanggal Retanning']):
        end_ret = row['Tanggal Bongkar Retanning'] if pd.notna(row['Tanggal Bongkar Retanning']) else row['Tanggal Retanning'] + pd.Timedelta(days=1)
        if end_ret <= row['Tanggal Retanning']:
            end_ret = row['Tanggal Retanning'] + pd.Timedelta(days=1)
        gantt_rows.append(dict(PO=label_po, Proses="1. Retanning (Z–AA)", Mulai=row['Tanggal Retanning'], Selesai=end_ret))
        
    # Tahap 2: Pilling Retanning (Kolom AB ke Kolom AC / +1 hari)
    if pd.notna(row['Tanggal Pilling Retanning']):
        end_pil = row['Tanggal Hanging'] if (pd.notna(row['Tanggal Hanging']) and row['Tanggal Hanging'] > row['Tanggal Pilling Retanning']) else row['Tanggal Pilling Retanning'] + pd.Timedelta(days=1)
        gantt_rows.append(dict(PO=label_po, Proses="2. Pilling (AB)", Mulai=row['Tanggal Pilling Retanning'], Selesai=end_pil))
        
    # Tahap 3: Hanging (Kolom AC ke Kolom AD)
    if pd.notna(row['Tanggal Hanging']):
        end_hang = row['Tanggal Bongkar Hanging'] if pd.notna(row['Tanggal Bongkar Hanging']) else row['Tanggal Hanging'] + pd.Timedelta(days=1)
        if end_hang <= row['Tanggal Hanging']:
            end_hang = row['Tanggal Hanging'] + pd.Timedelta(days=1)
        gantt_rows.append(dict(PO=label_po, Proses="3. Hanging (AC–AD)", Mulai=row['Tanggal Hanging'], Selesai=end_hang))

if gantt_rows:
    df_gantt = pd.DataFrame(gantt_rows)
    fig_gantt = px.timeline(
        df_gantt, x_start="Mulai", x_end="Selesai", y="PO", color="Proses",
        color_discrete_map={
            "1. Retanning (Z–AA)": "#1f77b4",
            "2. Pilling (AB)": "#ff7f0e",
            "3. Hanging (AC–AD)": "#2ca02c"
        },
        height=max(400, jumlah_tampil * 32)
    )
    fig_gantt.update_yaxes(autorange="reversed")
    st.plotly_chart(fig_gantt, use_container_width=True)
else:
    st.info("Tidak ada data tanggal proses (Kolom Z–AD) pada filter yang dipilih.")

# Tabel Detail Data
with st.expander("📋 Lihat Tabel Detail Data WIP"):
    st.dataframe(df_filtered, use_container_width=True)
