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


def test_number_beyond_results_is_reported_not_replaced_with_first():
    # 2026-11-28 팀원 제보: 결과 5곳인데 '21번 길찾기'에 1번 길찾기를 알려 줌
    from app.services.local_router import format_route, format_place_fields

    places = [{"rank": i, "name": f"카페{i}", "lat": 35.15, "lng": 129.06} for i in range(1, 6)]
    for message in ("21번 길찾기", "99번 길찾기", "0번 길찾기"):
        text, links = format_route(message, places)
        assert not links and "장소가 없어요" in text, message
    assert "21번 장소가 없어요" in format_place_fields("21번 주소 알려줘", places)
    text, links = format_route("2번 길찾기", places)
    assert links and "2번 카페2" in text


def test_busan_address_must_start_with_busan():
    from app.schemas.place import Place
    from app.services.pipeline import in_busan

    assert in_busan(Place(name="a", address="부산광역시 해운대구 우동"))
    assert in_busan(Place(name="b", address="부산 부산진구 서전로 12"))
    assert in_busan(Place(name="c", address=None))
    assert not in_busan(Place(name="d", address="경상남도 양산시 물금읍 부산대학로 49"))
