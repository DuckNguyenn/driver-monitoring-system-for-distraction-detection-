# Lệnh chạy đồ án DA2

**Bản dùng ngày 04/12/2026 · V2 Pose · ONNX Runtime trên CPU của Radxa ROCK 4D.** Cắm camera USB DV20 và ESP32 vào **Radxa**. Laptop dùng để nhập lệnh qua SSH. Laptop hoặc iPhone mở dashboard qua LAN hoặc Tailscale. Chương trình lấy hình trực tiếp từ camera.

| Bạn muốn làm gì? | Xem mục |
|---|---|
| Chạy toàn bộ hệ thống để trình diễn | 1 |
| Cài lần đầu, chép hoặc cập nhật đúng gói V2 | 2 |
| Chạy 90 giây để lấy log Chương 5, hoặc chạy khi chỉ có camera | 3 |
| Kiểm tra camera, cổng serial, còi hoặc nạp ESP-IDF | 4 |
| Xem khác Wi-Fi và lấy log về laptop | 5 |
| Chạy AI trực tiếp trên laptop thay cho Radxa | 6 |
| Kiểm từng model, thu mẫu, phát lại, đóng gói và kiểm thử phần mềm | 7 |

## 1. Chạy hằng ngày trên Radxa

**PowerShell trên laptop.** Kiểm tra địa chỉ hiện tại. Trong các phiên trước, Radxa có IP Tailscale `100.68.219.111`. Thay địa chỉ nếu `tailscale status` hiển thị khác. Khi terminal đã hiện `root@radxa-rock-4d`, tiếp tục ở khối Bash bên dưới.

```powershell
tailscale status
ssh root@100.68.219.111
```

**Bash trong SSH trên Radxa.** Chạy khối này mỗi lần mở một phiên SSH mới. Ưu tiên môi trường đã cài trong bản V2, sau đó dùng môi trường chung của DA2 nếu có.

```bash
cd /root/DA2/releases/v2-pose
py=/root/DA2/.venv/bin/python
if [ -x "$PWD/.venv/bin/python" ]; then py="$PWD/.venv/bin/python"; fi
cfg="$PWD/configs/driver_monitor.yaml"
cam=/dev/video0
esp=/dev/ttyUSB0
"$py" --version
v4l2-ctl --list-devices
"$py" -m serial.tools.list_ports -v
```

Chọn **node capture DV20** và **cổng ESP32** theo danh sách thực tế, rồi sửa `cam` hoặc `esp` nếu cần. Nếu thư mục hoặc Python chưa tồn tại, làm mục 2. Nếu chưa thấy ESP32, có thể chạy riêng camera theo mục 3.

**Cũng trong SSH**, chạy AI, còi và dashboard. Bản trình diễn chạy liên tục tới khi nhấn `Ctrl+C`.

```bash
mkdir -p /root/DA2/logs
"$py" -m driver_monitor serve --config "$cfg" --source "$cam" --backend onnx \
  --esp32-port "$esp" --host 0.0.0.0 --port 8765 --log-dir /root/DA2/logs
```

**Mở dashboard** trên laptop hoặc Safari ở `http://100.68.219.111:8765` nếu Radxa vẫn dùng IP này. Khi cùng LAN, dùng `http://IPv4-LAN-của-Radxa:8765`. Nhập mã kết nối hiện trong terminal `serve`. Lệnh trên cho phép truy cập qua cả LAN và Tailscale. Nếu chỉ muốn phục vụ qua Tailscale, thay `--host 0.0.0.0` bằng `--host "$(tailscale ip -4)"`. Giữ cửa sổ SSH mở khi chạy. Mỗi camera/ESP32 chỉ do một phiên `run` hoặc `serve` sử dụng tại một thời điểm.

## 2. Thiết lập Radxa lần đầu hoặc cập nhật gói V2

**Trên console Radxa sau khi cài OS**, vào mạng rồi bật SSH. Nếu cần IP LAN để kết nối lần đầu, dùng địa chỉ của `wlan0` hoặc cổng Ethernet đang kết nối.

```bash
ip -br -4 addr
ip route
apt update
apt install -y openssh-server unzip python3-venv v4l-utils usbutils libgl1
systemctl enable --now ssh
systemctl is-active ssh
mkdir -p /root/DA2
```

**PowerShell trên laptop.** Nhập IPv4 có thể SSH tới, LAN hoặc Tailscale. Đối chiếu mã SHA-256 của file trước và sau khi truyền.

