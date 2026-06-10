from zoneinfo import ZoneInfo

from django.conf import settings


def test_time_zone_is_available_in_slim_container():
    assert settings.TIME_ZONE == "America/Argentina/Buenos_Aires"
    ZoneInfo(settings.TIME_ZONE)
