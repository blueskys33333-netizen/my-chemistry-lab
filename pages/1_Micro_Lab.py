
import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="Micro Lab",
    page_icon="⚛️",
    layout="wide"
)

st.title("⚛️ MICRO LAB")
st.caption("원자와 분자의 움직임을 관찰하는 미시세계 실험실")

st.markdown("---")

# 실험 환경
st.sidebar.header("실험 환경")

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

# 입자 데이터 초기화
if "micro_particles" not in st.session_state:
    st.session_state.micro_particles = np.random.rand(40, 2)

if "micro_velocities" not in st.session_state:
    st.session_state.micro_velocities = (
        np.random.randn(40, 2) * 0.01
    )

# 입자 개수 변경
if len(st.session_state.micro_particles) != particle_count:
    st.session_state.micro_particles = np.random.rand(
        particle_count, 2
    )
    st.session_state.micro_velocities = (
        np.random.randn(particle_count, 2) * 0.01
    )

# 온도에 따른 운동 속도 조절
thermal_factor = np.sqrt(temperature / 300)

st.subheader("🔬 입자 관찰 공간")

col1, col2 = st.columns([3, 1])

with col1:
    positions = st.session_state.micro_particles

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=positions[:, 0],
        y=positions[:, 1],
        mode="markers",
        marker=dict(
            size=13,
            color="#42E8C4",
            line=dict(width=1, color="white")
        ),
        name="입자"
    ))

    fig.update_layout(
        height=520,
        paper_bgcolor="#101820",
        plot_bgcolor="#101820",
        font=dict(color="white"),
        xaxis=dict(
            range=[0, 1],
            showgrid=True,
            gridcolor="#344958",
            zeroline=False
        ),
        yaxis=dict(
            range=[0, 1],
            showgrid=True,
            gridcolor="#344958",
            zeroline=False,
            scaleanchor="x"
        ),
        margin=dict(l=20, r=20, t=20, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### 📊 실험 정보")
    st.metric("입자 수", particle_count)
    st.metric("현재 온도", f"{temperature} K")
    st.metric("운동 배율", f"{speed:.1f}x")

    st.markdown("---")
    st.write("**관찰 대상**")
    st.info("개념적인 입자 모델")

st.markdown("---")

st.subheader("🎮 실험 조작")

left, right = st.columns(2)

with left:
    if st.button("▶ 입자 한 단계 움직이기", use_container_width=True):
        positions = st.session_state.micro_particles
        velocities = st.session_state.micro_velocities

        movement = velocities * thermal_factor * speed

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

        st.session_state.micro_particles = positions
        st.session_state.micro_velocities = velocities
        st.rerun()

with right:
    if st.button("🔄 입자 초기화", use_container_width=True):
        st.session_state.micro_particles = np.random.rand(
            particle_count, 2
        )
        st.session_state.micro_velocities = (
            np.random.randn(particle_count, 2) * 0.01
        )
        st.rerun()

st.markdown("---")

st.subheader("📖 과학 정보")

st.write("""
- 온도가 높아지면 입자의 평균 운동 에너지가 증가합니다.
- 이 화면은 입자 운동을 단순화한 2D 개념 모델입니다.
- 실제 원자와 분자의 상호작용을 완전히 재현하는 시뮬레이션은 아닙니다.
""")
