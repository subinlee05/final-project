import html
import json

import pandas as pd
import requests
import streamlit as st


# =========================================================
# 1. 기본 설정
# =========================================================

st.set_page_config(
    page_title="둘이서 고르는 데이트",
    page_icon="💕",
    layout="centered"
)

API_URL = "http://api:8000/recommend"


# =========================================================
# 2. 화면 디자인
# =========================================================

st.markdown(
    """
<style>
.block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

.main-title {
    text-align: center;
    font-size: 2.5rem;
    font-weight: 800;
    margin-bottom: 0.4rem;
}

.main-subtitle {
    text-align: center;
    font-size: 1.05rem;
    opacity: 0.75;
    margin-bottom: 2rem;
    line-height: 1.7;
}

.step-label {
    text-align: center;
    font-size: 0.9rem;
    opacity: 0.75;
    margin-top: 0.7rem;
    margin-bottom: 2rem;
}

.handoff-box {
    text-align: center;
    padding: 2.5rem 1.5rem;
    border-radius: 20px;
    background: rgba(255, 75, 110, 0.08);
    margin: 2rem 0;
}

.result-header {
    text-align: center;
    padding: 1.8rem;
    border-radius: 20px;
    background: rgba(255, 75, 110, 0.08);
    margin-bottom: 2rem;
}

.priority-card {
    text-align: center;
    padding: 1rem 0.5rem;
    border: 1px solid rgba(128, 128, 128, 0.3);
    border-radius: 14px;
    margin-bottom: 0.5rem;
}

.priority-rank {
    font-size: 0.9rem;
    opacity: 0.7;
    margin-bottom: 0.4rem;
}

.priority-name {
    font-size: 1.15rem;
    font-weight: 700;
}


/* 결과 화면 - 추천 코스 강조 */
.course-box {
    padding: 1.4rem 1.3rem;
    border-radius: 16px;
    background: rgba(255, 75, 110, 0.08);
    border: 1px solid rgba(255, 75, 110, 0.18);
    margin-top: 1rem;
    margin-bottom: 1.2rem;
}

.course-label {
    font-size: 0.9rem;
    font-weight: 700;
    opacity: 0.7;
    margin-bottom: 0.5rem;
}

.course-text {
    font-size: 1.45rem;
    font-weight: 800;
    line-height: 1.7;
}

.result-description {
    font-size: 1.05rem;
    line-height: 1.7;
    margin-bottom: 1.1rem;
}

.result-keywords {
    font-size: 0.98rem;
    line-height: 1.6;
    opacity: 0.85;
    margin-top: 0.5rem;
    margin-bottom: 0.9rem;
}

.result-tip {
    font-size: 0.95rem;
    line-height: 1.7;
    opacity: 0.82;
    padding-top: 0.8rem;
    border-top: 1px solid rgba(128, 128, 128, 0.25);
    margin-top: 1rem;
    margin-bottom: 1rem;
}

div[data-testid="stButton"] > button {
    border-radius: 12px;
    min-height: 3rem;
    font-weight: 700;
}
</style>
""",
    unsafe_allow_html=True
)


# =========================================================
# 3. Session State 초기화
# =========================================================

initial_state = {
    "step": 0,
    "name1": "",
    "name2": "",
    "person1_data": None,
    "person2_data": None,
    "result": None
}

for key, value in initial_state.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# 4. 우선순위 기본값
# =========================================================

PRIORITY_OPTIONS = [
    "장소",
    "새로움",
    "활동량"
]

PRIORITY_ICONS = {
    "장소": "🏠",
    "새로움": "✨",
    "활동량": "🏃"
}

PRIORITY_KEY_MAP = {
    "장소": "place",
    "새로움": "novelty",
    "활동량": "activity"
}


# =========================================================
# 5. 27개 전체 코스 데이터 불러오기
# =========================================================

@st.cache_data
def load_courses_dataframe():

    with open(
        "courses.json",
        "r",
        encoding="utf-8"
    ) as file:

        courses = json.load(file)

    rows = []

    for course in courses:

        rows.append(
            {
                "선택 키워드": " · ".join(
                    course["keywords"]
                ),
                "데이트 이름": course["title"],
                "결과 코스": course["course"],
                "간단 설명": course["description"],
                "팁": course["tip"]
            }
        )

    return pd.DataFrame(rows)


