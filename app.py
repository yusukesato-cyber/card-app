import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pytesseract
from PIL import Image
import pandas as pd

# --- ページ設定（スマホで見やすく） ---
st.set_page_config(page_title="名刺スキャナーPro", layout="centered")

st.title("📇 名刺スキャナー Pro")
st.info("スマホで撮影してスプレッドシートへ即保存！")

# --- Googleスプレッドシートへの接続設定 ---
# 接続には .streamlit/secrets.toml の設定が必要です（後述）
conn = st.connection("gsheets", type=GSheetsConnection)

# --- OCR処理関数 ---
def scan_card(image):
    # 日本語と英語を解析
    text = pytesseract.image_to_string(image, lang='jpn+eng')
    return text

# --- メインレイアウト ---
uploaded_file = st.file_uploader("名刺を撮影または選択", type=['png', 'jpg', 'jpeg'])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, caption='スキャン対象', use_container_width=True)
    
    with st.spinner('AIが文字を読み取り中...'):
        raw_text = scan_card(image)
        lines = [l.strip() for l in raw_text.split('\n') if l.strip()]

    # 読み取り結果の入力フォーム
    with st.form("edit_form"):
        st.subheader("内容確認・修正")
        name = st.text_input("氏名", value=lines[0] if len(lines) > 0 else "")
        company = st.text_input("会社名", value=lines[1] if len(lines) > 1 else "")
        email = st.text_input("メールアドレス")
        
        submit_button = st.form_submit_button("スプレッドシートに保存")

        if submit_button:
            # 新しいデータ行を作成
            new_data = pd.DataFrame([{
                "日付": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                "氏名": name,
                "会社名": company,
                "メールアドレス": email
            }])
            
            # 既存のシートを読み込み
            existing_data = conn.read(worksheet="Sheet1")
            # データを合体
            updated_df = pd.concat([existing_data, new_data], ignore_index=True)
            # スプレッドシートを更新
            conn.update(worksheet="Sheet1", data=updated_df)
            
            st.success("スプレッドシートへの保存が完了しました！")
            st.balloons()