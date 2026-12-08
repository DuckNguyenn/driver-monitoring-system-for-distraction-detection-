# Chạy NPU trên Radxa ROCK 4D · RK3576

Gói DA2-npu-20261207.zip dùng hai classifier RKNN FP16, Toolkit2/Lite2 2.3.2.
YuNet phát hiện mặt trên CPU. Mắt và ngáp chạy qua RKNN Lite2 trên NPU.
Nguồn là hai model trong profile camera_pc_yawn_20261206.yaml. Ngưỡng thời gian và cách xử lý ảnh theo profile đó.

## Kết quả trước khi chuyển bo

| Kiểm tra | Mắt | Ngáp |
|---|---|---|
| Số mẫu simulator/ONNX có nhãn dự đoán khớp | 16/16 | 30/30 |
| Sai lệch xác suất lớn nhất | 0,00071233 | 0,00075073 |

Đã tạo hai blob RKNN cho RK3576. Simulator chạy graph chuyển từ cùng ONNX và cấu hình, chưa chạy blob trên NPU thật.
Radxa đang tắt theo xác nhận người dùng. Chưa có số đo NPU, FPS camera hay tương thích driver của bo ở lượt này.

## Chép từ laptop bằng CMD

Bật Radxa và Tailscale rồi chạy trong CMD Windows.

~~~cmd
scp "C:UsersP1 Gen 5DownloadsDA2distDA2-npu-20261207.zip" root@100.68.219.111:/root/DA2/
ssh root@100.68.219.111
~~~

## Cài và kiểm tra trên Radxa

Dừng phiên camera cũ bằng Ctrl+C ở terminal của phiên đó trước khi mở phiên mới.
Các lệnh sau chạy tại terminal SSH của Radxa.

~~~bash
cd /root/DA2
unzip -tq DA2-npu-20261207.zip && unzip -oq DA2-npu-20261207.zip
bash scripts/setup_radxa.sh rknn
~~~

Script cài Lite2 2.3.2, kiểm tra RK3576 và chạy thử suy luận trên cả hai model với backend rknn.
Chỉ tiếp tục khi hiện Inference smoke passed.

Để so sánh NPU với ONNX CPU trên cùng ảnh công khai, chạy thêm.

~~~bash
.venv/bin/python -m pip install onnxruntime==1.20.1
.venv/bin/python tools/check_rknn_board.py --config configs/driver_monitor.yaml
~~~

Kết quả lưu tại reports/npu_board_check.json và reports/npu_preflight.json. Tốc độ trong file là thời gian gọi classifier có preprocessing, chưa bao gồm camera, YuNet, vẽ khung hoặc truyền web. Script kiểm tra trên Linux ARM64 RK3576, mở chính các blob RKNN trong ZIP và đối chiếu xác suất với ONNX.

## Mở camera và dashboard

~~~bash
v4l2-ctl --list-devices
.venv/bin/python -m driver_monitor serve --config configs/driver_monitor.yaml --source /dev/video0 --backend rknn --host 100.68.219.111 --port 8765
~~~

Chọn đúng thiết bị camera từ kết quả v4l2-ctl. Trên iPhone bật Tailscale và mở http://100.68.219.111:8765, nhập mã kết nối hiện trong terminal. Giữ terminal chạy trong suốt phiên.

Nếu chương trình báo RKNN initialization failed, giữ nguyên lỗi và đối chiếu driver/runtime trong reports/npu_preflight.json. Cần kiểm tra đúng kernel driver rknpu và thư viện librknnrt.so trên bo.

## Bằng chứng và môi trường chuyển

Model nguồn, checksum blob và phiên bản SDK nằm trong models/manifest.json của ZIP. Hai ONNX đi kèm để đối chiếu.
Dữ liệu probe gồm 16 crop mắt từ dataset đã có và 30 crop mặt YawDD công khai. Gói chỉ chứa các probe này, model và phần mềm.

WSL trên laptop báo HCS_E_SERVICE_NOT_AVAILABLE. Việc chuyển thực hiện trong notebook Kaggle riêng tư, Linux x86_64 và Python 3.11. Các gói khóa RKNN-Toolkit2 2.3.2, Torch 2.4.0 CPU, ONNX 1.17.0 và NumPy 1.26.4.
Notebook nguyntrnminhc/da2-npu-build-20261207 phiên bản 2 đã xuất model và hoàn tất simulator.
Trong ZIP, xem reports/rknn_conversion.json và reports/rknn_simulator_smoke.json. Trên laptop, báo cáo kiểm tra gói nằm tại reports/npu_20261207/bundle_verification.json.

Nguồn hướng dẫn chính thức gồm [Radxa RKNN Quick Start](https://docs.radxa.com/en/rock4/rock4d/application-dev/npu/rknn-quick-start) và [Rockchip Toolkit2](https://github.com/airockchip/rknn-toolkit2).
