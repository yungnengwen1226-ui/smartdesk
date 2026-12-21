import matplotlib.pyplot as plt

from pathlib import Path
from data_utils import read_csv, average, count_warnings


# 設定中文字型
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
plt.rcParams["axes.unicode_minus"] = False


def main():
    """執行智慧書桌資料分析。"""

    try:
        filename = Path(__file__).with_name(
            "smartdesk_data.csv"
        )

        records = read_csv(filename)

        # 只保留實際感測資料
        records = [
            data for data in records
            if not data["simulation"]
        ]

        if len(records) == 0:
            print("沒有有效的實際感測資料")
            return

        temperatures = []
        humidities = []
        distances = []
        sitting = []

        for data in records:

            temperatures.append(data["temperature"])
            humidities.append(data["humidity"])
            distances.append(data["distance"])
            sitting.append(data["sit_seconds"])

        print("===== SmartDesk 資料分析 =====")

        print("資料筆數：", len(records))

        print("平均溫度：",
              round(average(temperatures), 2), "°C")

        print("最高溫度：", max(temperatures), "°C")
        print("最低溫度：", min(temperatures), "°C")

        print("平均濕度：",
              round(average(humidities), 2), "%")

        print("最高濕度：", max(humidities), "%")
        print("最低濕度：", min(humidities), "%")

        print("平均距離：",
              round(average(distances), 2), "cm")

        print("最長久坐時間：", max(sitting), "秒")

        print("環境警示次數：",
              count_warnings(records, "environment_warning"))

        print("久坐警示次數：",
              count_warnings(records, "sit_warning"))

        # 建立圖表
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))

        fig.suptitle("SmartDesk 智慧書桌資料分析")

        axes[0, 0].plot(temperatures, color="red")
        axes[0, 0].set_title("溫度變化")
        axes[0, 0].set_ylabel("溫度 (°C)")

        axes[0, 1].plot(humidities, color="blue")
        axes[0, 1].set_title("濕度變化")
        axes[0, 1].set_ylabel("濕度 (%)")

        axes[1, 0].plot(distances, color="green")
        axes[1, 0].set_title("距離變化")
        axes[1, 0].set_ylabel("距離 (cm)")

        axes[1, 1].plot(sitting, color="orange")
        axes[1, 1].set_title("久坐時間變化")
        axes[1, 1].set_ylabel("時間 (秒)")

        for ax in axes.flat:
            ax.set_xlabel("資料筆數")
            ax.grid(True)

        plt.tight_layout()
        plt.show()

    except FileNotFoundError:
        print("找不到 CSV 檔案")

    except Exception as e:
        print("程式發生錯誤：", e)


if __name__ == "__main__":
    main()