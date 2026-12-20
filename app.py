
import streamlit as st

from engines.lab_controller import create_lab_controller
from engines.lab_system import create_lab_system


# --------------------------------------------------
# 페이지 기본 설정
# --------------------------------------------------

st.set_page_config(
    page_title="MY CHEMISTRY LAB",
    page_icon="⚗️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# 기존 계산 엔진 초기화
# --------------------------------------------------

if "lab_controller" not in st.session_state:
    st.session_state.lab_controller = create_lab_controller()

lab = st.session_state.lab_controller


# --------------------------------------------------
# 새로운 통합 실험실 시스템 초기화
# --------------------------------------------------

if "lab_system" not in st.session_state:
    st.session_state.lab_system = create_lab_system()

lab_system = st.session_state.lab_system


# --------------------------------------------------
# 공통 실험 기록 초기화
# --------------------------------------------------

if "experiment_history" not in st.session_state:
    st.session_state.experiment_history = []


# --------------------------------------------------
# 디자인
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0b1020;
        color: #e8edf7;
    }

    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #70c7ff;
        margin-bottom: 0;
    }

    .sub-title {
        color: #aab8cc;
        font-size: 16px;
        margin-top: 5px;
    }

    .lab-card {
        background: #151f33;
        border: 1px solid #293b58;
        border-radius: 15px;
        padding: 22px;
        min-height: 190px;
    }

    .lab-card h3 {
        color: #80d4ff;
    }

    .lab-card p {
        color: #c1ccdc;
    }

    .status {
        color: #8ee6ae;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 사이드바
# --------------------------------------------------

with st.sidebar:

    st.title("⚗️ MY CHEMISTRY LAB")
    st.caption("Virtual Science Laboratory")

    st.divider()

    st.subheader("실험실")

    st.page_link(
        "app.py",
        label="🏠 메인 화면",
    )

    st.page_link(
        "pages/1_Micro_Lab.py",
        label="🔬 Micro Lab",
    )

    st.page_link(
        "pages/2_Macro_Lab.py",
        label="🧪 Macro Lab",
    )

    st.divider()

    st.subheader("엔진 상태")

    engine_status = lab.get_engine_status()

    engine_names = {
        "reaction": "화학 반응",
        "thermodynamics": "열역학",
        "equilibrium": "화학 평형",
        "gas": "기체",
        "solution": "용액",
        "kinetics": "반응 속도",
        "measurement": "측정",
        "experiments": "실험 관리",
    }

    for key, name in engine_names.items():

        if engine_status.get(key):
            st.markdown(f"🟢 {name}")
        else:
            st.markdown(f"🔴 {name}")


# --------------------------------------------------
# 메인 화면
# --------------------------------------------------

st.markdown(
    '<div class="main-title">MY CHEMISTRY LAB</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="sub-title">'
    '물질을 배치하고 과학 법칙을 탐구하는 가상 실험실'
    '</div>',
    unsafe_allow_html=True,
)

st.divider()


# --------------------------------------------------
# 실험실 선택
# --------------------------------------------------

st.subheader("실험실 선택")

col1, col2 = st.columns(2)


with col1:

    st.markdown("""
    <div class="lab-card">
        <h3>🔬 MICRO LAB</h3>
        <p>미시세계의 구조와 상호작용을 탐구합니다.</p>
        <p>분자 · 원자 · 원자핵 · 쿼크</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button(
        "MICRO LAB 입장",
        use_container_width=True,
    ):

        lab_system.select_lab("micro")

        st.switch_page("pages/1_Micro_Lab.py")


with col2:

    st.markdown("""
    <div class="lab-card">
        <h3>🧪 MACRO LAB</h3>
        <p>물질의 성질과 화학 현상을 탐구합니다.</p>
        <p>용액 · 반응 · 열역학 · 평형 · 기체</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button(
        "MACRO LAB 입장",
        use_container_width=True,
    ):

        lab_system.select_lab("macro")

        st.switch_page("pages/2_Macro_Lab.py")


# --------------------------------------------------
# 통합 시뮬레이션 엔진
# --------------------------------------------------

st.divider()

st.subheader("⚙️ 통합 시뮬레이션 엔진")

status_values = list(engine_status.values())

active_count = sum(status_values)

st.metric(
    "초기화된 계산 엔진",
    f"{active_count} / {len(status_values)}",
)

st.progress(
    active_count / len(status_values)
    if status_values else 0
)

st.caption(
    "엔진이 초기화되었다는 뜻이며, "
    "모든 과학 시뮬레이션 기능이 완성되었다는 뜻은 아닙니다."
)


# --------------------------------------------------
# 새로운 통합 시스템 상태
# --------------------------------------------------

st.divider()

st.subheader("🧩 실험실 통합 시스템")

system_status = lab_system.get_status()

state = system_status["state"]

a, b, c = st.columns(3)

a.metric(
    "현재 실험실",
    state["active_lab"].upper(),
)

b.metric(
    "시뮬레이션 상태",
    state["simulation_status"],
)

c.metric(
    "시뮬레이션 시간",
    f'{state["simulation_time"]:.2f}',
)


micro_count = system_status["micro"]["total_objects"]
macro_count = system_status["macro"]["total_objects"]

a, b = st.columns(2)

a.metric(
    "Micro Lab 배치 물체",
    micro_count,
)

b.metric(
    "Macro Lab 배치 물체",
    macro_count,
)


# --------------------------------------------------
# 개발 현황
# --------------------------------------------------

st.divider()

st.subheader("실험실 개발 현황")

st.info("""
현재 연결된 계산 모듈:

- 화학 반응 계산
- 열역학 계산
- 화학 평형 계산
- 기체 상태 계산
- 용액 계산
- 반응 속도 계산
- 측정 및 실험 관리

새로운 통합 시스템:

- Micro / Macro 작업 공간 관리
- 물질과 도구 배치 데이터
- 물체 선택 및 이동
- 시각화 데이터 생성
- 실험 데이터 유효성 검사

아직 실제 화면 조작과 모든 과학 계산 엔진이
완전히 연결된 상태는 아닙니다.
""")


st.caption(
    "MY CHEMISTRY LAB | Integrated Development Version"
)
