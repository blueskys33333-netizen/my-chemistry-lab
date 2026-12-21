
import streamlit as st
import numpy as np
import plotly.graph_objects as go

from engines.lab_system import create_lab_system


# ============================================================
# 페이지 설정
# ============================================================

st.set_page_config(
    page_title="Micro Lab",
    page_icon="⚛️",
    layout="wide"
)

st.title("⚛️ MICRO LAB")
st.caption("원자와 분자의 움직임을 관찰하는 미시세계 실험실")
st.markdown("---")


# ============================================================
# 통합 엔진 초기화
# ============================================================

if "lab_system" not in st.session_state:
    st.session_state.lab_system = create_lab_system()

lab_system = st.session_state.lab_system
lab_system.select_lab("micro")


# ============================================================
# 입자 데이터 초기화
# ============================================================

if "micro_particles" not in st.session_state:
    st.session_state.micro_particles = np.random.rand(40, 2)

if "micro_velocities" not in st.session_state:
    st.session_state.micro_velocities = (
        np.random.randn(40, 2) * 0.01
    )

if "micro_engine_ids" not in st.session_state:
    st.session_state.micro_engine_ids = []

if "micro_engine_count" not in st.session_state:
    st.session_state.micro_engine_count = 0

if "micro_step_count" not in st.session_state:
    st.session_state.micro_step_count = 0


# ============================================================
# 입자를 통합 엔진에 등록하는 함수
# ============================================================

def rebuild_micro_particles(count):

    lab_system.clear_workspace("micro")

    particles = st.session_state.micro_particles
    engine_ids = []

    for i in range(count):

        engine_obj = lab_system.add_object(
            name=f"입자 {i + 1}",
            category="particle",
            x=float(particles[i, 0] * 100),
            y=float(particles[i, 1] * 100),
            properties={
                "visual_color": "#42E8C4",
                "visual_size": 13,
                "visual_symbol": "circle",
                "particle_index": i
            },
            lab="micro"
        )

        engine_ids.append(engine_obj["id"])

    st.session_state.micro_engine_ids = engine_ids
    st.session_state.micro_engine_count = count


# ============================================================
# 실험 환경
# ============================================================

st.sidebar.header("🌡️ 실험 환경")

temperature = st.sidebar.slider(
    "온도 (K)",
    min_value=1,
    max_value=1000,
    value=300
)

particle_count = st.sidebar.slider(
    "입자 개수",
    min_value=5,
    max_value=150,
    value=40
)

speed = st.sidebar.slider(
    "입자 움직임 배율",
    min_value=0.1,
    max_value=5.0,
    value=1.0
)

thermal_factor = np.sqrt(temperature / 300)


# ============================================================
# 입자 개수 변경 처리
# ============================================================

if len(st.session_state.micro_particles) != particle_count:

    st.session_state.micro_particles = np.random.rand(
        particle_count,
        2
    )

    st.session_state.micro_velocities = (
        np.random.randn(particle_count, 2) * 0.01
    )

    st.session_state.micro_engine_ids = []

    st.session_state.micro_engine_count = 0


# ============================================================
# 엔진과 입자 데이터 동기화
# ============================================================

if (
    len(st.session_state.micro_engine_ids) != particle_count
    or st.session_state.micro_engine_count != particle_count
):

    rebuild_micro_particles(particle_count)


# ============================================================
# 실험 정보 및 관찰 공간
# ============================================================

st.subheader("🔬 입자 관찰 공간")

col1, col2 = st.columns([3, 1])


# ============================================================
# 통합 엔진 시각화
# ============================================================

with col1:

    render_result = lab_system.render("micro")

    if render_result.get("success"):

        fig = go.Figure(
            data=render_result.get("traces", [])
        )

        bounds = render_result.get("bounds", {})

        x_min = bounds.get("x_min", -10)
        x_max = bounds.get("x_max", 110)
        y_min = bounds.get("y_min", -10)
        y_max = bounds.get("y_max", 110)

        fig.update_layout(
            height=520,
            paper_bgcolor="#101820",
            plot_bgcolor="#101820",
            font=dict(color="white"),
            xaxis=dict(
                range=[x_min, x_max],
                showgrid=True,
                gridcolor="#344958",
                zeroline=False,
                title="X"
            ),
            yaxis=dict(
                range=[y_min, y_max],
                showgrid=True,
                gridcolor="#344958",
                zeroline=False,
                scaleanchor="x",
                title="Y"
            ),
            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            ),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="micro_lab_workspace"
        )

        validation = render_result.get("validation", {})

        for warning in validation.get("warnings", []):
            st.warning(warning)

    else:

        st.error("실험 공간을 표시하지 못했습니다.")

        for error in render_result.get("errors", []):
            st.write(error)


# ============================================================
# 실험 정보
# ============================================================

with col2:

    st.markdown("### 📊 실험 정보")

    st.metric(
        "입자 수",
        particle_count
    )

    st.metric(
        "현재 온도",
        f"{temperature} K"
    )

    st.metric(
        "운동 배율",
        f"{speed:.1f}x"
    )

    st.metric(
        "진행 단계",
        st.session_state.micro_step_count
    )

    st.markdown("---")

    st.write("**관찰 대상**")

    st.info("2D 입자 모델")

    st.caption(
        "입자 위치는 통합 작업 공간 엔진에서 관리합니다."
    )


# ============================================================
# 실험 조작
# ============================================================

st.markdown("---")
st.subheader("🎮 실험 조작")

left, right = st.columns(2)


# ============================================================
# 입자 한 단계 이동
# ============================================================

with left:

    if st.button(
        "▶ 입자 한 단계 움직이기",
        use_container_width=True
    ):

        positions = st.session_state.micro_particles.copy()

        velocities = st.session_state.micro_velocities.copy()

        movement = velocities * thermal_factor * speed

        positions = positions + movement

        # 실험 공간 경계에서 반사

        for axis in range(2):

            below = positions[:, axis] < 0
            above = positions[:, axis] > 1

            positions[below, axis] = 0
            positions[above, axis] = 1

            velocities[below | above, axis] *= -1

        # 엔진의 각 입자 위치 갱신

        for i, engine_id in enumerate(
            st.session_state.micro_engine_ids
        ):

            lab_system.move_object(
                engine_id,
                float(positions[i, 0] * 100),
                float(positions[i, 1] * 100),
                lab="micro"
            )

        st.session_state.micro_particles = positions

        st.session_state.micro_velocities = velocities

        st.session_state.micro_step_count += 1

        st.rerun()


# ============================================================
# 입자 초기화
# ============================================================

with right:

    if st.button(
        "🔄 입자 초기화",
        use_container_width=True
    ):

        st.session_state.micro_particles = np.random.rand(
            particle_count,
            2
        )

        st.session_state.micro_velocities = (
            np.random.randn(particle_count, 2) * 0.01
        )

        st.session_state.micro_step_count = 0

        rebuild_micro_particles(particle_count)

        st.rerun()


# ============================================================
# 과학 정보
# ============================================================

st.markdown("---")

st.subheader("📖 과학 정보")

st.write("""
- 온도가 높아지면 입자의 평균 운동 에너지가 증가합니다.
- 이 화면은 입자 운동을 단순화한 2D 개념 모델입니다.
- 입자 사이의 실제 분자간 힘과 충돌을 완전히 계산하지 않습니다.
- 실제 원자와 분자의 양자역학적 움직임을 재현하는 시뮬레이션은 아닙니다.
""")

st.caption(
    "MY CHEMISTRY LAB · Micro Laboratory · Educational Simulation"
)
