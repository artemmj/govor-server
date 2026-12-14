import re


def normalize_phone(raw: str) -> str:
    """
    Любой формат российского номера -> '79991234567' (11 цифр, без '+').
    Бросает ValueError, если номер не похож на российский.
    """
    digits = re.sub(r"[^0-9]", "", raw)  # выкидываем всё, кроме ASCII-цифр

    if len(digits) == 11 and digits[0] in "78":
        return "7" + digits[1:]  # +7 999..., 8 999..., 89991234567 -> 7999...
    if len(digits) == 10 and digits[0] == "9":
        return "7" + digits  # 9991234567 (мобильный без префикса) -> 7999...

    raise ValueError("Некорректный номер телефона.")
