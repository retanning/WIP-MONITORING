import streamlit as st
import pandas as pd
import plotly.express as px
import re

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Dashboard WIP Retanning", layout="wide")
st.title("📊 Dashboard Inventory Control - WIP Retanning")

# --- KONEKSI LANGSUNG KE GOOGLE SHEETS (AMBIL SEMUA BARIS) ---
SHEET_ID = "1vdi-eF27WHpqUUTIJOvShgQAEPssuAG87pCaOnnQ31Y"
GID = "0"
url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"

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

def parse_indo_date(series):
    s = series.astype(str).str.strip()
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
    df = pd.read_csv(url, dtype=str)
    
    if any("<!DOCTYPE html>" in str(col) or "<html" in str(col) for col in df.columns):
        return None
        
    df.columns = df.columns.str.strip()
    
    # Hapus baris total/filter di baris ke-2 (yang kolom WIP & Article-nya kosong)
    df = df[df['WIP'].notna() | df['Article'].notna()].copy()
    
    # Bersihkan spasi berlebih pada kolom teks agar filter rapi
    text_cols = ['PO', 'Warna', 'Origin', 'Grade', 'Article', 'Status Planning', 'Posisi', 'WIP', 'Status Produksi']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df.loc[df[col].isin(['nan', 'None', '']), col] = pd.NA
    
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
# 4. FILTER INTERAKTIF (KOSONG = TAMPIL SEMUA)
# ==========================================
st.sidebar.header("🔍 Filter Data")
st.sidebar.caption("Klik atau ketik untuk mencari. Biarkan kosong untuk menampilkan semua data.")

# 1. Cari Nomor PO (Dropdown + Ketik di paling atas)
po_list = sorted(df['PO'].dropna().unique())
sel_po = st.sidebar.multiselect(
    "Cari / Pilih Nomor PO",
    options=po_list,
    default=[],
    placeholder="Ketik atau pilih Nomor PO..."
)

# 2. Status WIP
wip_list = sorted(df['WIP'].dropna().unique())
sel_wip = st.sidebar.multiselect(
    "Status WIP",
    options=wip_list,
    default=[],
    placeholder="Pilih Status WIP..."
)

# 3. Article
art_list = sorted(df['Article'].dropna().unique())
sel_art = st.sidebar.multiselect(
    "Article",
    options=art_list,
    default=[],
    placeholder="Pilih Article..."
)

# 4. Warna
warna_list = sorted(df['Warna'].dropna().unique())
sel_warna = st.sidebar.multiselect(
    "Warna",
    options=warna_list,
    default=[],
    placeholder="Ketik atau pilih Warna..."
)

# 5. Origin
origin_list = sorted(df['Origin'].dropna().unique())
sel_origin = st.sidebar.multiselect(
    "Origin",
    options=origin_list,
    default=[],
    placeholder="Pilih Origin..."
)

# 6. Grade
grade_list = sorted(df['Grade'].dropna().unique())
sel_grade = st.sidebar.multiselect(
    "Grade",
    options=grade_list,
    default=[],
    placeholder="Pilih Grade..."
)

# 7. Status Planning
plan_list = sorted(df['Status Planning'].dropna().unique())
sel_plan = st.sidebar.multiselect(
    "Status Planning",
    options=plan_list,
    default=[],
    placeholder="Pilih Status Planning..."
)

# Terapkan filter hanya jika user memilih opsi di kotak filter tersebut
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
# 1. KARTU RINGKASAN KPI
# ==========================================
st.subheader("📌 Ringkasan Utama (KPI)")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Lot / PO", f"{len(df_filtered):,}")
c2.metric("Total Lembar", f"{df_filtered['Lembar'].sum():,.0f}")
c3.metric("Total Sqft", f"{df_filtered['Sqft'].sum():,.0f}")
c4.metric("Rata-rata LD Stock", f"{df_filtered['LD Stock'].mean():.1f} Hari" if not df_filtered.empty else "0.0 Hari")

st.divider()

# ==========================================
# 2. MONITORING STATUS PRODUKSI & WIP
# ==========================================
st.subheader("🏭 Monitoring Status Produksi & WIP")

# Kondisi khusus: Hanya Posisi 'RETANNING' dan kecualikan WIP 'SELESAI'
df_wip_retanning = df_filtered[
    (df_filtered['Posisi'].astype(str).str.upper() == 'RETANNING') &
    (df_filtered['WIP'].astype(str).str.upper() != 'SELESAI') &
    (df_filtered['WIP'].notna())
].copy()

col_kiri, col_kanan = st.columns(2)