COURSES_DF = load_courses_dataframe()


# =========================================================
# 6. 공통 함수
# =========================================================

def get_priorities(
    first_priority,
    second_priority
):
    """
    1순위와 2순위를 받아
    place, novelty, activity의 순위를 반환한다.
    """

    third_priority = next(
        option
        for option in PRIORITY_OPTIONS
        if option not in [
            first_priority,
            second_priority
        ]
    )

    priorities = {
        "place": 0,
        "novelty": 0,
        "activity": 0
    }

    priorities[
        PRIORITY_KEY_MAP[first_priority]
    ] = 1

    priorities[
        PRIORITY_KEY_MAP[second_priority]
    ] = 2

    priorities[
        PRIORITY_KEY_MAP[third_priority]
    ] = 3

    return priorities, third_priority


def show_progress(current_step):
    """
    현재 진행 상황을 표시한다.
    """

    safe_name1 = html.escape(
        st.session_state.name1
    )

    safe_name2 = html.escape(
        st.session_state.name2
    )


    if current_step == 1:

        st.progress(33)

        st.markdown(
            f'<div class="step-label">'
            f'<b>{safe_name1}님 응답</b>'
            f' &nbsp; → &nbsp; '
            f'{safe_name2}님 응답'
            f' &nbsp; → &nbsp; '
            f'결과'
            f'</div>',
            unsafe_allow_html=True
        )


    elif current_step == 2:

        st.progress(50)

        st.markdown(
            f'<div class="step-label">'
            f'✓ {safe_name1}님 완료'
            f' &nbsp; → &nbsp; '
            f'{safe_name2}님 차례'
            f' &nbsp; → &nbsp; '
            f'결과'
            f'</div>',
            unsafe_allow_html=True
        )


    elif current_step == 3:

        st.progress(66)

        st.markdown(
            f'<div class="step-label">'
            f'✓ {safe_name1}님 완료'
            f' &nbsp; → &nbsp; '
            f'<b>{safe_name2}님 응답</b>'
            f' &nbsp; → &nbsp; '
            f'결과'
            f'</div>',
            unsafe_allow_html=True
        )


    elif current_step == 4:

        st.progress(100)

        st.markdown(
            f'<div class="step-label">'
            f'✓ {safe_name1}님 완료'
            f' &nbsp; → &nbsp; '
            f'✓ {safe_name2}님 완료'
            f' &nbsp; → &nbsp; '
            f'<b>결과</b>'
            f'</div>',
            unsafe_allow_html=True
        )


def render_priority_selector(person_key):
    """
    버튼을 순서대로 눌러
    1순위, 2순위, 3순위를 정한다.
    """

    first_key = (
        f"{person_key}_priority_first"
    )

    second_key = (
        f"{person_key}_priority_second"
    )

    first_priority = (
        st.session_state.get(first_key)
    )

    second_priority = (
        st.session_state.get(second_key)
    )


    st.subheader(
        "4. 세 가지 기준의 우선순위를 정해주세요"
    )


    # -----------------------------------------------------
    # 1순위 선택
    # -----------------------------------------------------

    if first_priority is None:

        st.markdown(
            "**🥇 1순위 기준을 선택해주세요**"
        )

        columns = st.columns(3)

        for column, option in zip(
            columns,
            PRIORITY_OPTIONS
        ):

            with column:

                if st.button(
                    f"{PRIORITY_ICONS[option]} "
                    f"{option}",
                    key=(
                        f"{person_key}"
                        f"_first_button_{option}"
                    ),
                    use_container_width=True
                ):

                    st.session_state[
                        first_key
                    ] = option

                    st.rerun()

        return None


    # -----------------------------------------------------
    # 2순위 선택
    # -----------------------------------------------------

    if second_priority is None:

        st.markdown(
            f"**🥇 1순위:** "
            f"{PRIORITY_ICONS[first_priority]} "
            f"{first_priority}"
        )

        st.markdown(
            "**🥈 2순위 기준을 선택해주세요**"
        )

        remaining_options = [
            option
            for option in PRIORITY_OPTIONS
            if option != first_priority
        ]

        columns = st.columns(
            len(remaining_options)
        )

        for column, option in zip(
            columns,
            remaining_options
        ):

            with column:

                if st.button(
                    f"{PRIORITY_ICONS[option]} "
                    f"{option}",
                    key=(
                        f"{person_key}"
                        f"_second_button_{option}"
                    ),
                    use_container_width=True
                ):

                    st.session_state[
                        second_key
                    ] = option

                    st.rerun()


        if st.button(
            "↩ 우선순위 다시 선택하기",
            key=(
                f"{person_key}"
                f"_priority_reset_first"
            )
        ):

            st.session_state.pop(
                first_key,
                None
            )

            st.session_state.pop(
                second_key,
                None
            )

            st.rerun()

        return None


    # -----------------------------------------------------
    # 3순위 자동 결정
    # -----------------------------------------------------

    priorities, third_priority = (
        get_priorities(
            first_priority,
            second_priority
        )
    )

    priority_order = [
        ("🥇 1순위", first_priority),
        ("🥈 2순위", second_priority),
        ("🥉 3순위", third_priority)
    ]


    st.markdown(
        "**선택한 우선순위**"
    )

    columns = st.columns(3)

    for column, (
        rank,
        option
    ) in zip(
        columns,
        priority_order
    ):

        with column:

            st.markdown(
                f'<div class="priority-card">'
                f'<div class="priority-rank">'
                f'{rank}'
                f'</div>'
                f'<div class="priority-name">'
                f'{PRIORITY_ICONS[option]} '
                f'{option}'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )


    if st.button(
        "↩ 우선순위 다시 선택하기",
        key=(
            f"{person_key}"
            f"_priority_reset_all"
        )
    ):

        st.session_state.pop(
            first_key,
            None
        )

        st.session_state.pop(
            second_key,
            None
        )

        st.rerun()


    return priorities


