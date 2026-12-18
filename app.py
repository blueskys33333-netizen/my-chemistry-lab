
import streamlit as st

st.set_page_config(
    page_title="MY CHEMISTRY LAB",
    page_icon="🧪",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #101820;
    color: #ffffff;
}
header {
    background: transparent !important;
}
.block-container {
    padding-top: 2rem;
}
.lab-title {
    font-size: 42px;
    font-weight: 800;
    color: #65e6c4;
}
.lab-subtitle {
    color: #aab8c2;
    font-size: 16px;
}
.lab-card {
    background: #1b2935;
    padding: 24px;
    border-radius: 16px;
    border: 1px solid #344958;
    min-height: 170px;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="lab-title">🧪 MY CHEMISTRY LAB</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="lab-subtitle">나만의 화학 실험실에 오신 것을 환영합니다.</div>',
    unsafe_allow_html=True
)

st.divider()

st.subheader("실험실 선택")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="lab-card">
        <h2>⚛️ Micro Lab</h2>
        <p>원자, 분자, 입자와 양자 세계를 탐구합니다.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("미시세계 실험실 열기", use_container_width=True):
        st.session_state.lab = "micro"

with col2:
    st.markdown("""
    <div class="lab-card">
        <h2>🧫 Macro Lab</h2>
        <p>물질의 혼합, 화학 반응과 거시적 현상을 탐구합니다.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("거시세계 실험실 열기", use_container_width=True):
        st.session_state.lab = "macro"

st.divider()

if "lab" in st.session_state:
    if st.session_state.lab == "micro":
        st.subheader("⚛️ Micro Lab")
        st.info("미시세계 실험실은 다음 개발 단계에서 구현합니다.")
    else:
        st.subheader("🧫 Macro Lab")
        st.info("거시세계 실험실은 다음 개발 단계에서 구현합니다.")

st.caption("MY CHEMISTRY LAB · Educational Simulation")
