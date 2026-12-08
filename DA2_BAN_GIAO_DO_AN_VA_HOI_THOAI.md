# DA2 · Bàn giao đồ án và nội dung cuộc trò chuyện

**HỆ THỐNG GIÁM SÁT VÀ PHÁT HIỆN SỰ MẤT TẬP TRUNG CỦA TÀI XẾ**  
Cập nhật ngày **02/12/2026**. Đây là bản tổng hợp các quyết định, kết quả và lệnh cần dùng để tiếp tục làm đồ án hoặc chuyển sang chat mới.

**Điểm dừng hiện tại.** Đã chuẩn bị gói V2 Pose cho Radxa ROCK 4D. Việc tiếp theo là cắm camera DV20 vào Radxa, chạy phiên 90 giây dưới ánh sáng ổn định và lưu kết quả cho Chương 5. Gói đã được kiểm tra trên laptop. Tới thời điểm bàn giao, chưa có log của phiên V2 này trên Radxa.

## 1. Hệ thống hoạt động như thế nào?

```text
Camera USB DV20 cắm vào Radxa
  → Khung hình → YuNet tìm mặt và 5 điểm mốc
                  ├─ Cắt riêng từng mắt → model mắt → P(nhắm) của mỗi mắt
                  └─ Cắt vùng mặt mở rộng → model ngáp → P(ngáp)
  → Kiểm tra chất lượng và tính liên tục của quan sát
  → Theo dõi theo thời gian → trạng thái, lý do và sự kiện
                               ├─ USB serial → ESP32 → GPIO25 → mạch còi
                               ├─ CSV, JSONL, tóm tắt phiên
                               └─ Web trên Radxa → trình duyệt qua LAN/Tailscale
```

- **Radxa ROCK 4D (RK3576)** lấy hình và chạy AI. Gói V2 hiện dùng ONNX Runtime trên CPU. Camera có thể thay đổi góc lắp. Laptop dùng để nhập lệnh SSH, xem web, chuẩn bị dữ liệu và thử đối chiếu.
- **YuNet** phát hiện khuôn mặt và định vị tâm hai mắt, đầu mũi, hai khóe miệng. Hai bộ phân loại **YOLOv8n-cls** đã được tinh chỉnh từ trọng số có sẵn. Mỗi ảnh mắt được phân vào `Closed/Open`, còn ảnh mặt được phân vào `yawn/no_yawn`. Haar-like/AdaBoost chỉ xuất hiện ở phương pháp cổ điển dùng để đối chiếu.
- **Ảnh vào bộ phân loại** được chuyển sang RGB, nội suy song tuyến tính để cạnh ngắn còn 224 pixel rồi cắt giữa thành 224 × 224. Khi mặt nghiêng hoặc ngước, cần xem đúng ảnh cắt mà model nhận. Khung mặt trông rõ trên web vẫn có thể cho vùng mắt khó phân loại.
- **Bộ quyết định theo thời gian** dùng xác suất, độ tin cậy của quan sát và thời lượng để cho một trong bốn trạng thái `NORMAL`, `WARNING`, `ALERT`, `UNKNOWN`. Ảnh mờ, mất mặt hoặc tư thế đang thay đổi có thể làm gián đoạn đánh giá mắt. Một xác suất cao trên một khung hình chưa đủ để bật còi.
- **ESP32-WROOM-32** nhận lệnh bật/tắt qua USB serial và điều khiển buzzer. **Tailscale** cho phép xem web từ mạng khác. Quyết định bật còi được đưa ra tại Radxa ngay cả khi người xem mất mạng.

Nguồn đối chiếu: [manifest V2](models/eye_yawn_win104001_v2/manifest.json), [bộ quyết định](driver_monitor/core.py), [firmware ESP-IDF](esp32_buzzer_idf/README.md).

## 2. Bản chạy và ngưỡng cần nhớ khi vấn đáp