def render_preference_questions(person_key):
    """
    한 분의 취향 입력 화면을 표시한다.
    """


    # -----------------------------------------------------
    # 1. 공간
    # -----------------------------------------------------

    st.subheader(
        "1. 어떤 공간에서 데이트하고 싶나요?"
    )

    place = st.select_slider(
        "공간 선택",
        options=[
            "실내",
            "실내외 혼합",
            "실외"
        ],
        value="실내외 혼합",
        key=f"{person_key}_place",
        label_visibility="collapsed"
    )

    st.write("")


    # -----------------------------------------------------
    # 2. 새로움
    # -----------------------------------------------------

    st.subheader(
        "2. 어느 정도 새로운 데이트를 원하나요?"
    )

    novelty = st.select_slider(
        "새로움 선택",
        options=[
            "익숙함",
            "적당히 새로움",
            "이색적"
        ],
        value="적당히 새로움",
        key=f"{person_key}_novelty",
        label_visibility="collapsed"
    )

    st.write("")


    # -----------------------------------------------------
    # 3. 활동량
    # -----------------------------------------------------

    st.subheader(
        "3. 어느 정도 활동적인 데이트를 원하나요?"
    )

    activity = st.select_slider(
        "활동량 선택",
        options=[
            "낮은 활동량",
            "보통 활동량",
            "높은 활동량"
        ],
        value="보통 활동량",
        key=f"{person_key}_activity",
        label_visibility="collapsed"
    )

    st.divider()


    # -----------------------------------------------------
    # 4. 우선순위
    # -----------------------------------------------------

    priorities = render_priority_selector(
        person_key
    )


    return (
        place,
        novelty,
        activity,
        priorities
    )


def render_course(course):
    """
    추천 코스 한 개를 표시한다.
    코스를 가장 강조하고 팁은 보조 정보로 표시한다.
    """

    safe_title = html.escape(
        course["title"]
    )

    safe_course = html.escape(
        course["course"]
    )

    safe_description = html.escape(
        course["description"]
    )

    safe_keywords = html.escape(
        " · ".join(
            course["keywords"]
        )
    )

    safe_tip = html.escape(
        course["tip"]
    )


    # 데이트 이름
    st.markdown(
        f"## 💕 {safe_title}"
    )


    # 가장 중요한 추천 코스
    st.markdown(
        f'<div class="course-box">'
        f'<div class="course-label">'
        f'📍 데이트 코스'
        f'</div>'
        f'<div class="course-text">'
        f'{safe_course}'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )


    # 간단 설명
    st.markdown(
        f'<div class="result-description">'
        f'{safe_description}'
        f'</div>',
        unsafe_allow_html=True
    )


    # 추천 키워드
    st.markdown(
        f'<div class="result-keywords">'
        f'🏷️ <b>추천 키워드</b><br>'
        f'{safe_keywords}'
        f'</div>',
        unsafe_allow_html=True
    )


    # 데이트 팁
    st.markdown(
        f'<div class="result-tip">'
        f'💡 <b>데이트 팁</b><br>'
        f'{safe_tip}'
        f'</div>',
        unsafe_allow_html=True
    )


