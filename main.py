from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from recommend import (
    calculate_person_vector,
    recommend_course
)


# -----------------------------------
# 1. FastAPI 앱 생성
# -----------------------------------

app = FastAPI(
    title="데이트 코스 추천 API",
    description="두 사람의 취향과 중요도를 바탕으로 데이트 코스를 추천합니다.",
    version="1.0.0"
)


# -----------------------------------
# 2. 중요도 데이터 형식
# -----------------------------------

class Priorities(BaseModel):
    place: int
    novelty: int
    activity: int


# -----------------------------------
# 3. 한 사람의 입력 데이터 형식
# -----------------------------------

class PersonInput(BaseModel):
    name: str

    place: Literal[
        "실내",
        "실내외 혼합",
        "실외"
    ]

    novelty: Literal[
        "익숙함",
        "적당히 새로움",
        "이색적"
    ]

    activity: Literal[
        "낮은 활동량",
        "보통 활동량",
        "높은 활동량"
    ]

    priorities: Priorities


# -----------------------------------
# 4. 두 사람의 요청 데이터 형식
# -----------------------------------

class RecommendRequest(BaseModel):
    person1: PersonInput
    person2: PersonInput


# -----------------------------------
# 5. 기본 주소
# -----------------------------------

@app.get("/")
def root():
    return {
        "message": "데이트 코스 추천 API가 실행 중입니다."
    }


# -----------------------------------
# 6. 중요도 순위 검사
# -----------------------------------

def validate_priorities(priorities: Priorities):

    ranks = [
        priorities.place,
        priorities.novelty,
        priorities.activity
    ]

    if sorted(ranks) != [1, 2, 3]:
        raise HTTPException(
            status_code=400,
            detail="중요도 순위는 1, 2, 3을 한 번씩만 사용해야 합니다."
        )


# -----------------------------------
# 7. 데이트 코스 추천 API
# -----------------------------------

@app.post("/recommend")
def recommend(request: RecommendRequest):

    # 중요도 입력값 검사
    validate_priorities(request.person1.priorities)
    validate_priorities(request.person2.priorities)


    # 첫 번째 사람의 중요도
    person1_priorities = {
        "place": request.person1.priorities.place,
        "novelty": request.person1.priorities.novelty,
        "activity": request.person1.priorities.activity
    }


    # 두 번째 사람의 중요도
    person2_priorities = {
        "place": request.person2.priorities.place,
        "novelty": request.person2.priorities.novelty,
        "activity": request.person2.priorities.activity
    }


    # 첫 번째 사람 좌표 계산
    person1_vector = calculate_person_vector(
        request.person1.place,
        request.person1.novelty,
        request.person1.activity,
        person1_priorities
    )


    # 두 번째 사람 좌표 계산
    person2_vector = calculate_person_vector(
        request.person2.place,
        request.person2.novelty,
        request.person2.activity,
        person2_priorities
    )


    # 최종 추천 계산
    result = recommend_course(
        request.person1.name,
        request.person2.name,
        person1_vector,
        person2_vector,
        person1_priorities,
        person2_priorities
    )


    return result