| Thành phần | Phiên bản dùng cho lượt kiểm thử tiếp theo |
|---|---|
| Cấu hình nguồn trên laptop | [camera_pc_eye_yawn_win104001_v2_pose.yaml](configs/camera_pc_eye_yawn_win104001_v2_pose.yaml) |
| Gói chuyển sang bo | [DA2-radxa-v2-pose.zip](dist/DA2-radxa-v2-pose.zip) |
| Cấu hình bên trong gói | `configs/driver_monitor.yaml`, trong thư mục triển khai `/root/DA2/releases/v2-pose` |
| Dấu nhận dạng | SHA-256 gói `0dfec0ac4fd1903262ba93f2566aa9d0d25aac2453f54c12dcb96fca8e917cee`. Tiền tố model mắt `988e224ae0eb`, ngáp `28dafab1252f`, YuNet `8f2383e4dd3c`. |

Các bản ZIP cũ cũng có thể chứa file tên `configs/driver_monitor.yaml`. Muốn tái lập kết quả, ghi cả **tên gói, phiên bản model và backend**.

| Tín hiệu hoặc sự kiện | Điều kiện trong gói V2 Pose |
|---|---|
| Nhắm mắt kéo dài | Cả hai mắt có P(nhắm) ≥ 0,80 trong chuỗi quan sát hợp lệ đủ 1,5 giây → `ALERT`. Khoảng cách giữa hai khung vượt 0,25 giây làm ngắt chuỗi. |
| Eye cycle và blink | Một mắt đóng rồi mở lại tạo một chu kỳ của mắt đó. Một blink cần hai chu kỳ ngắn của hai mắt chồng nhau, thời lượng trong khoảng 0,05–0,50 giây. Profile yêu cầu mở lại ổn định 0,10 giây. |
| Tần suất chớp tăng | So hai cửa sổ 5 giây hoàn chỉnh. Cửa sổ hiện tại có ít nhất 4 blink và nhiều hơn cửa sổ trước ít nhất 1 lần. Điều này giải thích tại sao **chỉ số tần suất** cần lịch sử khoảng 10 giây. |
| Xác nhận ngáp | Lọc xác suất bằng trung bình mũ (EMA) với hằng số thời gian 0,2 giây. Bắt đầu đợt khi P đã lọc ≥ 0,65 đủ 1,5 giây **hoặc** ≥ 0,75 đủ 1,4 giây. Kết thúc khi P ≤ 0,35 đủ 0,5 giây. Mỗi đợt tính một lần. |
| Từ cảnh báo đến còi | Ít nhất 2 đợt ngáp trong 60 giây hoặc tần suất chớp tăng tạo `WARNING` nếu chỉ có một dấu hiệu. `ALERT` kích hoạt khi hai mắt nhắm kéo dài **hoặc** khi ngáp thường xuyên đồng thời với tần suất chớp tăng. Host gửi `ALERT 1` khi cần bật còi. |
| ESP32 mất liên lạc | Serial 115200 baud. Firmware đặt thời hạn 2 giây kể từ lệnh hợp lệ cuối để tắt còi. Cần đo trên bo có nguồn để ghi nhận thời gian tắt thực tế. |

## 3. Những việc đã làm và kết quả thực sự thu được

