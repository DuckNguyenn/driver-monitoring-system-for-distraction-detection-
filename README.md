# Hệ thống giám sát và phát hiện sự mất tập trung của tài xế

DA2 theo dõi mắt và biểu hiện ngáp qua camera USB trong cabin. Radxa ROCK 4D xử lý ảnh tại chỗ, theo dõi thời gian nhắm mắt và gửi lệnh cho ESP32 bật còi khi đủ điều kiện. Người giám sát có thể xem hình ảnh, lý do cảnh báo và lịch sử phiên trên dashboard.

[Tổng quan](#overview) · [Sơ đồ khối](#system-architecture) · [Luồng xử lý](#how-it-works) · [Chạy thử](#quick-start) · [Cấu hình](#configuration) · [Mã nguồn](#project-structure) · [Kết quả](#results)

## Overview

Một cái chớp mắt và một lần nhắm mắt kéo dài có thể trông giống nhau trong một ảnh. Để phân biệt hai tình huống, DA2 giữ thời điểm của từng khung hình, phân loại riêng từng mắt rồi theo dõi chuỗi mở–nhắm–mở. Nhánh ngáp theo dõi khuôn mặt và đếm từng đợt. Hai nhánh cùng cấp dữ liệu cho bộ quyết định cảnh báo.

Hệ thống có thể chạy độc lập với camera và còi. Khi bật chế độ `serve`, dashboard bổ sung ảnh trực tiếp, đồ thị xác suất và chức năng tra lại từng phiên. Laptop Windows cũng chạy được luồng nhận diện này để thử camera và model trước khi chuyển sang bo.

## System Architecture

![Sơ đồ khối DA2. Camera nối USB với Radxa. Radxa suy luận, ghi nhật ký, phục vụ dashboard và gửi lệnh qua UART cho ESP32 điều khiển còi.](report_assets/architecture.png)

[Mở sơ đồ vector để phóng to](report_assets/model_architecture/system-overview.svg)

| Khối | Dữ liệu đi qua |
| --- | --- |
| **Camera USB DV20 → Radxa** | OpenCV đọc ảnh màu qua V4L2 trên Linux. Luồng đọc camera giữ khung mới nhất trong lúc AI xử lý khung trước. |
| **Radxa → ESP32 → còi** | Radxa gửi `ALERT 1` kèm lý do hoặc `ALERT 0` qua USB–UART ở 115200 baud. Firmware ESP-IDF phản hồi ACK và đặt mức GPIO25 để điều khiển còi qua mạch đệm. |
| **Radxa → dashboard** | FastAPI gửi trạng thái qua WebSocket và phục vụ ảnh JPEG qua HTTP. Trình duyệt hoặc ứng dụng điện thoại nhận cùng kết quả. Có thể truy cập từ mạng khác khi hai thiết bị đã kết nối cùng mạng riêng Tailscale. |
| **Radxa → nhật ký** | Mỗi phiên có CSV theo khung hình, JSONL ghi các sự kiện và JSON tổng kết. Lịch sử trên dashboard cho phép xem lại tín hiệu và xuất CSV. |

## How It Works

![Luồng xử lý một khung hình. YuNet định vị mặt, hai vùng mắt dùng chung một bộ phân loại, vùng mặt dùng bộ phân loại ngáp, Monitor nhận ba xác suất.](report_assets/model_architecture/frame-pipeline.svg)

1. **Thu ảnh.** Camera được yêu cầu xuất 640 × 480 pixel. Để chạy YuNet, chương trình thu ảnh còn 320 × 240 rồi đệm 40 pixel phía trên và dưới. Khuôn mặt giữ đúng tỷ lệ trong ảnh đầu vào 320 × 320.
2. **Tìm mặt và cắt vùng quan sát.** YuNet trả khung mặt cùng năm mốc gồm hai tâm mắt, chóp mũi và hai khóe miệng. Tọa độ được quy về ảnh gốc. Chương trình cắt một vùng quanh mỗi mắt và mở rộng khung mặt 10% về mỗi phía cho nhánh ngáp. Ảnh được kiểm tra kích thước, độ sáng và độ nét.
3. **Phân loại.** Mỗi vùng được đổi sang RGB và cắt giữa về 224 × 224. Một model YOLOv8n-cls chạy hai lượt cho mắt trái và mắt phải, trả điểm `Open` và `Closed`. Model YOLOv8n-cls thứ hai nhìn vùng mặt, trả điểm `no_yawn` và `yawn`. Một khung hình hợp lệ có bốn lượt suy luận nếu tính cả YuNet.
4. **Ghép sự kiện theo thời gian.** Một mắt mở–nhắm–mở tạo một *eye cycle*. Hai chu kỳ ngắn có pha nhắm chồng nhau mới tạo một *blink* hai mắt. Nhánh ngáp tích lũy thời gian điểm ngáp vượt ngưỡng, xác nhận một đợt rồi chờ điểm giảm đủ lâu mới đếm đợt tiếp theo.
5. **Ra quyết định.** Ví dụ, nếu cả hai mắt liên tục có xác suất nhắm từ 0,80 trong ít nhất 1,5 giây với dữ liệu hợp lệ, Radxa phát `ALERT` ngay khi mắt còn nhắm. Nếu mất mặt hoặc góc mắt đang biến động, bộ theo dõi có thể trả `UNKNOWN` và ngắt thời gian nhắm đang tích lũy.

| Trạng thái | Điều kiện trong bộ theo dõi | Yêu cầu còi |
| --- | --- | --- |
| `NORMAL` | Quan sát hợp lệ và chưa có dấu hiệu đạt ngưỡng cảnh báo. | Tắt |
| `WARNING` | Có một trong hai dấu hiệu gồm ngáp thường xuyên hoặc tần suất chớp mắt tăng. | Tắt |
| `ALERT` | Hai mắt nhắm kéo dài, hoặc hai dấu hiệu của mức `WARNING` cùng xuất hiện. | Bật nếu đã chọn cổng ESP32 |
| `UNKNOWN` | Thiếu bằng chứng để xác định trạng thái, chẳng hạn mất mặt, ảnh mờ, khung quá cũ hoặc hai mắt cho kết quả chưa chắc chắn. | Tắt |

Trong cấu hình PC, ngáp thường xuyên tương ứng ít nhất 2 đợt trong 60 giây. Tần suất chớp tăng khi cửa sổ 5 giây hiện tại có ít nhất 4 lần chớp và nhiều hơn cửa sổ 5 giây trước ít nhất 1 lần.

Sau khi điều kiện kích hoạt hết, bộ theo dõi giữ cảnh báo trong khoảng hồi phục 1 giây nếu quan sát vẫn hợp lệ. Các ngưỡng về mắt, chớp và ngáp được khai báo theo cấu hình. [Luật theo thời gian](docs/features/monitoring.md) · [Mã quyết định](driver_monitor/core.py) · [Giao thức còi](docs/features/esp32-alerts.md)

### Huấn luyện trên ảnh camera thực tế

Video thu từ DV20 được dùng để chọn ảnh huấn luyện. Ảnh được cắt theo cùng quy trình với camera trực tiếp và được gán nhãn sau khi xem. Với bản ngáp ngày 18/11, tập bổ sung gồm 79 ảnh diễn ngáp và 16 ảnh bình thường. Nhóm giữ cố định phần trích đặc trưng của YOLOv8n-cls, huấn luyện tiếp đầu phân loại rồi xuất ONNX. Trọng số được chọn bằng tập validation. [Quy trình thu và chia dữ liệu](docs/features/training.md) · [Kết quả bản fine-tune DV20](models/yawn_radxa_20261118_candidate/HUONG_DAN_THU.md)

## Quick Start

### Laptop Windows và camera rời

Cắm camera USB, mở PowerShell và tạo môi trường Python 3.12. Nếu đã có bản clone và môi trường, bắt đầu từ bước kiểm tra camera.

```powershell
git clone https://github.com/DuckNguyenn/driver-monitoring-system-for-distraction-detection-.git DA2
cd DA2
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-host.txt
.\.venv\Scripts\python.exe -m driver_monitor preflight --config configs/camera_pc.yaml --backend onnx
```

```powershell
.\.venv\Scripts\python.exe tools/probe_camera.py
.\.venv\Scripts\python.exe -m driver_monitor run --config configs/camera_pc.yaml --source 0 --backend onnx --display
```

`--source 0` là ví dụ. Nếu ảnh hiển thị từ webcam tích hợp, đổi sang chỉ số của DV20 mà lệnh dò vừa đọc được. Nhấn **Q** hoặc **Esc** để thoát. Muốn thử còi trên laptop, thêm `--esp32-port COM5` và thay `COM5` bằng cổng thực tế.

Để xem dashboard, dừng phiên `run` trước khi mở `serve` trên cùng camera.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.lock.txt
.\.venv\Scripts\python.exe -m driver_monitor serve --config configs/camera_pc.yaml --source 0 --backend onnx --host 0.0.0.0 --port 8765
```

Mở `http://127.0.0.1:8765` trên laptop, hoặc `http://<IP-laptop>:8765` trên thiết bị cùng mạng. Nhập mã kết nối in trong terminal. [Dashboard và biểu đồ](docs/features/web-dashboard.md) · [Kết nối từ xa](docs/features/remote-access.md)

### Radxa ROCK 4D và camera DV20

Trên Linux ARM64 của bo, vào thư mục DA2 đã clone hoặc đã giải nén. Ví dụ dưới đây dùng `/root/DA2`. Hai lệnh cài môi trường chỉ cần chạy lần đầu. Công cụ `v4l2-ctl` thuộc gói `v4l-utils`.

```bash
cd /root/DA2
bash scripts/setup_radxa.sh onnx
.venv/bin/python -m pip install -r requirements-dashboard.lock.txt
v4l2-ctl --list-devices
.venv/bin/python -m driver_monitor serve --config configs/driver_monitor.yaml --source /dev/video0 --backend onnx --host 0.0.0.0 --port 8765 --preview-fps 5
```

Chọn thiết bị video thuộc DV20. Mở `http://<IP-Radxa>:8765` trên máy xem. `--preview-fps 5` giới hạn tốc độ gửi ảnh lên dashboard. Để điều khiển còi thật, nối ESP32 bằng USB và thêm `--esp32-port /dev/ttyUSB0` nếu bo nhận đúng tên này. [Thiết lập Radxa](docs/features/radxa.md) · [Đấu nối và nạp ESP-IDF](esp32_buzzer_idf/README.md)

### NPU trên Radxa ROCK 4D

Hai classifier mắt và ngáp đã có bản RKNN FP16 cho RK3576. Gói NPU giữ YuNet trên CPU và chạy classifier qua RKNN Lite2 2.3.2. Simulator khớp nhãn ONNX ở 46/46 mẫu. Chưa xác nhận suy luận hoặc FPS trên NPU thật.

```bash
.venv/bin/python -m driver_monitor serve --config configs/camera_radxa_npu_20261207.yaml --source /dev/video0 --backend rknn --host 0.0.0.0 --port 8765
```

Cài SDK và đóng gói theo [hướng dẫn NPU](reports/npu_20261207/README.md). [PCB và schematic ESP32 mới nhất](esp32_buzzer_idf/kicad/devkitc_v4/README.md).

## Configuration

| Bạn đang chạy gì? | Cấu hình và bộ model |
| --- | --- |
| Camera laptop từ bản clone | [camera_pc.yaml](configs/camera_pc.yaml) dùng ONNX, model mắt `eye_refined_v4` và model ngáp `yawn_camera_refined`. |
| Thử bản ngáp đã fine-tune trên ảnh DV20 ngày 18/11 | [runtime.yaml của bản thử](models/yawn_radxa_20261118_candidate/runtime.yaml) trỏ tới bộ trọng số đã đăng trong repo. |
| Radxa từ bản clone | [driver_monitor.yaml](configs/driver_monitor.yaml) trỏ tới [manifest nền](models/manifest.json). Các trọng số RKNN cho RK3576 là một bộ riêng. |
| Radxa từ gói triển khai `dist/DA2.zip` đã chuyển sang bo | Dùng `configs/driver_monitor.yaml` **bên trong gói** cho model ngáp DV20 đa góc. Gói còn có `configs/dv20-blink-pose.yaml` để thử bộ lọc chuyển động đầu. |

Mỗi cấu hình YAML chọn một manifest chứa tên lớp, quy tắc tiền xử lý, đường dẫn và mã kiểm tra của trọng số. Để biết phiên đang dùng model nào, lần theo khóa `manifest` trong chính file truyền vào `--config`. [Các bộ model và nguồn trọng số](models/README.md)

## Project Structure

| Thư mục | Điểm bắt đầu |
| --- | --- |
| [driver_monitor/](driver_monitor/) | [capture.py](driver_monitor/capture.py) đọc khung hình, [vision.py](driver_monitor/vision.py) tìm mặt và cắt ảnh, [runtime.py](driver_monitor/runtime.py) nối model với bộ theo dõi và các đầu ra. |
| [configs/](configs/) · [models/](models/) | Cấu hình chạy, manifest và trọng số cho từng môi trường. |
| [esp32_buzzer_idf/](esp32_buzzer_idf/) | Firmware ESP-IDF, giao thức lệnh qua UART và điều khiển GPIO25. |
| [frontend/](frontend/) | Dashboard web, ứng dụng Expo và mã dùng chung cho máy khách. |
| [data_collection/](data_collection/) · [notebooks/](notebooks/) | Quy trình thu, gán nhãn và huấn luyện. Dữ liệu camera cá nhân được lưu tại máy. |
| [tests/](tests/) · [docs/features/](docs/features/) | Kiểm thử và tài liệu kỹ thuật theo chức năng. |

### Tìm nhanh trong DA2

| Bạn cần | Vị trí |
| --- | --- |
| Viết báo cáo hoặc chuẩn bị vấn đáp | `BaocaoDA/` ở máy. Các đề cương ở `BaocaoDA/De_cuong/`. |
| Chạy camera thật trên laptop hoặc Radxa | [Hướng dẫn chạy](HUONG_DAN_CHAY_CHUONG_TRINH.md) |
| Cài thư viện và huấn luyện | [Thư viện Python](requirements/) · [Notebook](notebooks/) |
| Xem bản cũ và các lượt kiểm thử đã lưu | [Lưu trữ](Luu_tru/README.md) |
| Tìm mã nguồn, firmware và kết quả kiểm thử | [Cấu trúc thư mục](docs/REPOSITORY_STRUCTURE.md) |

[Hướng dẫn dashboard](docs/guides/DASHBOARD.md) · [Hướng dẫn triển khai Radxa](docs/guides/DEPLOY_RADXA.md)

## Results

| Nội dung | Bằng chứng hiện có | Phạm vi |
| --- | --- | --- |
| **Model ngáp DV20** | Fine-tune tiếp đầu phân loại trên Kaggle T4, bổ sung 95 ảnh cắt từ DV20. Với cùng ngưỡng, phát lại clip đã dùng để huấn luyện cho **1 → 6 đợt ngáp**. [Kết quả và cách thử](models/yawn_radxa_20261118_candidate/HUONG_DAN_THU.md) | Kết quả trên clip phát triển của một người. Khả năng nhận trên người và góc camera mới cần được đánh giá riêng. |
| **Đếm chớp mắt** | Phát lại nhật ký một phiên DV20 ghi **13 chu kỳ** ở một mắt, **11** ở mắt còn lại và **2 lần chớp đồng thời**. [Quy tắc ghép hai mắt](driver_monitor/eye_events.py) | Đây là số sự kiện bộ theo dõi đếm trong phiên. Đánh giá độ chính xác cần video đã gán nhãn theo thời gian. |
| **Suy luận trên bo** | ROCK 4D RK3576 đã chạy thử ONNX trên CPU với Debian 12 ARM64. [Bằng chứng thiết lập](docs/evidence/2026-10-15-radxa-setup.md) | FPS và độ trễ toàn hệ thống, chạy dài hạn và hiệu năng NPU cần đo trên bo. |
| **ESP32** | Firmware build bằng ESP-IDF 5.5.4. Phép thử qua COM5 nhận ACK cho lệnh cảnh báo. [Kiểm tra serial](docs/features/esp32-alerts.md) | Phản hồi UART đã được ghi nhận. Âm thanh còi và thời gian tự tắt khi rút cáp cần quan sát trên mạch. |
| **Thiết bị xem** | Đã ghi nhận kết nối iPhone và chạy giao diện Android trên LDPlayer. [iPhone](docs/features/iphone.md) · [Android](docs/features/android.md) | Cảnh báo trên ứng dụng hiện hoạt động khi ứng dụng ở màn hình trước. |

## Development

Chạy nhóm kiểm thử chuyển động đầu, sự kiện mắt, firmware phía máy tính và tài liệu từ thư mục gốc trên Windows.

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_eye_motion_profiles tests.test_camera_events tests.test_head_motion tests.test_esp32_idf tests.test_context_docs
```

Hướng dẫn cho từng thiết bị nằm trong [sổ tay vận hành](HUONG_DAN_CHAY_CHUONG_TRINH.md). Phần thiết kế có [bộ 9 sơ đồ chi tiết (PDF)](BaocaoDA/So_do_duyet_20261114/SO_DO_HE_THONG_BAN_DUYET.pdf) và [báo cáo kỹ thuật (PDF)](reports/BAO_CAO_GIAM_SAT_BUON_NGU_CHINH_SUA.pdf). Có thể đọc tiếp [báo cáo Markdown](reports/BAO_CAO_GIAM_SAT_BUON_NGU_CHINH_SUA.md) hoặc tra [bản đồ chức năng](CONTEXT-MAP.md).
