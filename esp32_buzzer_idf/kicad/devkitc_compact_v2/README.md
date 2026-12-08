# PCB 42 × 55 mm — bản V2 dễ theo dõi đường mạch

Mở `DA2_ESP32_Compact_V2.kicad_pro` bằng KiCad 10. Symbol, footprint và mô hình
socket đặt ngay trong project. Giữ board ESP32-DevKitC USB 38 chân và mạch còi BC547.

## Thay đổi bố trí

- Chuyển dải linh kiện còi sang bên trái ESP32, cùng phía với GPIO25 và chân 5V.
- Giữ PCB 42 × 55 mm. Board ESP32 nhô ra ngoài ở vùng anten.
- Toàn bộ đường mạch đi trên B.Cu, không có via. F.Cu chỉ có các pad xuyên lỗ.
- Không còn đường hai lớp cắt ngang nhau hoặc đường GPIO25 chạy ngang qua thân ESP32.
- R1 820 Ω, Q1 BC547 và D1 1N4007 giữ nguyên. Không có điện trở kéo xuống 10 kΩ.
- BZ1 là điểm hàn dây ra còi ngoài. Cực dương ở bên phải, cực âm bên trái.
- Anten có vùng cấm đồng cả hai mặt. Cổng USB, EN/BOOT hướng về cạnh dưới.

## Kiểm tra kết nối

| Net | Các pad nối chung |
|---|---|
| BUZZER_CTRL | U1.9 (GPIO25), R1.1 |
| BASE | R1.2, Q1.2 (B) |
| BUZZER_LOW | Q1.1 (C), D1.2 (anode), BZ1.2 (âm) |
| USB_5V | U1.19, D1.1 (cathode), BZ1.1 (dương) |
| GND | U1.14, U1.32, U1.38, Q1.3 (E) |

KiCad DRC ghi 0 vi phạm, 0 kết nối hở và 0 sai khác schematic/PCB.
ERC ghi 0 lỗi và 0 cảnh báo. Xem báo cáo trong `verification`.
Kiểm tra phần mềm không thay thế việc kiểm tra phần cứng sau gia công.

## Cách xem ảnh và đường mạch

- `preview-bottom.png` chỉ hiện đồng B.Cu cùng tên linh kiện để lần đường dây.
- `preview-top.png` chỉ hiện đồng F.Cu cùng tên linh kiện. Mặt này không có đường dây.
- Hai ảnh được nhìn từ phía linh kiện, cùng hướng với KiCad khi bật/tắt lớp.
  Ảnh B.Cu không phải phim in đã lật gương để tự ăn mòn mạch.
- `preview-3d.png` thể hiện PCB, socket và linh kiện, chưa cắm board ESP32.
- Trong PCB Editor, chọn B.Cu và dùng chế độ tương phản cao để chỉ làm nổi lớp đang xem.
- Các file ảnh chỉ phục vụ duyệt. Dữ liệu thiết kế nằm trong `.kicad_pcb` và `.kicad_sch`.

## Phần cần kiểm tra trên linh kiện thật

Giữ hai socket 1×19, bước chân 2,54 mm, tâm hai hàng khoảng 25,4 mm.
Lỗ socket 1,0 mm, pad 1,7 mm. Chưa đo board và socket thật, chưa kiểm tra cáp USB,
thứ tự chân BC547, dòng còi, hành vi lúc boot hoặc khả năng chịu rung.
Chưa có lỗ bắt vít và chưa xuất Gerber. Chỉ gia công sau khi kiểm tra lắp vừa và chốt cơ khí.

## Nguồn thư viện

Symbol/footprint lấy từ [Espressif KiCad Library](https://github.com/espressif/kicad-libraries).
Các thay đổi footprint gồm chữ chân 0,8 mm, lỗ socket 1,0 mm, pad 1,7 mm,
nét anten nằm trên F.Fab và hai mô hình socket KiCad. Giữ nguyên tọa độ các chân.
Giấy phép CC-BY-SA 4.0 cùng ngoại lệ thiết kế mạch ở `LICENSE-Espressif.md`.
