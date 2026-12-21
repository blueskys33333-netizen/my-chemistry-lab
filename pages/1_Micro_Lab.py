
import streamlit as st
import numpy as np
import plotly.graph_objects as go

from engines.lab_system import create_lab_system


# --------------------------------------------------
# 페이지 설정
# --------------------------------------------------

st.set_page_config(
    page_title="Micro Lab",
    page_icon="⚛️",
    layout="wide"
)

st.title("⚛️ MICRO LAB")
st.caption("원자와 분자의 움직임을 관찰하는 미시세계 실험실")


# --------------------------------------------------
# 통합 엔진 초기화
# --------------------------------------------------

if "lab_system" not in st.session_state:
    st.session_state.lab_system = create_lab_system()

lab_system = st.session_state.lab_system
lab_system.select_lab("micro")


# --------------------------------------------------
# 입자 생성 함수
# --------------------------------------------------

def create_particles(count):

    lab_system.clear_workspace("micro")

    positions = np.random.rand(count, 2)
    velocities = np.random.randn(count, 2) * 0.01

    object_ids = []

    for i in range(count):

        obj = lab_system.add_object(
            name=f"입자 {i + 1}",
            category="particle",
            x=float(positions[i, 0]),
            y=float(positions[i, 1]),
            properties={
                "visual_size": 13,
                "visual_color": "#42E8C4",
                "visual_symbol": "circle"
            },
            lab="micro"
        )

        object_ids.append(obj["id"])

    st.session_state.micro_particles = positions
    st.session_state.micro_velocities = velocities
    st.session_state.micro_object_ids = object_ids


# --------------------------------------------------
# 세션 상태
# --------------------------------------------------

if "micro_particles" not in st.session_state:
    create_particles(40)

if "micro_object_ids" not in st.session_state:
    create_particles(40)


# --------------------------------------------------
# 실험 환경
# --------------------------------------------------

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

show_grid = st.sidebar.checkbox(
    "격자 표시",
    value=True
)

lab_system.set_grid(show_grid, "micro")


# --------------------------------------------------
# 입자 개수 변경
# --------------------------------------------------

if len(st.session_state.micro_particles) != particle_count:
    create_particles(particle_count)


# --------------------------------------------------
# 환경 데이터 연결
# --------------------------------------------------

try:

    lab_system.update_environment({
        "temperature": temperature
    })

except (ValueError, TypeError):
    pass


# --------------------------------------------------
# 실험 공간
# --------------------------------------------------

st.subheader("🔬 입자 관찰 공간")

left, right = st.columns([3, 1])

with left:

    render_result = lab_system.render("micro")

    if render_result.get("success"):

        fig = go.Figure(
            data=render_result.get("traces", [])
        )

        bounds = render_result.get(
            "bounds",
            {
                "x_min": -0.1,
                "x_max": 1.1,
                "y_min": -0.1,
                "y_max": 1.1
            }
        )

        fig.update_layout(
            height=520,
            paper_bgcolor="#101820",
            plot_bgcolor="#101820",
            font=dict(color="white"),
            xaxis=dict(
                range=[
                    min(-0.1, bounds["x_min"]),
                    max(1.1, bounds["x_max"])
                ],
                title="X",
                gridcolor="#344958"
            ),
            yaxis=dict(
                range=[
                    min(-0.1, bounds["y_min"]),
                    max(1.1, bounds["y_max"])
                ],
                title="Y",
                gridcolor="#344958",
                scaleanchor="x"
            ),
            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.error("실험 공간을 표시할 수 없습니다.")

        for error in render_result.get("errors", []):
            st.write(error)


with right:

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
        "실험실",
        "MICRO"
    )

    st.divider()

    st.info(
        "통합 엔진이 입자 위치와 시각화를 관리합니다."
    )


# --------------------------------------------------
# 입자 운동
# --------------------------------------------------

st.divider()

st.subheader("🎮 실험 조작")

left, right = st.columns(2)

with left:

    if st.button(
        "▶ 입자 한 단계 움직이기",
        use_container_width=True
    ):

        positions = st.session_state.micro_particles
        velocities = st.session_state.micro_velocities
        object_ids = st.session_state.micro_object_ids

        thermal_factor = np.sqrt(temperature / 300)

        movement = (
            velocities
            * thermal_factor
            * speed
        )

        positions = positions + movement

        # 실험 공간 경계에서 반사

        for axis in range(2):

            for i in range(len(positions)):

                if positions[i, axis] < 0:

                    positions[i, axis] = 0
                    velocities[i, axis] *= -1

                elif positions[i, axis] > 1:

                    positions[i, axis] = 1
                    velocities[i, axis] *= -1

        # 통합 엔진에 새 위치 반영

        for i, object_id in enumerate(object_ids):

            lab_system.move_object(
                object_id,
                float(positions[i, 0]),
                float(positions[i, 1]),
                lab="micro"
            )

        st.session_state.micro_particles = positions
        st.session_state.micro_velocities = velocities

        st.rerun()


with right:

    if st.button(
        "🔄 입자 초기화",
        use_container_width=True
    ):

        create_particles(particle_count)

        st.rerun()


# --------------------------------------------------
# 실험실 상태
# --------------------------------------------------

st.divider()

st.subheader("🧰 실험실 엔진 상태")

status = lab_system.get_status()

micro_status = status.get("micro", {})

st.write("**Micro Lab 작업 공간 통계**")

st.json(micro_status)


# --------------------------------------------------
# 과학 정보
# --------------------------------------------------

st.divider()

st.subheader("📖 과학 정보")

st.write("""
- 온도가 높아지면 입자의 평균 운동 에너지가 증가합니다.
- 입자의 운동 속도는 온도와 운동 배율에 영향을 받습니다.
- 입자가 실험 공간의 경계에 도달하면 반사됩니다.
- 현재 모델은 단순화된 2D 입자 운동 모델입니다.
- 실제 원자와 분자의 상호작용을 완전히 재현하지는 않습니다.
""")

st.caption(
    "MY CHEMISTRY LAB · Micro Laboratory · Unified Engine"
)
