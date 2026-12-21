import csv


def read_csv(filename):
    """讀取 CSV 感測資料。"""

    records = []

    with open(filename, "r", encoding="utf-8-sig") as file:

        reader = csv.reader(file)

        for row in reader:

            if not row or row[0] == "timestamp":
                continue

            try:
                data = {
                    "time": row[0],
                    "temperature": float(row[1]),
                    "humidity": float(row[2]),
                    "distance": float(row[3]),
                    "present": row[4].lower() == "true",
                    "sit_seconds": float(row[5]),
                    "environment_warning": row[6].lower() == "true",
                    "sit_warning": row[7].lower() == "true",
                    "simulation": row[8].lower() == "true"
                }

                records.append(data)

            except (ValueError, IndexError):
                print("略過錯誤資料：", row)

    return records


def recursive_sum(values):
    """使用遞迴計算串列總和。"""

    if len(values) == 0:
        return 0

    if len(values) == 1:
        return values[0]

    mid = len(values) // 2

    return (
        recursive_sum(values[:mid])
        + recursive_sum(values[mid:])
    )


def average(values):
    """計算平均值。"""

    if len(values) == 0:
        return 0

    return recursive_sum(values) / len(values)


def count_warnings(records, key):
    """計算警示事件發生次數。"""

    count = 0
    previous = False

    for data in records:

        current = data[key]

        if current and not previous:
            count += 1

        previous = current

    return count