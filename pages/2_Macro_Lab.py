
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="Macro Lab",
    page_icon="🧫",
    layout="wide"
)

st.title("🧫 MACRO LAB")
st.caption("거시세계 자유 실험실 · 2D Material Laboratory")

# -----------------------------
# 물질 데이터베이스
# -----------------------------

SUBSTANCES = {
    "물": {
        "category": "액체",
        "formula": "H₂O",
        "molar_mass": 18.015,
        "density": 1.000,
        "state": "액체",
        "color": "#55B8FF"
    },
    "식용유": {
        "category": "액체",
        "formula": "혼합물",
        "molar_mass": None,
        "density": 0.920,
        "state": "액체",
        "color": "#E8C75A"
    },
    "설탕물": {
        "category": "용액",
        "formula": "혼합물",
        "molar_mass": None,
        "density": None,
        "state": "액체",
        "color": "#D8E9FF"
    },
    "염화나트륨": {
        "category": "염류",
        "formula": "NaCl",
        "molar_mass": 58.44,
        "density": 2.165,
        "state": "고체",
        "color": "#FFFFFF"
    },
    "설탕": {
        "category": "유기물",
        "formula": "C₁₂H₂₂O₁₁",
        "molar_mass": 342.30,
        "density": 1.59,
        "state": "고체",
        "color": "#F3D7A0"
    },
    "이산화탄소": {
        "category": "기체",
        "formula": "CO₂",
        "molar_mass": 44.01,
        "density": 0.00198,
        "state": "기체",
        "color": "#B5C7D3"
    },
    "산소": {
        "category": "기체",
        "formula": "O₂",
        "molar_mass": 32.00,
        "density": 0.00143,
        "state": "기체",
        "color": "#A8D8FF"
    },
    "질소": {
        "category": "기체",
        "formula": "N₂",
        "molar_mass": 28.014,
        "density": 0.00125,
        "state": "기체",
        "color": "#B9B9E8"
    },
    "철": {
        "category": "원소",
        "formula": "Fe",
        "molar_mass": 55.845,
        "density": 7.874,
        "state": "고체",
        "color": "#A0A0A0"
    },
    "구리": {
        "category": "원소",
        "formula": "Cu",
        "molar_mass": 63.546,
        "density": 8.96,
        "state": "고체",
        "color": "#D58B57"
    }
}

APPARATUS = [
    "비커",
    "삼각 플라스크",
    "시험관",
    "메스실린더",
    "스포이드",
    "온도계",
    "전자저울",
    "교반기",
    "가열 장치",
    "냉각 장치",
    "pH 측정기",
    "압력계",
    "기체 포집 장치"
]

# -----------------------------
# 세션 데이터
# -----------------------------

if "macro_objects" not in st.session_state:
    st.session_state.macro_objects = []

if "macro_tools" not in st.session_state:
    st.session_state.macro_tools = []

if "macro_running" not in st.session_state:
    st.session_state.macro_running = False

if "macro_time" not in st.session_state:
    st.session_state.macro_time = 0

# -----------------------------
# 사이드바 환경 설정
# -----------------------------

with st.sidebar:
    st.header("🌡️ 환경 조절")

    temperature = st.slider(
        "온도 (K)",
        200, 500, 298
    )

    pressure = st.slider(
        "압력 (atm)",
        0.1, 5.0, 1.0, 0.1
    )

    volume = st.slider(
        "공간 부피 (L)",
        0.1, 100.0, 10.0
    )

    concentration = st.slider(
        "농도 (mol/L)",
        0.0, 5.0, 1.0, 0.1
    )

    st.divider()

    st.subheader("⏱️ 시간 설정")

    time_speed = st.select_slider(
        "시간 배속",
        options=[0.25, 1.0, 2.0, 5.0, 10.0],
        value=1.0
    )

    st.divider()

    st.subheader("📊 현재 환경")

    st.metric("온도", f"{temperature} K")
    st.metric("압력", f"{pressure:.1f} atm")
    st.metric("부피", f"{volume:.1f} L")

