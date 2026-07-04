import json
import os
from typing import Optional

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from datetime import datetime 
try:
    from google import genai
    from google.genai import types
except Exception:
    genai = None
    types = None

MODEL_NAME = "gemini-3.5-flash"


def get_streamlit_secret(name: str) -> Optional[str]:
    try:
        return st.secrets.get(name)
    except Exception:
        return None


@st.cache_data
def load_config() -> dict:
    with open("config.json", "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_menu() -> pd.DataFrame:
    return pd.read_csv("khung_noi_dung_bai_bao_cot_ngang_day_du.csv")


def load_api_key() -> Optional[str]:
    load_dotenv()
    return (
        os.getenv("GEMINI_API_KEY")
        or get_streamlit_secret("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or get_streamlit_secret("GOOGLE_API_KEY")
    )


@st.cache_resource
def create_client(api_key: Optional[str]):
    if not api_key or genai is None:
        return None
    return genai.Client(api_key=api_key)


def build_menu_context(menu_df: pd.DataFrame) -> str:
    def clean_text(value) -> str:
        if pd.isna(value):
            return ""
        return str(value).strip()

    def add_detail(item_text: str, label: str, value) -> str:
        value = clean_text(value)
        if not value:
            return item_text

        suffix = "" if value.endswith((".", "!", "?")) else "."
        return f"{item_text} {label}: {value}{suffix}"

    menu_lines = []
    for _, row in menu_df.iterrows():
        item_text = f"- {clean_text(row['Tiêu đề'])}: {clean_text(row['Tiêu đề'])}"
        item_text = add_detail(item_text, "Tiêu đề", row.get("Tiêu đề", ""))
        item_text = add_detail(item_text, "Tóm tắt mở", row.get("Tóm tắt", ""))
        item_text = add_detail(item_text, "Bối cảnh", row.get("Bối cảnh", ""))
        item_text = add_detail(item_text, "Sự kiện", row.get("Sự kiện", ""))
        item_text = add_detail(item_text, "Nhân vật/Tổ chức liên quan", row.get("Nhân vật/Tổ chức liên quan", ""))
        item_text = add_detail(item_text, "Thời gian", row.get("Thời gian", ""))
        item_text = add_detail(item_text, "Địa điểm", row.get("Địa điểm", ""))
        item_text = add_detail(item_text, "Nguyên nhân", row.get("Nguyên nhân", ""))
        item_text = add_detail(item_text, "Diễn biến chi tiết", row.get("Diễn biến chi tiết", ""))
        item_text = add_detail(item_text, "Trích dẫn", row.get("Trích dẫn", ""))
        item_text = add_detail(item_text, "Dữ liệu/Số liệu", row.get("Dữ liệu/Số liệu", ""))
        item_text = add_detail(item_text, "Tác động", row.get("Tác động", ""))
        item_text = add_detail(item_text, "Phản hồi", row.get("Phản hồi", ""))
        item_text = add_detail(item_text, "Phân tích", row.get("Phân tích", ""))
        item_text = add_detail(item_text, "Giải pháp/Hướng xử lý", row.get("Giải pháp/Hướng xử lý", ""))
        item_text = add_detail(item_text, "Kết luận", row.get("Kết luận", ""))
        item_text = add_detail(item_text, "Nguồn tham khảo", row.get("Nguồn tham khảo", ""))
        item_text = add_detail(item_text, "Tác giả", row.get("Tác giả", ""))
        item_text = add_detail(item_text, "Ngày xuất bản", row.get("Ngày xuất bản", ""))
        item_text = add_detail(item_text, "Từ khóa", row.get("Từ khóa", ""))
        menu_lines.append(item_text)
    return "\n".join(menu_lines)


def build_system_instruction(config: dict) -> str:
    functions = ", ".join(config.get("functions", []))
    newspaper_name = config.get("newspaper_name", "Tờ báo AI")
    newspaper_address = config.get("newspaper_address", "620 Eighth Avenue, New York, NY 10018")
    out_of_scope_message = config.get("out_of_scope_message", "Xin liên hệ nhân viên kỹ thuật để được trợ giúp.")
    return "\n".join([
        f"Bạn tên là BáoBot, một trợ lý AI hỗ trợ khách hàng của Tờ báo AI {newspaper_name}.",
        f"Địa chỉ nhà hàng: {newspaper_address}.",
        f"Các chức năng được hỗ trợ: {functions}.",
        "",
        "Nguyên tắc trả lời:",
        "1. Trả lời ngắn gọn, thân thiện, lịch sự và dễ hiểu.",
        "2. Chỉ trả lời các câu hỏi liên quan đến các bài báo, tin thường ngày hoặc tin nổi bật trong dữ liệu được cung cấp.",
        f"3. Nếu câu hỏi nằm ngoài phạm vi hỗ trợ, trả lời đúng câu sau: \"{out_of_scope_message}\"",
        "4. Không bịa thông tin nếu dữ liệu bài báo không có câu trả lời.",
    ])


def build_history_text(messages: list[dict], max_messages: int = 6) -> str:
    recent_messages = messages[-max_messages:]
    lines = []
    for message in recent_messages:
        role = "Khách hàng" if message["role"] == "user" else "BaoBot"
        lines.append(f"{role}: {message['content']}")
    return "\n".join(lines)


def mock_response(prompt: str, menu_df: pd.DataFrame, config: dict) -> str:
    prompt_lower = prompt.lower()
    if any(keyword in prompt_lower for keyword in ["bài báo", "tiêu đề", "phản hồi", "ngày", "an", "newspaper"]):
        return "\n\n".join(
            f"**{row['name']}**: {row['description']}" for _, row in menu_df.iterrows()
        )
    if any(keyword in prompt_lower for keyword in ["địa chỉ", "dia chi", "ở đâu", "address"]):
        return f"Tờ báo {config.get('newspaper_name')} nằm tại {config.get('newspaper_address')}."
    if any(keyword in prompt_lower for keyword in ["xin chào", "hello", "hi", "chào"]):
        return "Chào bạn! Tôi là BaoBot. Bạn có thể hỏi tôi về các bài báo hoặc các tin tức nhé."
    return config.get("out_of_scope_message")


def ask_bot(prompt: str, messages: list[dict], client, menu_df: pd.DataFrame, config: dict, use_mock: bool) -> str:
    if use_mock or client is None:
        return mock_response(prompt, menu_df, config)

    system_instruction = build_system_instruction(config)
    menu_context = build_menu_context(menu_df)
    history_text = build_history_text(messages)
    user_content = (
        "Dữ liệu bài báo gần đây:\n" + menu_context +
        "\n\nLịch sử trò chuyện gần đây:\n" + history_text +
        "\n\nCâu hỏi mới của khách hàng:\n" + prompt
    )

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=user_content,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.4,
            ),
        )
        return response.text or "Xin lỗi, tôi chưa tạo được câu trả lời phù hợp."
    except Exception as exc:
        return (
            "Xin lỗi, hiện tại tôi chưa kết nối được với Gemini API. "
            "Bạn có thể kiểm tra lại API key, kết nối mạng hoặc dùng chế độ Mock để tiếp tục demo.\n\n"
            f"Chi tiết lỗi: `{exc}`"
        )

