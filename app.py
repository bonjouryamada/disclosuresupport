import streamlit as st
import pandas as pd
from edinet_fetcher import get_financial_data
from disclosure_calculator import load_databases, inject_dynamic_borderlines, extract_summary_lines

st.set_page_config(
    page_title="FINANCIAL DISCLOSURE INTELLIGENCE",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS / Luxury Modern Minimal Aesthetic ---
css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=Noto+Sans+JP:wght@300;400;600&display=swap');

/* Main Background and Fonts */
.stApp {
    background-color: #000000;
    color: #FFFFFF;
    font-family: 'Inter', 'Noto Sans JP', sans-serif;
    letter-spacing: 0.05em;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #1A1A1A;
    border-right: 1px solid #333333;
}

/* Expanders */
.streamlit-expanderHeader {
    background-color: #111111;
    color: #FFFFFF;
    border-bottom: 1px solid #333333;
}

/* Hide standard header, footer, menu */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Custom Header Logo Area */
.luxury-header {
    text-align: center;
    padding: 2rem 0;
    border-bottom: 1px solid #333333;
    margin-bottom: 3rem;
}
.luxury-header h1 {
    font-family: 'Inter', sans-serif;
    font-weight: 300;
    font-size: 2.2rem;
    letter-spacing: 0.15em;
    color: #FFFFFF;
    margin: 0;
}
.luxury-header h2 {
    font-family: 'Noto Sans JP', sans-serif;
    font-weight: 300;
    font-size: 0.85rem;
    letter-spacing: 0.25em;
    color: #C0C0C0;
    margin-top: 10px;
}

/* Button */
div.stButton > button {
    background-color: transparent !important;
    border: 1px solid #C0C0C0 !important;
    color: #C0C0C0 !important;
    border-radius: 4px;
    font-weight: 300;
    letter-spacing: 0.1em;
    transition: all 0.4s ease;
    padding: 0.5rem 2rem;
}
div.stButton > button:hover {
    border-color: #FFFFFF !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 10px rgba(192, 192, 192, 0.4);
}

/* Result Cards - for Markdown */
.result-card {
    background-color: #222222;
    border: 1px solid #333333;
    border-radius: 4px;
    padding: 20px;
    margin-top: 10px;
    margin-bottom: 20px;
    font-weight: 300;
    letter-spacing: 0.05em;
    line-height: 1.8;
}

/* Text Inputs / Select Boxes */
.stTextInput>div>div>input {
    background-color: #111111;
    color: #FFFFFF;
    border: 1px solid #333333;
    border-radius: 4px;
    caret-color: #FFFFFF;
}

/* Subheaders */
h3, h4, h5 {
    color: #C0C0C0;
    font-weight: 300;
    letter-spacing: 0.1em;
}

/* Success / Warning overrides to match luxury theme */
[data-testid="stNotification"] {
    background-color: #1A1A1A;
    color: #FFFFFF;
    border-left: 3px solid #C0C0C0;
}

</style>
"""
st.markdown(css, unsafe_allow_html=True)

# Layout Setup: using columns to enforce margins (余白の美)
spacer_left, main_area, spacer_right = st.columns([1, 8, 1])

with main_area:
    st.markdown("""
        <div class="luxury-header">
            <h1>FINANCIAL DISCLOSURE INTELLIGENCE</h1>
            <h2>上場会社開示基準算出システム</h2>
        </div>
    """, unsafe_allow_html=True)

    with st.expander("CORPORATE FINANCIAL DATA (開く/閉じる)", expanded=True):
        st.markdown("<br/>", unsafe_allow_html=True)
        
        # 免責事項の掲示
        st.info("⚠️ 【免責事項】 本システムは法に基づく開示判定を自動算出し補助・サポートするツールです。算出結果が正確であることを保証するものではなく、最終的な適時開示やインサイダー取引の該当可否判断については、必ず証券取引所規則や弁護士または各種専門家の助言を仰いでください。当ツールを利用して生じたいかなる損害についても責任を負いかねます。")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            company_name = st.text_input("会社名または証券コード (Company Name or Sec Code)")
            
        if "financial_data" not in st.session_state:
            st.session_state["financial_data"] = {
                "net_assets": 0.0,
                "net_sales": 0.0,
                "recurring_profit": 0.0,
                "net_income": 0.0,
                "capital_stock": 0.0
            }
        if "fetched_company_name" not in st.session_state:
            st.session_state["fetched_company_name"] = ""
            
        if st.button("FETCH FROM EDINET"):
            if company_name:
                with st.spinner("Retrieving XBRL via EDINET... (最大過去1年分)"):
                    try:
                        # 過去365日を指定して確実に取得させる
                        from edinet_fetcher import get_latest_yuho_doc_id, extract_financial_data_from_xbrl
                        
                        doc_result = get_latest_yuho_doc_id(company_name, max_days=365)
                        if not doc_result:
                            raise ValueError(f"過去1年間に提出された「{company_name}」の有価証券報告書が見つかりませんでした。")
                        
                        doc_id, filer_name = doc_result
                        
                        data = extract_financial_data_from_xbrl(doc_id)
                        st.session_state["financial_data"] = data
                        st.session_state["fetched_company_name"] = filer_name
                        st.success(f"「{filer_name}」の財務データを取得・整備しました (単位：百万円)")
                    except Exception as e:
                        st.error(f"取得エラー: {str(e)}")
            else:
                st.warning("会社名を入力してください。")

        st.markdown("<br/>", unsafe_allow_html=True)
        display_name = st.session_state.get("fetched_company_name", "")
        if display_name:
            st.markdown(f"##### 財務データの確認・調整 (単位：百万円) - **{display_name}**")
        else:
            st.markdown("##### 財務データの確認・調整 (単位：百万円)")
        f_data = st.session_state["financial_data"]
        
        def format_val(val):
            return f"{int(val):,}"

        colA, colB = st.columns(2)
        with colA:
            net_assets_input = st.text_input("連結純資産額", value=format_val(f_data.get("net_assets", 0)))
            net_sales_input = st.text_input("連結売上高", value=format_val(f_data.get("net_sales", 0)))
            capital_stock_input = st.text_input("資本金", value=format_val(f_data.get("capital_stock", 0)))
        with colB:
            recurring_profit_input = st.text_input("連結経常利益", value=format_val(f_data.get("recurring_profit", 0)))
            net_income_input = st.text_input("連結純利益", value=format_val(f_data.get("net_income", 0)))
            net_assets_alt_input = st.text_input("連結純資産", value=format_val(f_data.get("net_assets", 0)))

        def parse_val(text_val):
            try:
                return float(text_val.replace(',', ''))
            except:
                return 0.0

        current_financial_data = {
            "net_assets": parse_val(net_assets_input),
            "net_sales": parse_val(net_sales_input),
            "recurring_profit": parse_val(recurring_profit_input),
            "net_income": parse_val(net_income_input),
            "capital_stock": parse_val(capital_stock_input)
        }
        st.session_state["financial_data"] = current_financial_data

# Sidebar Loading
databases = load_databases()
flat_db = databases["decisions"] + databases["events"] + databases["others"]

st.sidebar.markdown("<br/>", unsafe_allow_html=True)
st.sidebar.markdown("<h3 style='font-size:0.9rem;'>CATEGORY DEFINITION</h3>", unsafe_allow_html=True)

available_categories = []
for item in flat_db:
    cat = item.get("sub_category", "その他")
    if cat not in available_categories:
        available_categories.append(cat)

selected_cat = st.sidebar.selectbox("カテゴリ (Category)", available_categories)

cat_events = [ev for ev in flat_db if ev.get("sub_category", "その他") == selected_cat]
event_names = [ev["event_name"].replace("\n", " ") for ev in cat_events if ev["event_name"].strip()]

st.sidebar.markdown("<br/>", unsafe_allow_html=True)
st.sidebar.markdown("<h3 style='font-size:0.9rem;'>DISCLOSURE EVENT</h3>", unsafe_allow_html=True)
selected_event_name = st.sidebar.selectbox("判定事象 (Event)", event_names)

selected_event = None
for ev in cat_events:
    if ev["event_name"].replace("\n", " ") == selected_event_name:
        selected_event = ev
        break

with main_area:
    st.markdown("<br/><br/>", unsafe_allow_html=True)
    st.markdown(f"#### SELECTED EVENT (選択事象)")
    st.markdown(f"### {selected_event_name}")
    st.markdown("<hr style='border: 0; height: 1px; background: #333333; margin-bottom: 2rem;' />", unsafe_allow_html=True)

    if selected_event:
        import io
        
        # --- Excel Generator ---
        def generate_excel():
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                # 財務情報
                df_fin = pd.DataFrame({
                    "区分": ["会社名/証券コード", "抽出企業名", "連結純資産額", "連結売上高", "連結経常利益", "連結純利益", "資本金"],
                    "入力値・財務数値": [
                        company_name,
                        st.session_state.get("fetched_company_name", ""),
                        f"{current_financial_data['net_assets']:,.0f} 百万円",
                        f"{current_financial_data['net_sales']:,.0f} 百万円",
                        f"{current_financial_data['recurring_profit']:,.0f} 百万円",
                        f"{current_financial_data['net_income']:,.0f} 百万円",
                        f"{current_financial_data['capital_stock']:,.0f} 百万円"
                    ]
                })
                df_fin.to_excel(writer, sheet_name='判定レポート', index=False, startrow=0)
                
                # 並列表記の判定基準
                t_text = inject_dynamic_borderlines(selected_event.get("tse_criteria", ""), current_financial_data)
                i_text = inject_dynamic_borderlines(selected_event.get("insider_criteria", ""), current_financial_data)
                e_text = inject_dynamic_borderlines(selected_event.get("extraordinary_report", ""), current_financial_data)
                
                from disclosure_calculator import extract_summary_lines
                tse_s_data = extract_summary_lines(selected_event.get("tse_criteria", ""), current_financial_data)
                ins_s_data = extract_summary_lines(selected_event.get("insider_criteria", ""), current_financial_data)
                ext_s_data = extract_summary_lines(selected_event.get("extraordinary_report", ""), current_financial_data)
                
                def make_nl(data):
                    if not data: return ["該当する定量的な数値判定ラインはありません。"]
                    return [f"・{item['borderline']}" for item in data]
                
                df_criteria = pd.DataFrame({
                    "区分": ["判定ラインの要約", "条文・基準全文"],
                    "適時開示上の軽微基準": ["\n".join(make_nl(tse_s_data)), t_text],
                    "内部者取引規制上の軽微基準": ["\n".join(make_nl(ins_s_data)), i_text],
                    "臨時報告書の提出要件": ["\n".join(make_nl(ext_s_data)), e_text]
                })
                df_criteria.to_excel(writer, sheet_name='判定レポート', index=False, startrow=9)
                
                # 事象名の挿入とスタイル
                worksheet = writer.sheets['判定レポート']
                worksheet.cell(row=8, column=1, value="【選択された開示項目】")
                worksheet.cell(row=8, column=2, value=selected_event["event_name"])
                
                # 列幅の調整
                worksheet.column_dimensions['A'].width = 25
                worksheet.column_dimensions['B'].width = 50
                worksheet.column_dimensions['C'].width = 50
                
                # テキストの折り返し
                from openpyxl.styles import Alignment
                for row in worksheet.iter_rows(min_row=10, max_row=12):
                    for cell in row:
                        cell.alignment = Alignment(wrap_text=True, vertical='top')
                        
            return output.getvalue()

        # ヘッダー領域にダウンロードボタンを配置
        header_col1, header_col2 = st.columns([4, 1])
        with header_col1:
            st.markdown(f"### {selected_event_name}")
        with header_col2:
            st.download_button(
                label="📥 Excelで出力",
                data=generate_excel(),
                file_name=f"disclosure_report_{company_name}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
            
        tab1, tab2, tab3 = st.tabs(["① 適時開示要件 (軽微基準)", "② 内部者取引要件 (規制基準)", "③ 臨時報告書 (法要件)"])
        
        def render_tab(tab_container, text_content):
            with tab_container:
                if not text_content or text_content.strip() == "":
                    st.markdown("""
                        <div class='result-card' style='text-align:center; color:#555;'>
                            NO CRITERIA DEFINED FOR THIS CONTEXT.
                        </div>
                    """, unsafe_allow_html=True)
                    return
                
                processed_text = inject_dynamic_borderlines(text_content, current_financial_data)
                
                # Transform paragraphs into a styled HTML format for result-card
                html_paragraphs = ""
                for line in processed_text.split("\n"):
                    if line.strip():
                        # replace Markdown bold with HTML bold customized for luxury theme
                        line = line.replace("**", "<b>")
                        html_paragraphs += f"<p>{line}</p>"
                
                st.markdown(f"""
                    <div class="result-card">
                        {html_paragraphs}
                    </div>
                """, unsafe_allow_html=True)

        render_tab(tab1, selected_event.get("tse_criteria", ""))
        render_tab(tab2, selected_event.get("insider_criteria", ""))
        render_tab(tab3, selected_event.get("extraordinary_report", ""))

        # --- SUMMARY DASHBOARD ---
        st.markdown("<br/><br/>", unsafe_allow_html=True)
        st.markdown(f"#### THRESHOLD SUMMARY (数値ライン要約一覧)")
        st.markdown("<hr style='border: 0; height: 1px; background: #333333; margin-bottom: 2rem;' />", unsafe_allow_html=True)
        
        tse_sum = extract_summary_lines(selected_event.get("tse_criteria", ""), current_financial_data)
        insider_sum = extract_summary_lines(selected_event.get("insider_criteria", ""), current_financial_data)
        extra_sum = extract_summary_lines(selected_event.get("extraordinary_report", ""), current_financial_data)
        
        def render_summary_section(title, data):
            if not data:
                return f"""
                <div style="margin-bottom: 20px;">
                    <h5 style="color: #C0C0C0; margin-bottom: 10px;">{title}</h5>
                    <p style="color: #555; font-size: 0.9rem;">該当する定量的な数値判定ラインはありません。</p>
                </div>
                """
            
            lines = [f"・<span style='line-height: 1.8;'>{item['borderline']}</span>" for item in data]
                    
            items_html = "".join([f"<li style='margin-bottom: 12px; padding-left: 5px;'>{line}</li>" for line in lines])
                
            return f"""
            <div style="margin-bottom: 20px;">
                <h5 style="color: #C0C0C0; margin-bottom: 10px;">{title}</h5>
                <ul style="list-style-type: none; padding-left: 0; color: #FFFFFF; font-size: 0.95rem; line-height: 1.6;">
                    {items_html}
                </ul>
            </div>
            """

        st.markdown(f"""
            <div class="result-card">
                {render_summary_section("① 適時開示要件における判定ライン", tse_sum)}
                {render_summary_section("② 内部者取引要件における判定ライン", insider_sum)}
                {render_summary_section("③ 臨時報告書における判定ライン", extra_sum)}
                <p style="margin-top:20px; font-size:0.8rem; color:#777;">
                    ※ 上記は条文内から自動抽出した定量的な境界値です。「以上/未満」などの条件や定性的な規定は上部のインライン条文テキストをお読みください。
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("""
            <div style="text-align: center; border-top: 1px solid #333; padding-top: 20px; color: #555; font-size: 0.8rem;">
                © 2026 FINANCIAL DISCLOSURE INTELLIGENCE. <br>
                This system provides indicative compliance thresholds only and does not supply legal or financial advice.
            </div>
        """, unsafe_allow_html=True)