```powershell
cd 'C:\Users\P1 Gen 5\Downloads\DA2'
$radxa = Read-Host 'IPv4 cua Radxa'
Get-FileHash .\dist\DA2-radxa-v2-pose.zip -Algorithm SHA256
scp .\dist\DA2-radxa-v2-pose.zip "root@${radxa}:/root/DA2/"
ssh "root@$radxa"
```

**Bash trên Radxa.** Gói V2 đã kiểm tra có SHA-256 `0dfec0ac4fd1903262ba93f2566aa9d0d25aac2453f54c12dcb96fca8e917cee`. Nếu tự build một ZIP mới, đối chiếu với hash mới trên laptop.

```bash
cd /root/DA2
sha256sum DA2-radxa-v2-pose.zip
mkdir -p releases/v2-pose
unzip -qo DA2-radxa-v2-pose.zip -d releases/v2-pose
cd releases/v2-pose
cat BUNDLE_STATUS.json
```

Gói đúng có `source_config` là `configs/camera_pc_eye_yawn_win104001_v2_pose.yaml` và `backend` là `onnx`. Trong ZIP, cấu hình thực thi mang tên `configs/driver_monitor.yaml`. Lệnh giải nén cập nhật các file cùng tên trong thư mục release.

**Bash trên Radxa.** Cài môi trường trong release nếu chưa có môi trường dùng được. Script setup kiểm tra RK3576 và Python 3.10–3.12. Nếu đang tái sử dụng môi trường chung, chọn nó bằng đoạn sau.

```bash
cd /root/DA2/releases/v2-pose
if [ -x "$PWD/.venv/bin/python" ]; then
  py="$PWD/.venv/bin/python"
elif [ -x /root/DA2/.venv/bin/python ]; then
  py=/root/DA2/.venv/bin/python
else
  bash scripts/setup_radxa.sh onnx
  py="$PWD/.venv/bin/python"
fi
"$py" -m pip install -r requirements/dashboard.txt
"$py" -m driver_monitor preflight --config configs/driver_monitor.yaml --backend onnx --output /root/DA2/reports/preflight-v2.json
cat /root/DA2/reports/preflight-v2.json
```

Kiểm tra ba dòng checksum cho `yunet`, `eye` và `yawn` trong kết quả preflight. Khi đã sẵn sàng, chạy mục 1.

## 3. Các chế độ camera và kiểm thử 90 giây

**Bash trên Radxa**, sau khi đã đặt `py`, `cfg`, `cam` và `esp` ở mục 1. Chọn **một** lệnh tương ứng với bài thử. Thay `01-camera-sang` bằng `02-thieu-sang` hoặc `03-nguoc-sang` cho từng điều kiện.

```bash
out="/root/DA2/reports/kiem_thu_da2/$(date +%Y%m%d_%H%M%S)/01-camera-sang"
mkdir -p "$out"
echo "$out"
```

**Có web, camera và còi trong 90 giây**

```bash
"$py" -m driver_monitor serve --config "$cfg" --source "$cam" --backend onnx \
  --esp32-port "$esp" --host 0.0.0.0 --port 8765 --duration 90 --log-dir "$out"
```

**Có web và camera khi ESP32 chưa cắm**

```bash
"$py" -m driver_monitor serve --config "$cfg" --source "$cam" --backend onnx \
  --host 0.0.0.0 --port 8765 --log-dir "$out"
```

**Chỉ chạy AI và ghi log, tự kết thúc sau 90 giây**

```bash
"$py" -m driver_monitor run --config "$cfg" --source "$cam" --backend onnx \
  --headless --duration 90 --log-dir "$out"
ls -lh "$out"
```

Với `serve --duration 90`, phần nhận diện kết thúc sau 90 giây. Nếu web vẫn phục vụ lịch sử, nhấn `Ctrl+C` trước khi chạy phiên kế tiếp. Các phiên này ghi log nhận diện. Để ghi cả video gốc phục vụ gán nhãn, dùng công cụ thu riêng ở mục 7.

## 4. Kiểm tra thiết bị và nạp ESP32

**Bash trên Radxa.** Dùng khi cần xác định camera nào phát hình, hoặc ESP32 đã xuất hiện trên USB chưa.

```bash
lsusb
v4l2-ctl --list-devices
v4l2-ctl -d /dev/video0 --list-formats-ext
v4l2-ctl -d /dev/video0 --stream-mmap --stream-count=30 --stream-to=/dev/null
ls -l /dev/serial/by-id/ 2>/dev/null
find /dev -maxdepth 1 \( -name 'ttyUSB*' -o -name 'ttyACM*' \)
"$py" -m serial.tools.list_ports -v
```

