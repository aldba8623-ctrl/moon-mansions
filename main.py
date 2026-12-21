from datetime import datetime, timezone
import math

MANSIONS_28 = [
    {"num": 1, "name": "الشرطان", "lon": 38.0},
    {"num": 2, "name": "البطين", "lon": 48.9},
    {"num": 3, "name": "الثريا", "lon": 60.1},
    {"num": 4, "name": "الدبران", "lon": 70.2},
    {"num": 5, "name": "الهقعة", "lon": 84.1},
    {"num": 6, "name": "الهنعة", "lon": 99.5},
    {"num": 7, "name": "الذراع", "lon": 116.2},
    {"num": 8, "name": "النثرة", "lon": 127.7},
    {"num": 9, "name": "الطرف", "lon": 136.5},
    {"num": 10, "name": "الجبهة", "lon": 147.9},
    {"num": 11, "name": "الزبرة", "lon": 161.7},
    {"num": 12, "name": "الصرفة", "lon": 172.0},
    {"num": 13, "name": "العواء", "lon": 177.5},
    {"num": 14, "name": "السماك", "lon": 204.2},
    {"num": 15, "name": "الغفر", "lon": 214.2},
    {"num": 16, "name": "الزباني", "lon": 225.5},
    {"num": 17, "name": "الإكليل", "lon": 243.6},
    {"num": 18, "name": "القلب", "lon": 250.1},
    {"num": 19, "name": "الشولة", "lon": 265.0},
    {"num": 20, "name": "النعائم", "lon": 271.6},
    {"num": 21, "name": "البلدة", "lon": 286.6},
    {"num": 22, "name": "سعد الذابح", "lon": 304.1},
    {"num": 23, "name": "سعد بلع", "lon": 316.8},
    {"num": 24, "name": "سعد السعود", "lon": 323.8},
    {"num": 25, "name": "سعد الأخبية", "lon": 337.1},
    {"num": 26, "name": "الفرغ المقدم", "lon": 353.9},
    {"num": 27, "name": "الفرغ المؤخر", "lon": 9.5},
    {"num": 28, "name": "بطن الحوت", "lon": 30.8},
]


def norm_deg(deg: float) -> float:
    return deg % 360.0