def reset_app():
    """
    모든 입력값을 지우고
    처음부터 다시 시작한다.
    """

    for key in list(
        st.session_state.keys()
    ):

        del st.session_state[key]

    st.rerun()


# =========================================================
# 7. 공통 제목
# =========================================================

st.markdown(
    '<div class="main-title">'
    '💕 둘이서 고르는 데이트'
    '</div>'
    '<div class="main-subtitle">'
    '각자 차례대로 취향을 선택하고<br>'
    '두 분 모두에게 잘 맞는 '
    '데이트를 찾아보세요.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# STEP 0. 두 분의 이름 입력
# =========================================================

if st.session_state.step == 0:

    st.subheader(
        "먼저 두 분의 이름을 입력해주세요"
    )


    with st.form(
        "name_form"
    ):

        name1 = st.text_input(
            "첫 번째 분의 이름",
            placeholder="이름을 입력하세요"
        )

        name2 = st.text_input(
            "두 번째 분의 이름",
            placeholder="이름을 입력하세요"
        )

        submitted = (
            st.form_submit_button(
                "데이트 취향 선택 시작하기 →",
                type="primary",
                use_container_width=True
            )
        )


    if submitted:

        if (
            not name1.strip()
            or not name2.strip()
        ):

            st.warning(
                "두 분의 이름을 모두 입력해주세요."
            )


        else:

            st.session_state.name1 = (
                name1.strip()
            )

            st.session_state.name2 = (
                name2.strip()
            )

            st.session_state.step = 1

            st.rerun()


# =========================================================
# STEP 1. 첫 번째 분 응답
# =========================================================

elif st.session_state.step == 1:

    show_progress(1)

    st.header(
        f"{st.session_state.name1}님, "
        f"응답해주세요 👋"
    )

    st.divider()


    (
        place1,
        novelty1,
        activity1,
        priorities1
    ) = render_preference_questions(
        "person1"
    )


    st.write("")


    if st.button(
        "내 응답 저장하고 다음으로 →",
        type="primary",
        use_container_width=True,
        disabled=(
            priorities1 is None
        )
    ):

        st.session_state.person1_data = {
            "name": (
                st.session_state.name1
            ),
            "place": place1,
            "novelty": novelty1,
            "activity": activity1,
            "priorities": priorities1
        }

        st.session_state.step = 2

        st.rerun()


# =========================================================
# STEP 2. 다음 분에게 화면 넘기기
# =========================================================

elif st.session_state.step == 2:

    show_progress(2)

    safe_name1 = html.escape(
        st.session_state.name1
    )

    safe_name2 = html.escape(
        st.session_state.name2
    )


    st.markdown(
        f'<div class="handoff-box">'
        f'<h2>'
        f'✅ {safe_name1}님의 응답이 '
        f'저장되었어요!'
        f'</h2>'
        f'<p style="font-size: 1.1rem; '
        f'margin-top: 1.5rem;">'
        f'이제 <b>{safe_name2}님</b>의 '
        f'차례예요.'
        f'</p>'
        f'<p style="font-size: 1.05rem;">'
        f'화면을 {safe_name2}님에게 '
        f'넘겨주세요.'
        f'</p>'
        f'</div>',
        unsafe_allow_html=True
    )


    if st.button(
        f"{st.session_state.name2}님 "
        f"응답 시작하기 →",
        type="primary",
        use_container_width=True
    ):

        st.session_state.step = 3

        st.rerun()


# =========================================================
# STEP 3. 두 번째 분 응답
# =========================================================

elif st.session_state.step == 3:

    show_progress(3)

    st.header(
        f"{st.session_state.name2}님, "
        f"응답해주세요 👋"
    )

    st.divider()


    (
        place2,
        novelty2,
        activity2,
        priorities2
    ) = render_preference_questions(
        "person2"
    )


    st.write("")


    if st.button(
        "💕 데이트 추천 결과 확인하기",
        type="primary",
        use_container_width=True,
        disabled=(
            priorities2 is None
        )
    ):

        st.session_state.person2_data = {
            "name": (
                st.session_state.name2
            ),
            "place": place2,
            "novelty": novelty2,
            "activity": activity2,
            "priorities": priorities2
        }


        # FastAPI 요청 형식
        request_data = {
            "person1": (
                st.session_state.person1_data
            ),
            "person2": (
                st.session_state.person2_data
            )
        }


        try:

            with st.spinner(
                "두 분의 취향을 "
                "분석하고 있어요..."
            ):

                response = requests.post(
                    API_URL,
                    json=request_data,
                    timeout=10
                )


            if response.status_code == 200:

                st.session_state.result = (
                    response.json()
                )

                st.session_state.step = 4

                st.rerun()


            else:

                try:

                    error_message = (
                        response.json().get(
                            "detail",
                            "추천 요청 중 오류가 "
                            "발생했습니다."
                        )
                    )

                except ValueError:

                    error_message = (
                        "추천 요청 중 오류가 "
                        "발생했습니다."
                    )

                st.error(
                    error_message
                )


        except requests.exceptions.RequestException:

            st.error(
                "FastAPI 서버에 연결할 수 없습니다. "
                "FastAPI 서버가 실행 중인지 확인해주세요."
            )


# =========================================================
# STEP 4. 추천 결과
# =========================================================

elif st.session_state.step == 4:

    show_progress(4)

    result = st.session_state.result

    safe_result_name1 = html.escape(
        result["name1"]
    )

    safe_result_name2 = html.escape(
        result["name2"]
    )


    st.markdown(
        f'<div class="result-header">'
        f'<h2>'
        f'💕 {safe_result_name1}님과 '
        f'{safe_result_name2}님의 '
        f'데이트 매칭 결과'
        f'</h2>'
        f'<p>'
        f'두 분의 취향과 우선순위를 '
        f'함께 반영해 가장 잘 맞는 '
        f'코스를 찾았어요.'
        f'</p>'
        f'</div>',
        unsafe_allow_html=True
    )


    recommended_courses = (
        result["recommended_courses"]
    )


    # -----------------------------------------------------
    # 추천 결과가 한 개인 경우
    # -----------------------------------------------------

    if len(
        recommended_courses
    ) == 1:

        render_course(
            recommended_courses[0]
        )


    # -----------------------------------------------------
    # 추천 결과가 여러 개인 경우
    # -----------------------------------------------------

    else:

        st.subheader(
            f"✨ 두 분에게 똑같이 잘 맞는 "
            f"{len(recommended_courses)}개의 "
            f"코스를 찾았어요"
        )


        tab_titles = [
            f"{index}. {course['title']}"
            for index, course in enumerate(
                recommended_courses,
                start=1
            )
        ]


        tabs = st.tabs(
            tab_titles
        )


        for tab, course in zip(
            tabs,
            recommended_courses
        ):

            with tab:

                render_course(
                    course
                )


    st.divider()


    # -----------------------------------------------------
    # 추천 계산 방식
    # 숫자 좌표는 사용자 화면에서 제외
    # -----------------------------------------------------

    with st.expander(
        "🔎 추천이 어떻게 계산되었나요?"
    ):

        st.write(
            "두 분이 선택한 **공간**, **새로움**, "
            "**활동량**과 각 기준의 **우선순위**를 "
            "함께 반영해 가장 잘 맞는 데이트 코스를 "
            "추천합니다."
        )

        st.write(
            "가장 잘 맞는 코스가 여러 개일 경우에는 "
            "두 분 모두에게 더 균형 있게 맞는 결과와 "
            "1순위 기준의 반영 정도를 추가로 비교합니다."
        )

        st.caption(
            "최종 조건까지 동일한 경우에는 "
            "여러 코스를 함께 추천합니다."
        )


    # -----------------------------------------------------
    # 준비된 27개 전체 코스
    # 좌표는 표시하지 않음
    # -----------------------------------------------------

    with st.expander(
        "📋 준비된 27개 전체 코스 보기"
    ):

        st.dataframe(
            COURSES_DF,
            use_container_width=True,
            hide_index=True
        )


    st.write("")


    # -----------------------------------------------------
    # 처음부터 다시 시작
    # -----------------------------------------------------

    if st.button(
        "↻ 처음부터 다시 하기",
        use_container_width=True
    ):

        reset_app()