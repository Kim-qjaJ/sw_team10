"""그냥 '카페'를 물을 때 방탈출·룸카페 같은 테마카페를 빼는지 (2026-11-26 검토 반영)."""

from app.schemas.intent import PlaceRequest
from app.schemas.place import Place
from app.services.hard_filter import HardFilter


def cafe(name, path):
    return Place(id=name, name=name, category="cafe", latitude=35.16, longitude=129.16,
                 sources=["kakao"], source_categories={"kakao": path})


PLACES = [
    cafe("블랙업커피 해운대점", "음식점 > 카페 > 커피전문점"),
    cafe("브레이크아웃이스케이프 해운대본점", "음식점 > 카페 > 테마카페"),
    cafe("오티티프라이빗 해운대점", "음식점 > 카페 > 테마카페 > 오티티프라이빗"),
    cafe("레드버튼 해운대점", "음식점 > 카페 > 테마카페 > 보드카페"),
    cafe("고양이다락방", "음식점 > 카페 > 테마카페 > 고양이카페"),
    cafe("키즈벨리 해운대점", "음식점 > 카페 > 테마카페 > 키즈카페"),
]


def names(query):
    return [p.name for p in HardFilter().apply(PlaceRequest(query=query, category="cafe"), PLACES)]


def test_plain_cafe_request_drops_activity_theme_cafes():
    kept = names("카페")
    assert "블랙업커피 해운대점" in kept
    assert not {"브레이크아웃이스케이프 해운대본점", "오티티프라이빗 해운대점", "레드버튼 해운대점"} & set(kept)
    # 음료를 마시는 테마카페(고양이·키즈)는 남긴다.
    assert {"고양이다락방", "키즈벨리 해운대점"} <= set(kept)


def test_asking_for_the_theme_keeps_it():
    assert "레드버튼 해운대점" in names("보드게임 카페")
    assert "브레이크아웃이스케이프 해운대본점" in names("방탈출 카페")


def test_past_weekday_is_not_read_as_this_week():
    from datetime import date

    from app.chat.conversation import weather_day

    today = date(2026, 11, 25)  # 수요일
    for message, label in [("지난 금요일 해운대 날씨", "지난 금요일, 11월 20일"), ("지난주 금요일 날씨", "지난주 금요일, 11월 20일"),
                           ("저번 주 토요일 날씨", "저번 주 토요일, 11월 21일"), ("지난 월요일 날씨", "지난 월요일, 11월 23일"),
                           ("저번 주말 날씨", "저번 주말"), ("지난달 날씨", "지난 달")]:
        reply = weather_day(message, today)
        assert isinstance(reply, str) and f"지난 날짜({label})" in reply, (message, reply)
    # 앞으로 올 요일은 예전처럼 예보로 답한다.
    assert weather_day("금요일 날씨", today) == ("금요일", date(2026, 11, 27))
    assert weather_day("다음 주 금요일 날씨", today) == ("다음 주 금요일", date(2026, 12, 4))