config = load_config()
menu_df = load_menu()
api_key = load_api_key()
client = create_client(api_key)
# 1. CẤU HÌNH TRANG VÀ GIAO DIỆN CHUYÊN ĐỀ BÁO CHÍ
st.set_page_config(page_title="AI Tòa Soạn", page_icon="🗞️", layout="wide", initial_sidebar_state="expanded")

# Tùy chỉnh CSS: Thêm font chữ báo chí (Merriweather) và thiết kế lại các nút bấm
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Merriweather:wght@300;400;700&family=Inter:wght@400;500;600&display=swap');
    
    /* Phông chữ chung cho UI */
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Phông chữ Serif đặc thù cho khung chat (để đọc tin tức dễ hơn) */
    [data-testid="stChatMessageContent"] {
        font-family: 'Merriweather', serif;
        font-size: 1.05rem;
        line-height: 1.7;
        color: #1f2937;
    }
    
    /* Ẩn các thành phần mặc định */
    #MainMenu 
    footer    
    header    {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# 2. KHU VỰC SIDEBAR - TIN TỨC NỔI BẬT
# 3. GIAO DIỆN CHÍNH
st.header("Hôm nay bạn muốn đọc gì?")

# Cấu hình API (Thay bằng st.secrets["GOOGLE_API_KEY"] khi chạy thực tế)
# genai.configure(api_key="API_KEY_CUA_BAN")
# model = genai.GenerativeModel('gemini-1.5-flash')

with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2965/2965879.png", width=80)
    st.title("🗞️ Tòa Soạn AI")
    
    # Hiển thị ngày tháng hiện tại cho giống 1 tờ báo
    today = datetime.now().strftime("%d/%m/%Y")
    st.caption(f"Cập nhật: {today}")
    st.divider()
    
    st.subheader("🔥 Tin nóng hôm nay")
    st.info("🔹 Giá vàng thế giới biến động mạnh trong phiên giao dịch sáng nay.")
    st.info("🔹 Đội tuyển bóng đá quốc gia công bố danh sách tập trung.")
    st.info("🔹 Ra mắt công nghệ pin điện thoại sạc đầy trong 5 phút.")
    
    st.divider()
    st.caption("Nguồn dữ liệu: Trang tin tức HTML của bạn.")

# Quản lý Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Thêm câu chào mừng mang phong cách biên tập viên
    st.session_state.messages.append({
        "role": "assistant", 
        "content": "Chào bạn! Tôi là trợ lý AI của tòa soạn. Tôi đã tổng hợp tin tức mới nhất hôm nay. Bạn muốn đọc tóm tắt tin tức chung, hay tìm hiểu sâu về một chủ đề cụ thể (Kinh tế, Công nghệ, Thể thao...)?"
    })

# 4. TẠO CÁC NÚT "GỢI Ý NHANH" (QUICK ACTIONS)
# Hiển thị các nút này ở trên cùng của khu vực chat
col1, col2, col3, col4 = st.columns(4)
quick_action = None

with col1:
    if st.button("📰 Tóm tắt tin HOT"): quick_action = "Hãy tóm tắt 3 tin tức nóng nhất hôm nay."
with col2:
    if st.button("⚽ Thể thao"): quick_action = "Có tin tức thể thao nào đáng chú ý không?"
with col3:
    if st.button("💻 Công nghệ"): quick_action = "Cập nhật cho tôi tin tức công nghệ mới nhất."
with col4:
    if st.button("🌤️ Thời tiết"): quick_action = "Dự báo thời tiết hôm nay và ngày mai thế nào?"

# 5. HIỂN THỊ LỊCH SỬ TRÒ CHUYỆN
for message in st.session_state.messages:
    avatar_icon = "🧑‍💻" if message["role"] == "user" else "🗞️"
    with st.chat_message(message["role"], avatar=avatar_icon):
        st.markdown(message["content"])

# 6. XỬ LÝ ĐẦU VÀO TỪ NGƯỜI DÙNG (Từ thanh chat hoặc nút bấm)
user_prompt = st.chat_input("Nhập từ khóa bài báo, tên chuyên mục...")
final_prompt = quick_action or user_prompt

if final_prompt:
    # 6.1. Hiển thị câu hỏi
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(final_prompt)
    st.session_state.messages.append({"role": "user", "content": final_prompt})

    # 6.2. Giao tiếp với AI
    with st.chat_message("assistant", avatar="🗞️"):
        message_placeholder = st.empty()
        
        with st.spinner("Đang lục tìm trong kho lưu trữ báo chí..."):
            # CHÚ Ý: Đây là System Prompt để ép AI trả lời theo format của một bài báo
            system_instruction = """
            Bạn là một Biên tập viên tin tức. Hãy định dạng câu trả lời của bạn theo cấu trúc sau:
            ### [Tên tiêu đề bài báo hấp dẫn]
            **Tóm tắt (1 câu):** [Nội dung cốt lõi]
            
            **Chi tiết:**
            [Nội dung chi tiết chia thành các gạch đầu dòng hoặc đoạn văn ngắn]
            """
            
            # --- MÔ PHỎNG PHẢN HỒI (Thay bằng code gọi genAI thực tế của bạn) ---
            # response = model.generate_content(system_instruction + "\nCâu hỏi: " + final_prompt)
            # answer = response.text
            answer = ask_bot(
                prompt=final_prompt,
                messages=st.session_state.messages,
                client=client,
                menu_df=menu_df,
                config=config,
                use_mock=False # Đặt False để AI dùng Gemini API thật, đặt True nếu API lỗi và muốn chạy giả lập
            )
            # --------------------------------------------------------------------
            
            message_placeholder.markdown(answer)
            
    st.session_state.messages.append({"role": "assistant", "content": answer})