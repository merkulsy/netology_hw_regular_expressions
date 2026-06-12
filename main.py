import re
import csv
from pprint import pprint

def normalize_name_parts(lastname, firstname, surname):
    """Объединяет первые три поля в нормализованные Фамилию, Имя, Отчество."""
    parts = [p for p in (lastname, firstname, surname) if p]
    if not parts:
        return ("", "", "")
    full_name = " ".join(parts)
    name_list = full_name.split()
    last = name_list[0] if len(name_list) > 0 else ""
    first = name_list[1] if len(name_list) > 1 else ""
    sur = name_list[2] if len(name_list) > 2 else ""
    return (last, first, sur)

def format_phone(phone_str):
    """Приводит телефон к формату +7(999)999-99-99 или +7(999)999-99-99 доб.9999."""
    if not phone_str:
        return ""
    # Исправленное регулярное выражение: между кодом и номером разрешены дефис или пробел
    pattern = r"(\+7|8)?\s*\(?(\d{3})\)?[-\s]*(\d{3})[-\s]?(\d{2})[-\s]?(\d{2})(?:\s*\(?(?:доб|доб\.|доп\.?)?\s*(\d+)\)?)?"
    match = re.search(pattern, phone_str)
    if match:
        country = match.group(1) if match.group(1) else "+7"
        if country == "8":
            country = "+7"
        code = match.group(2)      # 3 цифры кода
        first_part = match.group(3) # 3 цифры номера
        second_part = match.group(4) # 2 цифры
        third_part = match.group(5)  # 2 цифры
        ext = match.group(6) if match.group(6) else ""
        formatted = f"{country}({code}){first_part}-{second_part}-{third_part}"
        if ext:
            formatted += f" доб.{ext}"
        return formatted
    return phone_str  # если не удалось распознать, возвращаем как есть

def merge_records(records):
    """Объединяет записи с одинаковыми фамилией и именем."""
    merged = {}
    for rec in records:
        key = (rec[0], rec[1])  # фамилия, имя
        if key not in merged:
            merged[key] = rec[:]
        else:
            existing = merged[key]
            for i in range(len(rec)):
                if rec[i] and not existing[i]:
                    existing[i] = rec[i]
    return list(merged.values())

def main():
    # Чтение исходного CSV
    with open("phonebook_raw.csv", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=",")
        raw_data = list(reader)

    if not raw_data:
        print("Файл пуст")
        return

    header = raw_data[0]
    contacts = raw_data[1:]

    # 1. Нормализация ФИО
    for row in contacts:
        last, first, sur = normalize_name_parts(row[0], row[1], row[2])
        row[0], row[1], row[2] = last, first, sur

    # 2. Форматирование телефонов
    for row in contacts:
        row[5] = format_phone(row[5])

    # 3. Объединение дубликатов
    merged_contacts = merge_records(contacts)

    # Итог с заголовком
    result = [header] + merged_contacts
    # for element in result:
    #     print(element)

    # Запись результата
    with open("phonebook.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",")
        writer.writerows(result)

    print("Обработка завершена. Результат сохранён в phonebook.csv")


if __name__ == "__main__":
    main()