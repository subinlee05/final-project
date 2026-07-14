# 27개 결과의 코스와 배점 방식은 다 제가 직접 짰습니다. 코스나 배점 방식이 다양한 모습을 보여주지 못하더라도 양해 부탁드립니다.

import json

# -----------------------------------
# 1. 선택지를 숫자로 변환하는 기준
# -----------------------------------

PLACE_VALUES = {
    "실내": -1,
    "실내외 혼합": 0,
    "실외": 1
}

NOVELTY_VALUES = {
    "익숙함": -1,
    "적당히 새로움": 0,
    "이색적": 1
}

ACTIVITY_VALUES = {
    "낮은 활동량": -1,
    "보통 활동량": 0,
    "높은 활동량": 1
}


# -----------------------------------
# 2. 중요도 순위별 가중치
# -----------------------------------

RANK_WEIGHTS = {
    1: 3,
    2: 2,
    3: 1
}


# -----------------------------------
# 3. 한 사람의 선택을 좌표로 계산
# -----------------------------------

def calculate_person_vector(place, novelty, activity, priorities):

    x = PLACE_VALUES[place] * RANK_WEIGHTS[priorities["place"]]
    y = NOVELTY_VALUES[novelty] * RANK_WEIGHTS[priorities["novelty"]]
    z = ACTIVITY_VALUES[activity] * RANK_WEIGHTS[priorities["activity"]]

    return (x, y, z)


# -----------------------------------
# 4. 두 사람 좌표의 평균 계산
# -----------------------------------

def calculate_average_vector(person1_vector, person2_vector):

    return (
        (person1_vector[0] + person2_vector[0]) / 2,
        (person1_vector[1] + person2_vector[1]) / 2,
        (person1_vector[2] + person2_vector[2]) / 2
    )


# -----------------------------------
# 5. 두 좌표 사이의 거리 제곱 계산
# -----------------------------------

def calculate_distance(point1, point2):

    return (
        (point1[0] - point2[0]) ** 2
        + (point1[1] - point2[1]) ** 2
        + (point1[2] - point2[2]) ** 2
    )


# -----------------------------------
# 6. courses.json 불러오기
# -----------------------------------

def load_courses():

    with open("courses.json", "r", encoding="utf-8") as file:
        return json.load(file)


# -----------------------------------
# 7. 중요도 1순위 축 찾기
# -----------------------------------

def get_first_priority_axis(priorities):

    for axis, rank in priorities.items():

        if rank == 1:
            return axis


# -----------------------------------
# 8. 중요도 1순위 조건과의 차이 계산
# -----------------------------------

def calculate_priority_difference(
    course_vector,
    person_vector,
    first_priority_axis
):

    axis_index = {
        "place": 0,
        "novelty": 1,
        "activity": 2
    }

    index = axis_index[first_priority_axis]

    return abs(
        course_vector[index]
        - person_vector[index]
    )


# -----------------------------------
# 9. 최종 추천 함수
# -----------------------------------

def recommend_course(
    name1,
    name2,
    person1_vector,
    person2_vector,
    person1_priorities,
    person2_priorities
):

    courses = load_courses()

    # 두 사람의 평균 좌표
    average_vector = calculate_average_vector(
        person1_vector,
        person2_vector
    )

    course_results = []

    # 각 코스의 거리 정보 계산
    for course in courses:

        course_vector = (
            course["x"],
            course["y"],
            course["z"]
        )

        # 1순위 기준
        # 커플 평균점과 코스 사이의 거리
        average_distance = calculate_distance(
            average_vector,
            course_vector
        )

        # 2순위 기준
        # 각 사람과 코스 사이의 거리
        person1_distance = calculate_distance(
            person1_vector,
            course_vector
        )

        person2_distance = calculate_distance(
            person2_vector,
            course_vector
        )

        # 두 사람 중 더 멀리 떨어진 사람의 거리
        maximum_person_distance = max(
            person1_distance,
            person2_distance
        )

        # 각 사람의 중요도 1순위 축
        person1_first_priority = get_first_priority_axis(
            person1_priorities
        )

        person2_first_priority = get_first_priority_axis(
            person2_priorities
        )

        # 3순위 기준
        # 각 사람의 1순위 조건과 코스의 차이
        person1_priority_difference = calculate_priority_difference(
            course_vector,
            person1_vector,
            person1_first_priority
        )

        person2_priority_difference = calculate_priority_difference(
            course_vector,
            person2_vector,
            person2_first_priority
        )

        total_priority_difference = (
            person1_priority_difference
            + person2_priority_difference
        )

        course_results.append(
            {
                "course": course,
                "average_distance": average_distance,
                "maximum_person_distance": maximum_person_distance,
                "priority_difference": total_priority_difference
            }
        )


    # -----------------------------------
    # 동점 처리 1
    # 평균점과 가장 가까운 코스 찾기
    # -----------------------------------

    minimum_average_distance = min(
        result["average_distance"]
        for result in course_results
    )

    candidates = [
        result
        for result in course_results
        if result["average_distance"]
        == minimum_average_distance
    ]


    # -----------------------------------
    # 동점 처리 2
    # 두 사람 중 더 먼 사람의 거리가
    # 가장 작은 코스 선택
    # -----------------------------------

    if len(candidates) > 1:

        minimum_maximum_distance = min(
            result["maximum_person_distance"]
            for result in candidates
        )

        candidates = [
            result
            for result in candidates
            if result["maximum_person_distance"]
            == minimum_maximum_distance
        ]


    # -----------------------------------
    # 동점 처리 3
    # 각 사람의 중요도 1순위 조건을
    # 더 잘 반영하는 코스 선택
    # -----------------------------------

    if len(candidates) > 1:

        minimum_priority_difference = min(
            result["priority_difference"]
            for result in candidates
        )

        candidates = [
            result
            for result in candidates
            if result["priority_difference"]
            == minimum_priority_difference
        ]


    # -----------------------------------
    # 여기까지도 동점이면 공동 추천
    # -----------------------------------

    recommended_courses = [
        result["course"]
        for result in candidates
    ]


    return {
        "name1": name1,
        "name2": name2,
        "person1_vector": person1_vector,
        "person2_vector": person2_vector,
        "average_vector": average_vector,
        "recommended_courses": recommended_courses
    }