| Mốc | Nội dung và bằng chứng |
|---|---|
| Tháng 10 | Hình thành luồng camera → AI → cảnh báo → web. Đã có client iPhone/Android và thử Android trên LDPlayer 9. Người dùng xác nhận ESP32 dùng **ESP-IDF**. Chuẩn hóa bố cục báo cáo và hình ở Chương 1–4. |
| 06–13/11 | Rà clip có chớp bị bỏ sót và thử bộ lọc chuyển động theo tư thế. Một clip hiệu chỉnh ghi từ 0 lên 3 blink. Log COM5 do người dùng gửi cho thấy ESP32 phản hồi lệnh. [Kết quả phát lại](docs/evidence/2026-11-07-eye-motion-candidate.json) |
| 17–21/11 | Sau khi thay OS, Radxa kết nối hotspot, SSH và nhận DV20 ở `/dev/video0`, `/dev/video1`. Thu nhiều góc camera để cải thiện ngáp. Người dùng xác nhận các lần mở miệng dài **trong clip yawn_check_01** là diễn ngáp. Ở phiên khác, một thao tác há miệng chỉ để thử. Khi gán nhãn phải giữ đúng ngữ cảnh từng clip. CSV phiên Radxa `20261121T053127_186749Z` cho 13 và 11 chu kỳ mắt, ghép được 2 blink. |
| 25–30/11 | Ghi nhận lỗi nhận nhầm mắt khi quay nghiêng và báo ngáp khi nói chuyện. Thử bộ lọc theo thời gian. Với cấu hình ngáp 30/11, khi giảm từ 2 xuống 1,5 giây, clip hiệu chỉnh `04_talking` xuất hiện 1 báo nhầm; `01_yawn_clear` vẫn ghi 1 ngáp. Người dùng xác nhận **đã nghe còi** sau thử trên laptop. Có ảnh danh sách thiết bị Tailscale và cũng có lần Safari hết thời gian chờ. [Đối chiếu các cấu hình](docs/features/monitoring.md) |
| 01/12 | Dùng video camera gốc `WIN_20261201_10_40_01_Pro.mp4` để rà nhãn và tinh chỉnh cả mắt lẫn ngáp. Trong 8 sự kiện ngáp được đánh dấu, model ngáp ghi được 2 sự kiện, cả hai thuộc đoạn đã dùng huấn luyện. Hai sự kiện dành riêng để kiểm tra nội bộ đều bị bỏ sót. **2/8 là kết quả phát lại một clip**, chưa đủ để công bố độ chính xác trên tài xế mới. [Đối chiếu từng sự kiện](reports/yawn_win104001/ket_qua.json) |
| 02/12 · mắt | Một clip camera gốc có 647 khung hình. Đã gán nhãn thủ công 120 cặp mắt lấy mẫu. Ở phần kiểm tra tách theo thời gian trong cùng phiên, với ngưỡng 0,80, cả V2 và bản tinh chỉnh mới xác nhận 33/33 mẫu mở, 12/15 mẫu nhắm, còn 3 mẫu nhắm ở mức chưa chắc. Quyết định giữ V2. Clip kế tiếp có 880 khung, 679 khung có dự đoán; đây là số khung có đầu ra, chưa phải số khung đoán đúng. [Đánh giá góc ngước](reports/eye_up_dec02/evaluation.json) |
| 02/12 · triển khai | 77/77 kiểm thử phần mềm chọn lọc đạt trên laptop. Preflight laptop xác nhận checksum của YuNet, mắt và ngáp với ONNX Runtime 1.20.1. Đã tạo ZIP V2 Pose và kiểm tra các model trong gói. Phiên đo trực tiếp của gói này trên Radxa còn chờ. [Kết quả test](reports/kiem_thu_da2/review_20261202_115421/tests.txt) · [Preflight](reports/kiem_thu_da2/review_20261202_115421/preflight.json) |

**Khi fine-tune tiếp.** Ưu tiên video gốc từ DV20 ở nhiều góc, khoảng cách và ánh sáng. Gán nhãn mở/nhắm cho từng mắt và khoảng bắt đầu–kết thúc cho từng lần ngáp. Giữ các đoạn nói, cười, nhìn ngang hoặc ngước mắt làm mẫu dễ nhầm. Đánh dấu mẫu bị che hoặc khó nhìn là chưa xác định. Tách tập theo người hoặc phiên quay trước khi chọn trọng số/ngưỡng. Đối với ngáp, báo cáo cả số sự kiện bắt đúng, bỏ sót và báo nhầm. Bản quay màn hình có khung xanh/chữ hữu ích để tìm mốc lỗi; ưu tiên ảnh camera sạch để huấn luyện. [Quy trình dữ liệu](docs/features/training.md)

