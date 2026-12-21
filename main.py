import network
import time
import json
import dht
import machine
import ubinascii

from machine import Pin, time_pulse_us
from umqtt.simple import MQTTClient


# ===== 1. Wi-Fi 設定 =====

WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASS = "YOUR_WIFI_PASSWORD"

# ===== MQTT 設定 =====

MQTT_BROKER = "YOUR_MQTT_BROKER"
MQTT_PORT = 1883

CLIENT_ID = b"smartdesk-" + ubinascii.hexlify(
    machine.unique_id()
)

DATA_TOPIC = b"smartdesk/demo-7f29c4/data"
CONFIG_TOPIC = b"smartdesk/demo-7f29c4/config"
STATUS_TOPIC = b"smartdesk/demo-7f29c4/status"


# ===== 3. 系統參數 =====

SIMULATION = False

# 公開伺服器只傳送模擬資料
PUBLIC_TEST = False

MIN_DISTANCE = 10
MAX_DISTANCE = 80

ENTER_TIME = 3
LEAVE_TIME = 10

PUBLISH_INTERVAL = 5000

settings = {
    "temp_limit": 30,
    "hum_limit": 70,
    "sit_limit": 20
}


# ===== 4. 硬體設定 =====

sensor = dht.DHT22(Pin(4))
led = Pin(25, Pin.OUT, value=0)

if not SIMULATION:
    trig = Pin(26, Pin.OUT, value=0)
    echo = Pin(27, Pin.IN)


# ===== 5. 初始變數 =====

present = False

enter_start = None
leave_start = None
sit_start = None

sit_seconds = 0

temperature = None
humidity = None

environment_warning = False
sit_warning = False

client = None

wlan = network.WLAN(network.STA_IF)
wlan.active(True)


# ===== 6. Wi-Fi 連線 =====

def wifi_connect():
    """嘗試連接 Wi-Fi。"""

    if not wlan.isconnected():

        wlan.connect(WIFI_SSID, WIFI_PASS)

        for i in range(20):

            if wlan.isconnected():
                break

            print("Connecting Wi-Fi...")
            time.sleep(1)

    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi 連線失敗")

    print("Wi-Fi 連線成功")


# ===== 7. MQTT 接收設定 =====

def mqtt_callback(topic, msg):
    """接收並檢查遠端設定。"""

    if topic != CONFIG_TOPIC:
        return

    try:
        data = json.loads(msg.decode())

        if not isinstance(data, dict):
            raise ValueError("設定必須為字典")

        ranges = {
            "temp_limit": (0, 50),
            "hum_limit": (0, 100),
            "sit_limit": (5, 7200)
        }

        new_settings = settings.copy()

        for key in ranges:

            if key in data:

                value = data[key]
                low, high = ranges[key]

                if type(value) not in (int, float):
                    raise ValueError("必須輸入數字")

                if not low <= value <= high:
                    raise ValueError("數值超出範圍")

                new_settings[key] = value

        settings.update(new_settings)

        print("遠端設定更新成功")
        print(settings)

    except Exception as e:
        print("設定錯誤：", e)


# ===== 8. MQTT 連線 =====

def mqtt_connect():
    """連接 MQTT 並訂閱設定主題。"""

    mqtt = MQTTClient(
        CLIENT_ID,
        MQTT_BROKER,
        port=MQTT_PORT,
        keepalive=60
    )

    mqtt.set_callback(mqtt_callback)

    mqtt.connect()
    mqtt.subscribe(CONFIG_TOPIC, qos=1)

    mqtt.publish(
        STATUS_TOPIC,
        b"online"
    )

    print("MQTT 連線成功")
    print("已訂閱：", CONFIG_TOPIC)

    return mqtt


# ===== 9. 讀取溫濕度 =====

def read_environment():
    """讀取 DHT22 溫度與濕度。"""

    sensor.measure()

    return {
        "temperature": sensor.temperature(),
        "humidity": sensor.humidity()
    }


# ===== 10. 測量距離 =====

def read_distance():
    """讀取實際或模擬距離。"""

    if SIMULATION:

        elapsed = time.ticks_diff(
            time.ticks_ms(), start_time
        ) // 1000

        # 每60秒重複一次模擬
        if elapsed % 60 < 35:
            return 40
        else:
            return 150

    trig.value(0)
    time.sleep_us(2)

    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    duration = time_pulse_us(echo, 1, 30000)

    if duration <= 0:
        return None

    return round(duration * 0.0343 / 2, 2)


# ===== 11. 環境異常判斷 =====

