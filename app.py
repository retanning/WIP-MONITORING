@st.cache_data(ttl=60)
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
    .drum-unit-row3 {
        font-size: 11px;
        font-weight: 600;
        line-height: 1.25;
        margin-top: 2px;
        margin-bottom: 2px;
        word-break: break-word;
        min-height: 16px;
        color: #475569;
    }
    .drum-unit-card.status-red .drum-unit-row3 { color: #b91c1c; }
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
            <span class="ind-dot" style="background:#16a34a;"></span>
            TERISI: <span style="font-size:15px; color:#166534;">{jml_isi}</span>
        </div>
        <div class="ind-summary-pill" style="border-left: 5px solid #dc2626;">
            <span class="ind-dot" style="background:#dc2626;"></span>
            KOSONG: <span style="font-size:15px; color:#b91c1c;">{jml_kosong}</span>
        </div>
        <div class="ind-summary-pill" style="border-left: 5px solid #dc2626;">
            <span class="ind-dot" style="background:#dc2626;"></span>
            PERBAIKAN: <span style="font-size:15px; color:#b91c1c;">{jml_perbaikan}</span>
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
                dot_color = "#16a34a"
                badge_text = "PROSES / ISI"
                is_active = True
            elif st_key == "KOSONG":
                card_cls = "status-red"
                dot_color = "#dc2626"
                badge_text = "KOSONG"
                is_active = False
            else:
                card_cls = "status-red"
                dot_color = "#dc2626"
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
                f'    <span class="ind-dot" style="background:{dot_color}; width:9px; height:9px;"></span>'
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