## 4. Lệnh chạy camera trực tiếp trên Radxa

Điều kiện của bộ lệnh này là Radxa đã có môi trường `/root/DA2/.venv`, DV20 cắm vào bo, laptop và Radxa đã vào cùng mạng Tailscale. Laptop chỉ là nơi nhập lệnh. Với máy mới cài OS, xem [hướng dẫn triển khai từ đầu](docs/guides/DEPLOY_RADXA.md).

**Một lần trên PowerShell của laptop.** Trong kết quả `tailscale status`, lấy IPv4 của dòng `radxa-rock-4d`. Điền địa chỉ đó khi lệnh hỏi.

```powershell
cd 'C:\Users\P1 Gen 5\Downloads\DA2'
tailscale status
$radxa = Read-Host 'IPv4 Tailscale hien tai cua Radxa'
scp .\dist\DA2-radxa-v2-pose.zip "root@${radxa}:/root/DA2/"
ssh "root@$radxa"
```

**Một lần trong SSH trên Radxa.** Đối chiếu giá trị từ `sha256sum` với bảng ở mục 2. Các lần chạy sau có thể bắt đầu ở bước “Mỗi phiên”.

```bash
cd /root/DA2
sha256sum DA2-radxa-v2-pose.zip
mkdir -p releases/v2-pose
unzip -qo DA2-radxa-v2-pose.zip -d releases/v2-pose
cd /root/DA2/releases/v2-pose
/root/DA2/.venv/bin/python -m driver_monitor preflight --config configs/driver_monitor.yaml --backend onnx
```

**Mỗi phiên trên Radxa.** Kiểm tra tên DV20 rồi chạy 90 giây dưới ánh sáng ổn định. Nếu camera đổi số, sửa `/dev/video0` theo kết quả liệt kê. Chỉ để một tiến trình giữ camera.

```bash
cd /root/DA2/releases/v2-pose
v4l2-ctl --list-devices
ts_ip=$(tailscale ip -4)
out="/root/DA2/reports/kiem_thu_da2/$(date +%Y%m%d_%H%M%S)/01-camera-sang"
mkdir -p "$out"
echo "Dashboard: http://$ts_ip:8765"
echo "Log: $out"
/root/DA2/.venv/bin/python -m driver_monitor serve \
  --config configs/driver_monitor.yaml --source /dev/video0 --backend onnx \
  --host "$ts_ip" --port 8765 --duration 90 --log-dir "$out"
```

Trên laptop hoặc iPhone, mở địa chỉ dashboard vừa in, nhập mã kết nối hiện ở terminal. Muốn thử khác Wi-Fi, chuyển iPhone sang dữ liệu di động và giữ Tailscale kết nối. Kết thúc bằng `Ctrl+C` nếu máy chủ web còn chạy. Trong cùng terminal, dùng `ls -lh "$out"` để lấy CSV, JSONL và summary. Khi chạy liên tục để trình diễn, bỏ `--duration 90`.

**Nếu kiểm cả còi.** Cắm ESP32 vào Radxa rồi chạy `/root/DA2/.venv/bin/python -m serial.tools.list_ports -v`. Khi bo hiện, thêm `--esp32-port /dev/ttyUSB0` vào lệnh `serve` với đúng cổng vừa tìm được. Phiên camera mẫu ở trên chưa chọn cổng còi. Trên laptop, lệnh kiểm tra giao thức riêng là `.\.venv\Scripts\python.exe tools\test_esp32.py --port COM5` tại gốc DA2, sau khi đã đóng IDF Monitor. Ghi riêng ACK, tiếng còi nghe được và phép thử timeout.

## 5. Việc cần làm tiếp và cách viết Chương 5

