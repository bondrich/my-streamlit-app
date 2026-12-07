import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

# .env 환경변수 로딩
load_dotenv()


st.set_page_config(
    page_title='💬 LLM Chatbot',
    page_icon='💬'
)

st.title('💬 LLM 챗봇')

# --- 모델 목록 ---
MODELS = {
    'OpenAI': [
        'gpt-4o-mini',
        'gpt-4o',
        'gpt-4.1-mini',
    ],
    'Gemini': [
        'gemini-3-flash-preview',
        'gemini-2.5-flash',
        'gemini-2.5-pro',
    ],
}

# --- 대화 기록 초기화 ---
st.session_state.setdefault('messages', [])

# --- 사이드바 ---
with st.sidebar:

    provider = st.radio(
        'Provider',
        ['OpenAI', 'Gemini'],
        horizontal=True
    )

    model = st.selectbox(
        '모델',
        MODELS[provider]
    )

    system = st.text_area(
        '시스템 프롬프트',
        '당신은 친절한 한국어 비서입니다.',
        height=140
    )

    temperature = st.slider(
        'Temperature',
        0.0,
        1.5,
        1.0,
        0.1
    )

    if st.button('🗑️ 대화 초기화'):
        st.session_state.messages = []
        st.rerun()


# --- LangChain 모델 생성 ---
def create_llm(provider, model, temperature):

    if provider == 'OpenAI':

        return ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=st.secrets['OPENAI_API_KEY'],
        )

    elif provider == 'Gemini':

        return ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=st.secrets['GEMINI_API_KEY'],
        )


# --- Streamlit 메시지를 LangChain 메시지로 변환 ---
def convert_messages(messages, system):

    lc_messages = [
        SystemMessage(content=system)
    ]

    for m in messages:

        if m['role'] == 'user':
            lc_messages.append(
                HumanMessage(content=m['content'])
            )

        elif m['role'] == 'assistant':
            lc_messages.append(
                AIMessage(content=m['content'])
            )

    return lc_messages


# --- 과거 메시지 출력 ---
for m in st.session_state.messages:

    with st.chat_message(m['role']):
        st.markdown(m['content'])


# --- 새 입력 처리 ---
if prompt := st.chat_input('메시지 입력...'):

    st.session_state.messages.append({
        'role': 'user',
        'content': prompt
    })

    with st.chat_message('user'):
        st.markdown(prompt)

    with st.chat_message('assistant'):

        try:

            # 모델 생성
            llm = create_llm(
                provider,
                model,
                temperature
            )

            # 메시지 변환
            messages = convert_messages(
                st.session_state.messages,
                system
            )

            # LangChain Streaming
            final = st.write_stream(
                chunk.content
                for chunk in llm.stream(messages)
                if isinstance(chunk.content, str)
                and chunk.content
            )

            # 대화 기록 저장
            st.session_state.messages.append({
                'role': 'assistant',
                'content': final
            })

        except Exception as e:

            st.error(f'API 오류: {e}')