def check_environment(temp, hum):
    """判斷溫濕度是否超標。"""

    return (
        temp > settings["temp_limit"]
        or hum > settings["hum_limit"]
    )


# ===== 12. LED 控制 =====

def control_led(env_warning, sitting_warning):
    """根據警示狀態控制 LED。"""

    now = time.ticks_ms()

    if env_warning and sitting_warning:

        # 雙重異常：快速閃爍
        led.value((now // 250) % 2)

    elif sitting_warning:

        # 久坐：慢速閃爍
        led.value((now // 1000) % 2)

    elif env_warning:

        # 環境異常：持續亮燈
        led.value(1)

    else:

        # 正常：熄滅
        led.value(0)


# ===== 13. 初始時間設定 =====

time.sleep(2)

start_time = time.ticks_ms()

last_sensor = time.ticks_add(start_time, -5000)
last_publish = time.ticks_add(start_time, -5000)
last_reconnect = time.ticks_add(start_time, -10000)


# ===== 14. 主程式 =====

while True:

    now = time.ticks_ms()

    # ----- Wi-Fi 與 MQTT 重新連線 -----

    if client is None:

        if time.ticks_diff(now, last_reconnect) >= 10000:

            last_reconnect = now

            try:
                wifi_connect()
                client = mqtt_connect()

            except Exception as e:
                print("連線失敗：", e)
                client = None

    now = time.ticks_ms()

    # ----- 接收 MQTT 設定 -----

    if client is not None:

        try:
            client.check_msg()

        except Exception as e:
            print("MQTT 接收失敗：", e)

            try:
                client.disconnect()
            except Exception:
                pass

            client = None

    # ----- 每5秒讀取溫濕度 -----

    if time.ticks_diff(now, last_sensor) >= 5000:

        last_sensor = now

        try:
            data = read_environment()

            temperature = data["temperature"]
            humidity = data["humidity"]

        except Exception as e:
            print("感測器讀取失敗：", e)

    if temperature is not None and humidity is not None:

        environment_warning = check_environment(
            temperature, humidity
        )

    # ----- 距離偵測 -----

    distance = read_distance()

    if distance is not None:

        detected = (
            MIN_DISTANCE <= distance <= MAX_DISTANCE
        )

        # 偵測到使用者
        if detected:

            leave_start = None

            if not present:

                if enter_start is None:
                    enter_start = now

                elif time.ticks_diff(
                    now, enter_start
                ) >= ENTER_TIME * 1000:

                    present = True
                    sit_start = enter_start

        # 未偵測到使用者
        else:

            enter_start = None

            if present:

                if leave_start is None:
                    leave_start = now

                elif time.ticks_diff(
                    now, leave_start
                ) >= LEAVE_TIME * 1000:

                    present = False
                    sit_start = None
                    sit_seconds = 0

    else:

        # 無效距離不直接判定離席
        enter_start = None
        leave_start = None

    # ----- 計算久坐時間 -----

    if present and sit_start is not None:

        sit_seconds = time.ticks_diff(
            now, sit_start
        ) // 1000

    else:
        sit_seconds = 0

    sit_warning = (
        sit_seconds >= settings["sit_limit"]
    )

    # ----- 控制 LED -----

    control_led(
        environment_warning,
        sit_warning
    )

    # ----- 每5秒發布資料 -----

    if time.ticks_diff(
        now, last_publish
    ) >= PUBLISH_INTERVAL:

        last_publish = now

        result = {
            "temperature": temperature,
            "humidity": humidity,
            "distance": distance,
            "present": present,
            "sit_seconds": sit_seconds,
            "environment_warning": environment_warning,
            "sit_warning": sit_warning,
            "simulation": SIMULATION
        }

        print("本機監測資料：", result)

        # 公開 MQTT 只使用模擬資料
        if PUBLIC_TEST:

            result = {
                "temperature": 24.5,
                "humidity": 78.5,
                "distance": distance if SIMULATION else 40,
                "present": present if SIMULATION else True,
                "sit_seconds": sit_seconds if SIMULATION else 25,
                "environment_warning": check_environment(
                    24.5, 78.5
                ),
                "sit_warning": (
                    sit_seconds if SIMULATION else 25
                ) >= settings["sit_limit"],
                "simulation": True
            }

        if client is not None:

            try:
                message = json.dumps(result)

                client.publish(
                    DATA_TOPIC,
                    message.encode(),
                    retain=False,
                    qos=1
                )

                print("MQTT 發布成功")
                print(message)

            except Exception as e:
                print("MQTT 發布失敗：", e)

                try:
                    client.disconnect()
                except Exception:
                    pass

                client = None

    time.sleep_ms(100)
