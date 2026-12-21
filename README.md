# SmartDesk 智慧書桌環境監測與自動久坐提醒系統

## 一、專題介紹

本專題使用 ESP32 結合物聯網技術，實現書桌環境監測、座位偵測及自動久坐提醒功能，並透過 MQTT 將感測資料傳送至 Node-RED Dashboard，讓使用者即時查看環境與座位狀態。

## 二、系統功能

- DHT22 溫濕度監測
- HC-SR04 超音波距離偵測
- 座位使用狀態判斷
- 自動久坐計時與提醒
- LED 異常警示控制
- MQTT 雙向資料傳輸
- Node-RED 即時監控儀表板
- 遠端調整警示門檻
- CSV 歷史資料儲存
- Python 資料統計與視覺化分析

## 三、使用技術

- ESP32
- MicroPython
- Python
- MQTT
- Node-RED Dashboard 2.0
- Matplotlib
- CSV
- Git / GitHub
- uv

## 四、專案檔案說明

| 檔案 | 功能 |
|---|---|
| main.py | ESP32 感測器控制與 MQTT 通訊 |
| data_utils.py | CSV 資料讀取與處理 |
| analysis.py | 資料統計與圖表繪製 |
| node_red_flow.json | Node-RED 監控流程 |
| pyproject.toml | Python 專案環境設定 |
| uv.lock | 套件版本管理 |
| .gitignore | 排除私人資料與虛擬環境 |

## 五、系統執行方式

1. 在 ESP32 安裝 MicroPython 與所需 MQTT 模組。
2. 設定 Wi-Fi 與私人 MQTT 伺服器。
3. 使用 Thonny 執行 main.py。
4. 將 node_red_flow.json 匯入 Node-RED，重新設定 MQTT 連線與 CSV 儲存路徑。
5. 開啟 Dashboard 查看即時監測資料。
6. 將實際感測資料儲存為 smartdesk_data.csv。
7. 使用 uv sync 安裝資料分析所需套件。
8. 執行 uv run analysis.py 進行資料分析。

## 六、專題成果

本系統整合硬體感測、網路通訊、遠端監控及資料分析，讓使用者能夠掌握書桌環境與久坐狀態，並透過警示功能建立良好的使用習慣。

## 七、隱私與安全

本專案不公開私人 Wi-Fi 密碼、MQTT 帳密及個人實際感測紀錄。使用者須自行設定連線資訊。