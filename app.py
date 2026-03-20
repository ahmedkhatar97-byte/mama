import streamlit as st
import google.generativeai as genai

# --- 1. إعدادات الصفحة والشكل ---
st.set_page_config(page_title="X Assistant PRO", page_icon="🤖", layout="centered")

# --- 2. التحقق من مفتاح جوجل (API Key) ---
if "GOOGLE_API_KEY" not in st.secrets:
    st.error("⚠️ يا حريف، ناقصك تضيف الـ API Key في الـ Secrets بتاعة Streamlit!")
    st.stop()

# إعداد المكتبة بالمفتاح
genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

# --- 3. اختيار الموديل الأحدث والأسرع ---
# استخدمنا flash-latest عشان نضمن إنه يشتغل في كل المناطق
model = genai.GenerativeModel('gemini-1.5-flash-latest')

# --- 4. تهيئة الذاكرة (Chat Session) ---
if "chat" not in st.session_state:
    # تعليمات الشخصية (البرمجة اللي بتخليه X Assistant)
    persona = "أنت مساعد ذكي ومرح اسمك 'X Assistant'. اللي صنعك ومبرمجك هو 'أحمد الحريف'. اتكلم دايماً بالعامية المصرية بذكاء وخفة ظل."
    st.session_state.chat = model.start_chat(history=[])
    # نبعت تعليمات الشخصية في أول رسالة مخفية عشان يتقمصها
    st.session_state.chat.send_message(persona)
    st.session_state.messages = []

# --- 5. عنوان التطبيق ---
st.title("🤖 X Assistant PRO")
st.caption("Developed by: **Ahmed El-Hareef** | المبرمج: أحمد الحريف")
st.markdown("---")

# --- 6. عرض المحادثة السابقة ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- 7. استقبال كلام المستخدم والرد عليه ---
if prompt := st.chat_input("قول يا حريف، محتاج مساعدة في إيه؟"):
    # إضافة سؤالك للواجهة والذاكرة
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # توليد الرد من جوجل
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # إرسال الرسالة بنظام الـ Streaming عشان الرد يظهر كلمة كلمة
            response = st.session_state.chat.send_message(prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
            # حفظ الرد في الذاكرة
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error("جوجل مريحة شوية، اتأكد من الـ API Key وجرب تاني يا بطل.")
                  