Chạy phép đọc 30 khung sau khi dừng `serve`. Nếu `/dev/serial/by-id` chưa có, dùng cổng thực tế từ `list_ports`. Nếu cả `lsusb` và `list_ports` đều chưa thấy bo, kiểm tra cáp USB truyền dữ liệu, rồi rút/cắm lại. Dừng chương trình đang giữ cổng trước khi thử còi.

```bash
cd /root/DA2/releases/v2-pose
"$py" tools/test_esp32.py --port "$esp"
```

**PowerShell trên laptop**, khi ESP32 cắm vào laptop. Quan sát cả ACK trong terminal và việc còi bật/tắt.

```powershell
cd 'C:\Users\P1 Gen 5\Downloads\DA2'
.\.venv\Scripts\python.exe -m serial.tools.list_ports -v
.\.venv\Scripts\python.exe tools\test_esp32.py --port COM5 --hold-seconds 2
```

**ESP-IDF Terminal trên Windows**, chỉ dùng khi cần build hoặc nạp lại firmware. `COM5` là cổng đã dùng trước đây. Đóng chương trình Python hoặc serial monitor đang giữ cổng.

```powershell
cd 'C:\Users\P1 Gen 5\Downloads\DA2\esp32_buzzer_idf'
idf.py build
idf.py -p COM5 flash
idf.py -p COM5 monitor
```

Target của project là `esp32`. Với thư mục build mới cần đặt lại target, dùng `idf.py set-target esp32` trước khi build. Thoát monitor bằng **Ctrl+]** rồi mới mở cổng từ Python.

## 5. Tailscale, truy cập web và lấy log

**Bash trên Radxa**, với Tailscale đã cài. Khi bo chưa đăng nhập, chạy `tailscale up` và hoàn tất bước xác thực riêng trên thiết bị của bạn.

```bash
systemctl enable --now tailscaled
tailscale status
tailscale ip -4
hostname -I
ss -ltn | grep ':8765'
```

**PowerShell trên laptop.** Các lệnh dưới kiểm tra kết nối tới bo và mở dashboard. Trên iPhone, bật Tailscale cùng tài khoản/tailnet, chuyển sang 4G/5G khi thử khác Wi-Fi rồi nhập cùng URL vào Safari. Nếu `Test-NetConnection` cho `TcpTestSucceeded: False`, kiểm tra `serve` còn chạy và đang lắng nghe trên địa chỉ LAN/Tailscale.

```powershell
$radxa = Read-Host 'IPv4 Tailscale cua Radxa'
tailscale ping $radxa
Test-NetConnection $radxa -Port 8765
Start-Process "http://${radxa}:8765"
```

**Bash trên Radxa** để tìm phiên mới nhất và đọc tóm tắt.

```bash
find /root/DA2/reports/kiem_thu_da2 /root/DA2/logs -type f -name '*.summary.json' -printf '%T@ %p\n' 2>/dev/null | sort -nr | head -5
```

**PowerShell trên laptop** để lấy riêng một phiên kiểm thử. Nhập đường dẫn thư mục đã in ở mục 3, ví dụ thư mục kết thúc bằng `/01-camera-sang`.

```powershell
$radxa = Read-Host 'IPv4 cua Radxa'
$remoteDir = Read-Host 'Thu muc log cua phien tren Radxa'
$dest = Join-Path "$env:USERPROFILE\Downloads\DA2\reports\radxa_import" (Get-Date -Format 'yyyyMMdd_HHmmss')
New-Item -ItemType Directory -Force $dest | Out-Null
scp -r "root@${radxa}:$remoteDir/." "$dest"
Get-ChildItem -LiteralPath $dest
```

## 6. Chạy trực tiếp trên laptop Windows

Cắm DV20 vào laptop. Chạy phần chuẩn bị trong **PowerShell**. Nếu máy đã có `.venv` thì dùng ngay. Với máy Windows mới, tạo bằng `py -3.12 -m venv .venv` tại gốc DA2, sau đó cài `requirements-host.txt` và `requirements-dashboard.lock.txt` bằng `.\.venv\Scripts\python.exe -m pip install -r TÊN_FILE`. Máy cần có thư mục model V2 tương ứng với cấu hình.

```powershell
cd 'C:\Users\P1 Gen 5\Downloads\DA2'
$py = '.\.venv\Scripts\python.exe'
$cfg = 'configs/camera_pc_eye_yawn_win104001_v2_pose.yaml'
& $py tools/probe_camera.py --indexes 0 1 2 3
& $py -m serial.tools.list_ports -v
& $py -m driver_monitor preflight --config $cfg --backend onnx --output reports/preflight-pc-v2.json
Get-Content -Raw reports/preflight-pc-v2.json
$cam = 0
$esp = 'COM5'
```