with col_kiri:
    st.markdown("**Jumlah Lot / PO Aktif di Posisi RETANNING (Tanpa 'Selesai')**")
    wip_summary = df_wip_retanning.groupby('WIP', as_index=False).agg(
        Jumlah_PO=('PO', 'count'),
        Total_Sqft=('Sqft', 'sum')
    ).sort_values('Jumlah_PO', ascending=False)
    
    if not wip_summary.empty:
        fig_wip = px.bar(
            wip_summary, x='WIP', y='Jumlah_PO', color='WIP',
            text='Jumlah_PO',
            height=420
        )
        fig_wip.update_traces(textposition='outside')
        fig_wip.update_layout(margin=dict(t=20, b=20, l=10, r=10), showlegend=False)
        st.plotly_chart(fig_wip, use_container_width=True)
    else:
        st.info("Tidak ada lot aktif di posisi RETANNING pada filter yang dipilih.")

with col_kanan:
    st.markdown(f"**Daftar Lot Produksi Aktif ({len(df_wip_retanning):,} Lot)**")
    if not df_wip_retanning.empty:
        kolom_tampil = ['PO', 'WIP', 'Article', 'Warna', 'Grade', 'Lembar', 'Sqft', 'LD Stock']
        kolom_ada = [c for c in kolom_tampil if c in df_wip_retanning.columns]
        
        df_tabel_aktif = df_wip_retanning[kolom_ada].sort_values(['WIP', 'PO'])
        st.dataframe(
            df_tabel_aktif,
            use_container_width=True,
            height=420,
            hide_index=True,
            column_config={
                "Lembar": st.column_config.NumberColumn("Lembar", format="%,.0f"),
                "Sqft": st.column_config.NumberColumn("Sqft", format="%,.2f"),
                "LD Stock": st.column_config.NumberColumn("LD Stock (Hari)", format="%.0f"),
            }
        )
    else:
        st.info("Tidak ada daftar lot aktif pada filter yang dipilih.")

st.divider()

# ==========================================
# 3. GANTT CHART TIMELINE PROSES
# ==========================================
st.subheader("📅 Timeline Proses Produksi (Gantt Chart)")
st.caption("Menampilkan jadwal proses per PO: Retanning, Pilling, dan Hanging.")

df_dates = df_filtered.dropna(subset=['Tanggal Retanning']).sort_values('Tanggal Retanning', ascending=False)

jumlah_tampil = st.slider("Jumlah PO terbaru yang ditampilkan di Gantt Chart:", min_value=5, max_value=50, value=15)
df_gantt_src = df_dates.head(jumlah_tampil)

gantt_rows = []
for _, row in df_gantt_src.iterrows():
    label_po = f"{row['PO']} ({row['Warna']})"
    
    # Tahap 1: Retanning
    if pd.notna(row['Tanggal Retanning']):
        end_ret = row['Tanggal Bongkar Retanning'] if pd.notna(row['Tanggal Bongkar Retanning']) else row['Tanggal Retanning'] + pd.Timedelta(days=1)
        if end_ret <= row['Tanggal Retanning']:
            end_ret = row['Tanggal Retanning'] + pd.Timedelta(days=1)
        gantt_rows.append(dict(PO=label_po, Proses="1. Retanning", Mulai=row['Tanggal Retanning'], Selesai=end_ret))
        
    # Tahap 2: Pilling Retanning
    if pd.notna(row['Tanggal Pilling Retanning']):
        end_pil = row['Tanggal Hanging'] if (pd.notna(row['Tanggal Hanging']) and row['Tanggal Hanging'] > row['Tanggal Pilling Retanning']) else row['Tanggal Pilling Retanning'] + pd.Timedelta(days=1)
        gantt_rows.append(dict(PO=label_po, Proses="2. Pilling", Mulai=row['Tanggal Pilling Retanning'], Selesai=end_pil))
        
    # Tahap 3: Hanging
    if pd.notna(row['Tanggal Hanging']):
        end_hang = row['Tanggal Bongkar Hanging'] if pd.notna(row['Tanggal Bongkar Hanging']) else row['Tanggal Hanging'] + pd.Timedelta(days=1)
        if end_hang <= row['Tanggal Hanging']:
            end_hang = row['Tanggal Hanging'] + pd.Timedelta(days=1)
        gantt_rows.append(dict(PO=label_po, Proses="3. Hanging", Mulai=row['Tanggal Hanging'], Selesai=end_hang))

if gantt_rows:
    df_gantt = pd.DataFrame(gantt_rows)
    fig_gantt = px.timeline(
        df_gantt, x_start="Mulai", x_end="Selesai", y="PO", color="Proses",
        color_discrete_map={
            "1. Retanning": "#1f77b4",
            "2. Pilling": "#ff7f0e",
            "3. Hanging": "#2ca02c"
        },
        height=max(400, jumlah_tampil * 32)
    )
    fig_gantt.update_yaxes(autorange="reversed")
    st.plotly_chart(fig_gantt, use_container_width=True)
else:
    st.info("Tidak ada data tanggal proses pada filter yang dipilih.")

# Tabel Detail Data
with st.expander("📋 Lihat Tabel Detail Data WIP"):
    st.dataframe(df_filtered, use_container_width=True)
