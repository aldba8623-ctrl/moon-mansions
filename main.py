# moon-mansions - رصد منازل القمر - القاهرة
from datetime import datetime

MANAZIL = [
    "الشرطين", "البطين", "الثريا", "الدبران", "الهقعة",
    "الهنعة", "الذراع", "النثرة", "الطرف", "الجبهة",
    "الزبرة", "الصرفة", "العواء", "السماك", "الغفر",
    "الزبانا", "الإكليل", "القلب", "الشولة", "النعائم",
    "البلدة", "سعد الذابح", "سعد بلع", "سعد السعود",
    "سعد الأخبية", "الفرغ الأول", "الفرغ الثاني", "الرشا"
]

def get_manzil(day_of_year):
    index = day_of_year % 28
    return MANAZIL[index]

today = datetime.now()
day = today.timetuple().tm_yday
print(f"التاريخ: {today.date()}")
print(f"منزلة القمر اليوم: {get_manzil(day)}")
print("المكان: القاهرة - بدر")
