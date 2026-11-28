"""지난 날 날씨와 글로 쓴 기준 장소의 반경 표시 (2026-11-25 검토 반영)."""

from datetime import date
from unittest.mock import patch

from app.chat.conversation import weather_day
from app.schemas.location import LocationReference
from app.services.location_resolver import LocationResolver

TODAY = date(2026, 11, 25)  # 수요일


def test_yesterday_and_recent_past_are_not_answered_with_current_weather():
    for message, label in [("어제 해운대 날씨", "어제, 11월 24일"), ("그저께 날씨", "그저께, 11월 23일"),
                           ("엊그제 날씨 어땠어", "엊그제, 11월 23일"), ("3일 전 날씨", "3일 전, 11월 22일"),
                           ("지난주 날씨", "지난 주"), ("지난 주말 날씨", "지난 주말")]:
        reply = weather_day(message, TODAY)
        assert isinstance(reply, str) and f"지난 날짜({label})" in reply, (message, reply)


def test_recent_past_date_is_past_not_next_year():
    reply = weather_day("11월 20일 해운대 날씨", TODAY)
    assert isinstance(reply, str) and "지난 날짜(11월 20일 금요일)" in reply
    reply = weather_day("20일 날씨", TODAY)
    assert isinstance(reply, str) and "11월 20일" in reply


def test_far_past_date_still_means_next_year_or_next_month():
    assert weather_day("1월 3일 날씨", date(2026, 12, 28)) == ("1월 3일", date(2027, 1, 3))
    assert weather_day("3일 날씨", TODAY) == ("12월 3일", date(2026, 12, 3))
    assert weather_day("11월 27일 날씨", TODAY) == ("11월 27일", date(2026, 11, 27))


def test_n_days_ago_is_not_read_as_a_date():
    assert "지난 날짜" in weather_day("2일 전에 비 왔어?", TODAY)
    assert weather_day("2일 뒤 날씨", TODAY) == ("2일 뒤", date(2026, 11, 27))


def test_nearby_with_written_anchor_reports_the_radius_used():
    from fastapi.testclient import TestClient

    from app import main

    seomyeon = LocationReference(mode="specific_place", resolved_name="서면역", latitude=35.1578, longitude=129.0597, source="kakao")

    async def lookup(self, text, required_district=None):
        return seomyeon if text == "서면역" else LocationReference(mode="not_found", original_text=text)

    with patch.object(main.settings, "use_mock_places", True), \
            patch.object(main.settings, "supabase_url", None), \
            patch.object(LocationResolver, "_kakao_lookup", lookup):
        with TestClient(main.app) as client:
            body = client.post("/api/v1/recommend", json={"message": "서면역 근처 카페", "session_id": "t-r1125",
                                                          "mode": "nearby"}).json()
    assert body["context"]["anchor"]
    assert body["radius_m"] in (1500, 3000, 5000)