| Ca trên thiết bị thật | Việc làm và bằng chứng cần giữ |
|---|---|
| Ánh sáng ổn định → thiếu sáng | Chạy hai phiên riêng, giữ cùng camera, góc và phiên bản model. Ghi các lần mở mắt, nhắm lâu, ngáp và mốc thời gian quan sát. So số lần đúng/sai, tỷ lệ thời gian UNKNOWN và FPS từng phiên. |
| Quay ngang, ngước, đổi khoảng cách | Lặp lại động tác mắt ở nhiều hướng. Khi bị báo nhầm, đối chiếu ảnh cắt, P của từng mắt, lý do quality/head_motion và thời gian mà bộ quyết định đã tích lũy. |
| Phân biệt ngáp với nói chuyện | Đánh dấu những lần ngáp diễn, nói thường, cười và đưa điện thoại lên nghe. So từng đợt đã đánh dấu với đợt được đếm. Ghi riêng báo nhầm và bỏ sót. |
| Radxa → ESP32 → buzzer | Đối chiếu thời điểm bắt đầu nhắm lâu, thời điểm log ghi ALERT, ACK của bo và tiếng còi quan sát được. Kiểm tra tắt còi sau khi phục hồi và khi ngừng gửi lệnh nhưng bo vẫn còn nguồn. |
| Tailscale khác mạng | Radxa chạy web, iPhone dùng 4G/5G. Ghi lại việc mở dashboard, ảnh đang đổi, thời gian cập nhật và khả năng nối lại. Nếu chỉ thấy hai thiết bị online, kết quả truy cập web vẫn cần thử. |

Mỗi ca lưu **mã phiên, gói/profile, điều kiện, thao tác thực tế, kết quả mong đợi, kết quả quan sát và log**. Trong Chương 5, người dùng tự viết kết quả đã đo. Các phép thử gây mất tập trung như nhắm mắt kéo dài thực hiện khi ngồi mô phỏng, xe đứng yên.

## 6. Những quyết định cần giữ khi tiếp tục ở chat mới

- Tên dự án trên bo là `/root/DA2`. Camera trực tiếp dùng để trình diễn và đo trên Radxa. Video dùng để gán nhãn, fine-tune và phát lại so sánh. Luôn ghi thiết bị, profile và backend đi kèm số đo.
- Chương 2 dẫn từ khái niệm và công đoạn xử lý ảnh tới các thuật toán. Chương 3 giải thích thiết kế và luật riêng của hệ thống. Chương 4 trình bày thi công. Chương 5 do người dùng hoàn thiện. Giữ các hình đã chỉnh và để trống mục chưa có nội dung. Web thuộc phạm vi báo cáo; app mobile chỉ được lưu ở phần lịch sử phát triển.
- Báo cáo gần nhất đã rà Chương 1–4 là [DA2_demo_hinh_4-1_moi.docx](BaocaoDA/DA2_demo_hinh_4-1_moi.docx). Tài liệu vấn đáp và lệnh có ở [DA2_Lenh_chay_va_nguong_van_dap.docx](BaocaoDA/DA2_Lenh_chay_va_nguong_van_dap.docx). Khi thông số khác nhau, đối chiếu YAML và manifest của gói đang đo.
- README GitHub đã được tổ chức lại với tổng quan và sơ đồ. Khi được yêu cầu xuất bản, dùng nhánh `main`, loại file có tên chứa `prompt`; giữ báo cáo có ảnh mặt, dữ liệu cá nhân và thông tin đăng nhập ở máy. Thư mục [Luu_tru](Luu_tru/README.md) giữ bản cũ. Thiết kế vỏ 3D chứa Radxa, breadboard/ESP32 và camera đang tạm dừng theo yêu cầu.
- Khi mở chat mới, đọc file này trước để nắm mốc V2, rồi dùng [bản đồ chức năng](CONTEXT-MAP.md) để mở đúng tài liệu. [Checkpoint](CHECKPOINT.md) có lịch sử các bản trước. [Kế hoạch kiểm thử](docs/superpowers/plans/2026-12-02-kiem-thu-da2.md) liệt kê các ca chi tiết. **Bước đầu tiên còn chờ là lấy log 90 giây của V2 Pose trên Radxa.**