Chọn `$cam` là chỉ số DV20 thực tế và `$esp` là cổng ESP32 trên laptop. Nếu camera hiện hình xám hoặc nhầm webcam tích hợp, dừng phiên, kiểm lại chỉ số rồi chạy lại **một** trong các lệnh sau.

```powershell
# Camera và cửa sổ model
& $py -m driver_monitor run --config $cfg --source $cam --backend onnx --display

# Camera, cửa sổ model và còi
& $py -m driver_monitor run --config $cfg --source $cam --backend onnx --display --esp32-port $esp

# Camera + ESP32 + dashboard. Bỏ --esp32-port $esp khi chưa cắm bo.
& $py -m driver_monitor serve --config $cfg --source $cam --backend onnx --display --esp32-port $esp --host 0.0.0.0 --port 8765
```

Mở `http://127.0.0.1:8765` trên chính laptop. Trên iPhone qua Tailscale, dùng **IPv4 của laptop** từ `tailscale ip -4` và cổng 8765. Khi laptop chạy AI, IP của Radxa dẫn đến một máy khác.

## 7. Lệnh phụ cho phát triển, thu mẫu và kiểm thử

**PowerShell tại gốc DA2**, với `$py`, `$cfg` và `$cam` như mục 6. Chạy từng lệnh theo mục đích.

```powershell
# Xem ảnh 224 x 224 thực sự đi vào bộ phân loại mắt hoặc ngáp
& $py tools/test_original_model.py --name eye --config $cfg --use-config-model --source $cam --backend onnx --inspect-model
& $py tools/test_original_model.py --name yawn --config $cfg --use-config-model --source $cam --backend onnx --inspect-model

# Thu mẫu mắt hoặc ngáp với màn hình hướng dẫn để đánh nhãn, fine-tune
& $py tools/test_original_model.py --name eye --config $cfg --use-config-model --source $cam --backend onnx --inspect-model --record --duration 30 --output-dir .cache/eye_upward
& $py tools/record_yawn_check.py --config $cfg --source $cam --inspect-model --output-dir .cache/yawn_multiview

# Phát lại clip để chẩn đoán, đối chiếu với nhãn và log
$clip = Read-Host 'Duong dan video goc'
& $py -m driver_monitor run --config $cfg --source $clip --backend onnx --display --realtime --log-dir logs/replay

# Xem các tham số bắt buộc cho chuẩn bị dataset, huấn luyện và đánh giá
& $py -m driver_monitor prepare-dataset --help
& $py -m driver_monitor train --help
& $py -m driver_monitor evaluate-classifier --help
& $py -m driver_monitor evaluate-session --help
```

**Đóng gói lại V2 khi đã thay code/model.** Nếu đã có ZIP gốc ở mục 2 thì dùng chính file đó để demo. Lệnh sau tạo một file mang tên mới để giữ được bản đã đo.

```powershell
$bundle = "dist/DA2-radxa-v2-pose-$(Get-Date -Format yyyyMMdd_HHmmss).zip"
& $py tools/build_radxa_bundle.py --backend onnx --config $cfg --output $bundle
& $py tools/verify_bundle.py --bundle $bundle
Get-FileHash $bundle -Algorithm SHA256
```

**Web và client khi phát triển.** Dashboard của bản demo đã được build trong ZIP và được `serve` phục vụ trực tiếp. Chạy các lệnh npm dưới đây ở gốc DA2 trên laptop khi phát triển giao diện hoặc chạy client riêng.

```powershell
npm.cmd ci
npm.cmd run build:web
npm.cmd run dev:web
```

Vite hiển thị địa chỉ web phát triển. API và camera vẫn do `driver_monitor serve` cung cấp. Để thử client riêng, chạy `npm.cmd run start:mobile` (Expo) hoặc `npm.cmd run start:android` trong terminal khác. Các lệnh kiểm tra phần mềm gồm:

```powershell
& $py -m unittest tests.test_monitor tests.test_camera_events tests.test_alerting tests.test_esp32_idf -v
npm.cmd run test:clients
npm.cmd run typecheck
npm.cmd run test:web
```

**Ghi kết quả:** Với phiên thiết bị thật, lưu thiết bị, gói/profile, điều kiện sáng, camera/cổng serial, CSV, JSONL và summary. Với thử còi, ghi riêng ACK và âm thanh quan sát được. Backend trong bộ V2 này là ONNX CPU; nghiệm thu NPU cần gói RKNN và lần đo riêng.