# -----------------------------------
# 10. 터미널에서 직접 테스트
# -----------------------------------

if __name__ == "__main__":

    print("데이트 코스 추천 테스트")
    print()


    # 이름 입력
    name1 = input("첫 번째 사람의 이름을 입력하세요: ")
    name2 = input("두 번째 사람의 이름을 입력하세요: ")

    print()


    # -----------------------------------
    # 첫 번째 사람 입력
    # -----------------------------------

    print(f"[{name1}님의 선택]")

    place1 = input(
        "장소를 선택하세요 "
        "(실내 / 실내외 혼합 / 실외): "
    )

    novelty1 = input(
        "새로움을 선택하세요 "
        "(익숙함 / 적당히 새로움 / 이색적): "
    )

    activity1 = input(
        "활동량을 선택하세요 "
        "(낮은 활동량 / 보통 활동량 / 높은 활동량): "
    )

    print()
    print("각 항목의 중요도 순위를 입력하세요.")
    print("1, 2, 3을 한 번씩만 사용하세요.")

    place_rank1 = int(
        input("장소 중요도 순위: ")
    )

    novelty_rank1 = int(
        input("새로움 중요도 순위: ")
    )

    activity_rank1 = int(
        input("활동량 중요도 순위: ")
    )

    person1_priorities = {
        "place": place_rank1,
        "novelty": novelty_rank1,
        "activity": activity_rank1
    }


    # -----------------------------------
    # 두 번째 사람 입력
    # -----------------------------------

    print()
    print(f"[{name2}님의 선택]")

    place2 = input(
        "장소를 선택하세요 "
        "(실내 / 실내외 혼합 / 실외): "
    )

    novelty2 = input(
        "새로움을 선택하세요 "
        "(익숙함 / 적당히 새로움 / 이색적): "
    )

    activity2 = input(
        "활동량을 선택하세요 "
        "(낮은 활동량 / 보통 활동량 / 높은 활동량): "
    )

    print()
    print("각 항목의 중요도 순위를 입력하세요.")
    print("1, 2, 3을 한 번씩만 사용하세요.")

    place_rank2 = int(
        input("장소 중요도 순위: ")
    )

    novelty_rank2 = int(
        input("새로움 중요도 순위: ")
    )

    activity_rank2 = int(
        input("활동량 중요도 순위: ")
    )

    person2_priorities = {
        "place": place_rank2,
        "novelty": novelty_rank2,
        "activity": activity_rank2
    }


    # -----------------------------------
    # 각 사람의 좌표 계산
    # -----------------------------------

    person1_vector = calculate_person_vector(
        place1,
        novelty1,
        activity1,
        person1_priorities
    )

    person2_vector = calculate_person_vector(
        place2,
        novelty2,
        activity2,
        person2_priorities
    )


    # -----------------------------------
    # 추천 결과 계산
    # -----------------------------------

    result = recommend_course(
        name1,
        name2,
        person1_vector,
        person2_vector,
        person1_priorities,
        person2_priorities
    )


    # -----------------------------------
    # 결과 출력
    # -----------------------------------

    print()
    print("=" * 50)
    print(
        f"{result['name1']}님과 "
        f"{result['name2']}님에게 추천하는 데이트"
    )
    print("=" * 50)


    for index, course in enumerate(
        result["recommended_courses"],
        start=1
    ):

        print()

        if len(result["recommended_courses"]) > 1:
            print(f"[공동 추천 {index}]")

        print("데이트 이름:", course["title"])
        print("코스:", course["course"])
        print("설명:", course["description"])
        print("팁:", course["tip"])
