from datetime import date, datetime, time, timedelta, timezone

from agent import config

_TURKEY = timezone(timedelta(hours=3))

PERIODS = ["this_month", "last_month", "last_30_days", "all"]


def _midnight(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=_TURKEY)


def period_range(period: str) -> tuple[datetime | None, datetime | None]:
    """Dönemin başlangıcını (dahil) ve bitişini (hariç) döndürür."""
    today = config.DEMO_TODAY
    tomorrow = today + timedelta(days=1)
    month_start = today.replace(day=1)
    last_month_start = (month_start - timedelta(days=1)).replace(day=1)

    if period == "this_month":
        return _midnight(month_start), _midnight(tomorrow)
    if period == "last_month":
        return _midnight(last_month_start), _midnight(month_start)
    if period == "last_30_days":
        return _midnight(tomorrow - timedelta(days=30)), _midnight(tomorrow)
    if period == "all":
        return None, None
    raise ValueError(f"Bilinmeyen dönem: {period}")

def format_date(moment: datetime) -> str:
    """Veritabanından gelen zamanı Türkiye saatiyle yazar."""
    return moment.astimezone(_TURKEY).strftime("%d.%m.%Y %H:%M")