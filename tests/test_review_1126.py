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
