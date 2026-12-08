# PCB nhỏ gọn cho ESP32-DevKitC 38 chân

Bản sửa để dễ lần đường mạch nằm ở [devkitc_compact_v2](../devkitc_compact_v2/README.md).

Bản thiết kế ngày 05/12/2026 dùng nguyên board ESP32 USB người dùng đã cung cấp.
Mở `DA2_ESP32_Compact.kicad_pro` bằng KiCad 10. Thư viện nằm ngay trong project.

## Bố trí

- PCB 42 × 55 mm, dày 1,6 mm, hai lớp đồng. Giảm 56,25% diện tích so với bản 80 × 66 mm.
- Hai hàng socket cái 1×19, bước 2,54 mm, khoảng cách tâm hai hàng khoảng 25,4 mm.
- Board ESP32 cắm lên socket; anten nhô khỏi cạnh trên và có vùng cấm đồng hai lớp.
- Cổng USB và nút EN/BOOT của ESP32 hướng về cạnh dưới. Toàn bộ cụm gồm cả phần
  nhô ra của ESP32 sẽ dài hơn kích thước PCB 55 mm.
- D1, R1 và Q1 nằm trên dải linh kiện bên phải, không phải lắp bên dưới board ESP32.
- BZ1 là hai điểm hàn dây ra còi ngoài. Kích thước PCB không bao gồm thân còi.
- Lỗ socket 1,0 mm, pad 1,7 mm. Chưa đo chân socket hoặc khoảng cách hai hàng của board thật.

## Mạch điện

Giữ GPIO25 (U1 pad 9) → R1 820 Ω → base BC547. BC547 đóng/ngắt cực âm còi active 5 V.
Emitter nối GND, cực dương còi lấy từ chân 5V của board được cấp qua USB.
D1 1N4007 mắc song song còi, cathode về 5V. Không có điện trở kéo xuống 10 kΩ.

Pad BC547 theo footprint đang chọn là 1=C, 2=B, 3=E. Kiểm tra linh kiện thực tế trước khi hàn.
Điện trở và diode dùng linh kiện xuyên lỗ. Tín hiệu đi dây 0,35 mm, GND 0,5 mm,
hai net cấp còi 0,6 mm. PCB không dùng via, không đổ đồng dưới anten.

## File bàn giao

- `DA2_ESP32_Compact.kicad_pro`, `.kicad_sch`, `.kicad_pcb` là các file KiCad có thể sửa.
- `preview-3d.png` thể hiện PCB, hai socket và linh kiện, chưa cắm board ESP32.
- `preview-layout.png` thể hiện vị trí pad và đường đồng hai lớp, kèm kích thước.
- `placement.json` lưu tọa độ pad để đối chiếu.
- `verification/erc.rpt` và `verification/drc.rpt` ghi kết quả KiCad, gồm kiểm tra
  sai khác giữa PCB và schematic. Xem trực tiếp báo cáo trước khi gia công.

## Giới hạn xác minh

Đây là bản PCB để người dùng duyệt. Kiểm tra phần mềm không xác nhận lắp vừa board thật,
hoạt động còi, dòng tải, độ ổn định nguồn hoặc khả năng chịu rung trên ô tô.
Chưa thêm lỗ bắt vít hay vỏ hộp vì kích thước lắp cơ khí chưa được cung cấp.
Trước khi gia công cần đo board và socket thật, kiểm tra khoảng hở dây USB,
in footprint tỷ lệ 100%, chốt cách cố định mạch và kiểm tra DRC lại sau mọi chỉnh sửa.
Chưa xuất Gerber để đặt hàng.

## Thư viện và mô hình 3D

Nguồn [Espressif KiCad Library](https://github.com/espressif/kicad-libraries), giấy phép trong
`LICENSE-Espressif.md`. Symbol giữ nguyên số chân. Footprint giữ tọa độ chân, tăng chữ
tên chân lên 0,8 mm và dùng lỗ/pad theo socket xuyên lỗ. Nét anten vượt mép PCB chuyển
sang F.Fab để dùng làm đường tham chiếu khi lắp. Hai mô hình socket lấy từ thư viện
KiCad `Connector_PinSocket_2.54mm`, kèm trong `3dmodels` để mở được trên máy khác.
Các mô hình 3D linh kiện còn lại dùng thư viện chuẩn của KiCad.
