# 檔案名稱：app.py
import streamlit as st
from openai import OpenAI
import prompts  # 匯入你剛剛寫的 prompts.py

# --- 1. 網頁設定 ---
st.set_page_config(page_title="蝦皮 AI 智慧客服", page_icon="🦐")
st.title("🦐 蝦皮智慧客服 - 蝦小幫")
st.caption("🚀 Powered by OpenAI GPT-4o-mini")

# --- 2. API 金鑰設定 (從 Streamlit Secrets 讀取) ---
# 注意：不要直接把 Key 寫在這裡，上傳到 GitHub 會被盜用！
# 我們稍後會在 Streamlit 網頁後台設定 'OPENAI_API_KEY'
if "OPENAI_API_KEY" in st.secrets:
    api_key = st.secrets["OPENAI_API_KEY"]
    client = OpenAI(api_key=api_key)
else:
    st.error("尚未設定 API Key，請在 Streamlit Secrets 中設定。")
    st.stop()

# --- 3. 初始化對話紀錄 (Session State) ---
# 如果這是第一次打開網頁，就建立一個空的對話紀錄，並放入系統提示
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": prompts.system_prompt}
    ]

# --- 4. 顯示目前的對話紀錄 ---
# 每次網頁重跑時，把過去講過的話重新印出來
for msg in st.session_state.messages:
    if msg["role"] != "system": # 不顯示系統提示給使用者看
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# --- 5. 處理使用者輸入 ---
if user_input := st.chat_input("請輸入您的問題..."):
    # A. 顯示使用者的話
    with st.chat_message("user"):
        st.write(user_input)
    
    # B. 將使用者的話加入紀錄
    st.session_state.messages.append({"role": "user", "content": user_input})

    # C. 呼叫 OpenAI API
    try:
        with st.chat_message("assistant"):
            stream = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=st.session_state.messages,
                stream=True, # 啟用串流效果 (像打字機一樣)
            )
            response = st.write_stream(stream) # 顯示 AI 回覆
            
        # D. 將 AI 的話加入紀錄
        st.session_state.messages.append({"role": "assistant", "content": response})
        
    except Exception as e:
        st.error(f"發生錯誤：{e}")