st.session_state.lab_temperature = temperature
st.session_state.lab_pressure = pressure
st.session_state.lab_volume = volume

# -----------------------------
# 탭 구성
# -----------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "🔬 실험 공간",
    "🧪 물질 보관함",
    "🛠️ 실험 도구",
    "📊 측정 및 분석"
])

# -----------------------------
# 실험 공간
# -----------------------------

with tab1:
    st.subheader("무한 2D 실험 공간")

    st.caption(
        "현재 화면은 무한 공간을 표현하는 초기 작업 영역입니다. "
        "표시 영역 밖의 좌표는 아직 구현되지 않았습니다."
    )

    left, right = st.columns([3, 1])

    with right:
        st.markdown("### 물질 배치")

        substance = st.selectbox(
            "배치할 물질",
            list(SUBSTANCES.keys())
        )

        amount = st.number_input(
            "물질 양 (g)",
            min_value=0.1,
            max_value=1000.0,
            value=10.0
        )

        x = st.slider("X 위치", 0, 100, 50)
        y = st.slider("Y 위치", 0, 100, 50)

        if st.button("＋ 물질 배치", use_container_width=True):
            st.session_state.macro_objects.append({
                "name": substance,
                "amount": amount,
                "x": x,
                "y": y
            })
            st.rerun()

        st.divider()

        if st.session_state.macro_objects:
            selected_index = st.selectbox(
                "배치된 물질 선택",
                range(len(st.session_state.macro_objects)),
                format_func=lambda i:
                    f"{i + 1}. {st.session_state.macro_objects[i]['name']}"
            )

            if st.button("선택 물질 제거"):
                st.session_state.macro_objects.pop(selected_index)
                st.rerun()

        if st.button("전체 물질 제거"):
            st.session_state.macro_objects = []
            st.rerun()

    with left:
        objects = st.session_state.macro_objects

        fig = go.Figure()

        for obj in objects:
            info = SUBSTANCES[obj["name"]]

            fig.add_trace(go.Scatter(
                x=[obj["x"]],
                y=[obj["y"]],
                mode="markers+text",
                text=[obj["name"]],
                textposition="top center",
                marker=dict(
                    size=25,
                    color=info["color"],
                    line=dict(width=1, color="white")
                ),
                name=obj["name"]
            ))

        fig.update_layout(
            height=550,
            paper_bgcolor="#101820",
            plot_bgcolor="#14232F",
            font=dict(color="white"),
            xaxis=dict(
                range=[0, 100],
                title="X",
                gridcolor="#344958"
            ),
            yaxis=dict(
                range=[0, 100],
                title="Y",
                gridcolor="#344958"
            ),
            margin=dict(l=20, r=20, t=20, b=20)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    st.subheader("시뮬레이션 제어")

    a, b, c = st.columns(3)

    with a:
        if st.button("▶ 실험 실행", use_container_width=True):
            st.session_state.macro_running = True
            st.session_state.macro_time += time_speed
            st.success("시뮬레이션 한 단계가 진행되었습니다.")

    with b:
        if st.button("Ⅱ 일시 정지", use_container_width=True):
            st.session_state.macro_running = False
            st.info("시뮬레이션을 일시 정지했습니다.")

    with c:
        if st.button("↻ 초기화", use_container_width=True):
            st.session_state.macro_running = False
            st.session_state.macro_time = 0
            st.session_state.macro_objects = []
            st.rerun()

    st.metric(
        "시뮬레이션 시간",
        f"{st.session_state.macro_time:.2f} 단위"
    )

    if st.button("현재 실험 상태 기록"):
        st.session_state.experiment_history.append({
            "실험": "Macro Lab",
            "배치 물질 수": len(st.session_state.macro_objects),
            "온도(K)": temperature,
            "압력(atm)": pressure,
            "부피(L)": volume,
            "시간": st.session_state.macro_time
        })
        st.success("실험 상태를 기록했습니다.")

# -----------------------------
# 물질 보관함
# -----------------------------

with tab2:
    st.subheader("물질 데이터베이스")

    categories = sorted(set(
        info["category"] for info in SUBSTANCES.values()
    ))

    selected_category = st.selectbox(
        "물질 카테고리",
        ["전체"] + categories
    )

    for name, info in SUBSTANCES.items():
        if selected_category != "전체":
            if info["category"] != selected_category:
                continue

        with st.expander(
            f"{name} · {info['category']}"
        ):
            a, b, c = st.columns(3)

            a.write(f"**화학식**: {info['formula']}")

            b.write(
                "**몰질량**: " +
                (
                    f"{info['molar_mass']} g/mol"
                    if info["molar_mass"] is not None
                    else "혼합물"
                )
            )

            c.write(
                "**밀도**: " +
                (
                    f"{info['density']} g/cm³"
                    if info["density"] is not None
                    else "자료 없음"
                )
            )

            st.write(f"**상태:** {info['state']}")

    st.caption(
        "물질 데이터는 참고용이며 온도와 압력에 따라 "
        "물질의 상태와 물성이 달라질 수 있습니다."
    )

# -----------------------------
# 실험 도구
# -----------------------------

with tab3:
    st.subheader("실험 장비 보관함")

    col1, col2 = st.columns([2, 1])

    with col1:
        selected_tool = st.selectbox(
            "사용할 실험 도구",
            APPARATUS
        )

        if st.button("도구를 실험실에 추가"):
            st.session_state.macro_tools.append(selected_tool)
            st.success(f"{selected_tool} 추가 완료")

    with col2:
        st.metric(
            "배치된 도구",
            len(st.session_state.macro_tools)
        )

    st.divider()

    st.subheader("현재 실험 장비")

    if st.session_state.macro_tools:
        for i, tool in enumerate(st.session_state.macro_tools):
            st.write(f"{i + 1}. 🧰 {tool}")

        if st.button("모든 도구 제거"):
            st.session_state.macro_tools = []
            st.rerun()
    else:
        st.info("아직 배치된 실험 도구가 없습니다.")

# -----------------------------
# 측정 및 분석
# -----------------------------

with tab4:
    st.subheader("실험 환경 측정")

    a, b, c = st.columns(3)

    a.metric("온도", f"{temperature} K")
    b.metric("압력", f"{pressure:.2f} atm")
    c.metric("농도 설정값", f"{concentration:.2f} mol/L")

    st.divider()

    st.subheader("이상기체 상태방정식")

    st.write("PV = nRT")

    gas_moles = st.number_input(
        "기체 몰수 (mol)",
        min_value=0.0,
        max_value=100.0,
        value=1.0
    )

    R = 0.082057

    calculated_pressure = (
        gas_moles * R * temperature / volume
    )

    st.metric(
        "이상기체 계산 압력",
        f"{calculated_pressure:.4f} atm"
    )

    if st.button("기체 계산 결과 기록"):
        st.session_state.experiment_history.append({
            "실험": "이상기체 상태방정식",
            "몰수(mol)": gas_moles,
            "온도(K)": temperature,
            "부피(L)": volume,
            "압력(atm)": calculated_pressure
        })
        st.success("계산 결과를 저장했습니다.")

    st.divider()

    st.subheader("배치 물질 데이터")

    if st.session_state.macro_objects:
        df = pd.DataFrame(st.session_state.macro_objects)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("실험 공간에 배치된 물질이 없습니다.")

    st.caption(
        "현재 기체 계산은 이상기체 근사 모델입니다. "
        "실제 기체의 상호작용과 화학 반응을 계산하지 않습니다."
    )

st.divider()

st.caption(
    "MY CHEMISTRY LAB · Macro Laboratory · Educational Simulation"
)