def angular_diff(a: float, b: float) -> float:
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def julian_day_utc(dt_utc: datetime) -> float:
    year = dt_utc.year
    month = dt_utc.month
    day = (
        dt_utc.day
        + (
            dt_utc.hour
            + dt_utc.minute / 60.0
            + (dt_utc.second + dt_utc.microsecond / 1e6) / 3600.0
        )
        / 24.0
    )
    if month <= 2:
        year -= 1
        month += 12
    a = year // 100
    b = 2 - a + (a // 4)
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5


def local_sidereal_time_deg(dt_utc: datetime, lon_deg: float) -> float:
    """الزمن النجمي المحلي بالدرجات (تقريب Meeus)."""
    jd = julian_day_utc(dt_utc)
    t = (jd - 2451545.0) / 36525.0
    gmst = (
        280.46061837
        + 360.98564736629 * (jd - 2451545.0)
        + 0.000387933 * (t ** 2)
        - (t ** 3) / 38710000.0
    )
    return norm_deg(gmst + lon_deg)


def true_ascendant_deg(
    dt_utc: datetime,
    lat_deg: float,
    lon_deg: float,
    obliquity_deg: float = 23.439,
) -> float:
    """حساب الطالع الحقيقي (Ascendant) من الزمن النجمي المحلي وخط العرض والميل المحوري."""
    lst_rad = math.radians(local_sidereal_time_deg(dt_utc, lon_deg))
    lat_rad = math.radians(lat_deg)
    eps_rad = math.radians(obliquity_deg)

    num = -math.cos(lst_rad)
    den = math.sin(lst_rad) * math.cos(eps_rad) + math.tan(lat_rad) * math.sin(eps_rad)
    asc = math.degrees(math.atan2(num, den))
    return norm_deg(asc)


def nearest_mansion_to_lon(
    lon_deg: float,
    mansions: list[dict] = MANSIONS_28,
) -> tuple[dict, float]:
    best = min(mansions, key=lambda m: angular_diff(m["lon"], lon_deg))
    return best, round(angular_diff(best["lon"], lon_deg), 2)


def get_manzil(day_of_year: int) -> str:
    """توافق خلفي مع الاستدعاء القديم حسب ترتيب اليوم."""
    return MANSIONS_28[day_of_year % len(MANSIONS_28)]["name"]


def build_unified_report(
    dt_utc: datetime,
    lat_deg: float,
    lon_deg: float,
    sun_lon: float,
    moon_lon: float,
    mansions: list[dict] = MANSIONS_28,
    burn_threshold: float = 12.0,
    naw_threshold: float = 15.0,
) -> dict:
    asc_lon = true_ascendant_deg(dt_utc, lat_deg, lon_deg)
    asc_mansion, asc_diff = nearest_mansion_to_lon(asc_lon, mansions)

    opp_sun_lon = norm_deg(sun_lon + 180.0)
    moon_mansion, _ = nearest_mansion_to_lon(moon_lon, mansions)

    rows = []
    burned = []
    naws = []

    for m in mansions:
        d_sun = round(angular_diff(m["lon"], sun_lon), 2)
        d_moon = round(angular_diff(m["lon"], moon_lon), 2)
        d_opp = round(angular_diff(m["lon"], opp_sun_lon), 2)
        d_asc = round(angular_diff(m["lon"], asc_lon), 2)

        tags = []
        if d_sun <= burn_threshold:
            tags.append("محترق")
            burned.append((m["name"], d_sun))
        if d_opp <= naw_threshold:
            tags.append("نوء")
            naws.append((m["name"], d_opp))
        if m["name"] == moon_mansion["name"]:
            tags.append("قمر")
        if m["name"] == asc_mansion["name"]:
            tags.append("طالع")

        rows.append({
            "num": m["num"],
            "name": m["name"],
            "lon": m["lon"],
            "d_sun": d_sun,
            "d_moon": d_moon,
            "d_opp": d_opp,
            "d_asc": d_asc,
            "tags": tags,
        })

    burned.sort(key=lambda x: x[1])
    naws.sort(key=lambda x: x[1])
    moon_top3 = sorted(rows, key=lambda r: r["d_moon"])[:3]
    sun_closest_mansion, sun_closest_diff = nearest_mansion_to_lon(sun_lon, mansions)

    return {
        "summary": {
            "asc_lon": round(asc_lon, 2),
            "asc_mansion": asc_mansion["name"],
            "asc_diff": asc_diff,
            "sun_closest": (sun_closest_mansion["name"], sun_closest_diff),
            "burned_all": burned,
            "naw_closest": naws[0] if naws else None,
            "naws_all": naws,
            "moon_top3": [(r["name"], r["d_moon"]) for r in moon_top3],
        },
        "rows": rows,
    }


if __name__ == "__main__":
    # 2026-12-21 19:52:13 بتوقيت القاهرة (+02:00) => 17:52:13 UTC
    dt_utc = datetime(2026, 12, 21, 17, 52, 13, tzinfo=timezone.utc)
    report = build_unified_report(
        dt_utc=dt_utc,
        lat_deg=30.0444,
        lon_deg=31.2357,
        sun_lon=269.88,
        moon_lon=57.52,
    )

    s = report["summary"]
    print(f"الطالع الحقيقي: {s['asc_mansion']} ({s['asc_lon']}°, فرق {s['asc_diff']}°)")
    print(f"أقرب منزلة للشمس: {s['sun_closest'][0]} (فرق {s['sun_closest'][1]}°)")
    print(f"المحترق (حسب العتبة): {s['burned_all']}")
    print(f"النوء (مقابل الشمس): {s['naw_closest']}")
    print(f"أقرب 3 منازل للقمر: {s['moon_top3']}")
    print("-" * 60)
    for r in report["rows"]:
        tags_str = " / ".join(r["tags"]) if r["tags"] else "-"
        print(
            f"{r['num']:02d} {r['name']:<12} {r['lon']:5.1f}° | "
            f"شمس:{r['d_sun']:5.1f}° قمر:{r['d_moon']:5.1f}° نوء:{r['d_opp']:5.1f}° | {tags_str}"
        )
