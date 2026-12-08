# PCB cắm ESP32-DevKitC 38 chân

Bản nhỏ gọn đã đi dây nằm ở [devkitc_compact](../devkitc_compact/README.md).

Bản ngày 05/12/2026 dùng nguyên board ESP32 có USB và hai hàng 19 chân,
theo sơ đồ chân người dùng cung cấp. Mạch còi dùng BC547 và GPIO25.

Mở `DA2_ESP32_DevKitC_38pin.kicad_pro` bằng KiCad 10. Symbol và footprint
được đặt trong project, KiCad tự đọc `sym-lib-table` và `fp-lib-table`.
Thư viện hiện trong trình chọn linh kiện dưới tên `DA2_Espressif`.
Không cần cài thư viện toàn máy để mở project này.

## Các file sử dụng

- `DA2_ESP32_DevKitC_38pin.kicad_sch` chứa schematic đầy đủ 38 chân U1.
- `DA2_ESP32_DevKitC_38pin.pdf` là bản sơ đồ để xem hoặc in.
- `DA2_ESP32_DevKitC_38pin.kicad_pcb` là PCB bố trí ban đầu, kích thước 80 × 66 mm.
- `DA2_Espressif.kicad_sym` và `DA2_Espressif.pretty` chứa thư viện cục bộ.
- `pcb-connectivity.json` ghi kết quả đối chiếu các net quan trọng.
- `verification` chứa báo cáo ERC, DRC và netlist đã xuất từ KiCad.

## Kết nối đã đối chiếu

| Net | Chân nối |
|---|---|
| BUZZER_CTRL | U1 chân header 9 (GPIO25) → R1 chân 1 |
| BASE | R1 chân 2 → Q1 chân 2 (B) |
| BUZZER_LOW | Q1 chân 1 (C), BZ1 chân 2 (âm), D1 chân 2 (anode) |
| USB_5V | U1 chân 19 (5V), BZ1 chân 1 (dương), D1 chân 1 (cathode) |
| GND | U1 chân 14, 32, 38 và Q1 chân 3 (E) |

Giữ R1 820 Ω nối vào base BC547. Không lắp điện trở kéo xuống 10 kΩ.
Cấp nguồn qua USB trên board U1. UART0 và mạch nạp nằm sẵn trên board.
BZ1 trên PCB là hai điểm hàn dây ra còi ngoài, không giả định khoảng cách chân còi.
BC547 dùng footprint TO-92 với thứ tự pad C–B–E; cần đối chiếu linh kiện thực tế.

## Trạng thái PCB và việc cần làm trước khi gia công

PCB đã có footprint, pad/net, đường bao và vùng cấm đồng dưới anten.
ERC đạt 0 lỗi, 0 cảnh báo. DRC đạt 0 lỗi hình học và 0 lỗi đối chiếu schematic,
còn 9 kết nối chưa đi dây. File chưa có đường đồng, chưa phải bản gia công.

- Dùng hai thanh socket cái 1×19 để cắm board. Không thay bằng socket 2×19 liền nhau.
- Footprint hiện có bước chân 2,54 mm và khoảng cách tâm hai hàng khoảng 25,4 mm.
- Đo board thật, kiểm tra thứ tự chân, khoảng cách hai hàng và đường kính chân socket.
- In footprint đúng tỷ lệ 100% để đặt thử board, kiểm tra khoảng hở USB và nút EN/BOOT.
- Bố trí này do người thiết kế chọn để duyệt. Sau khi chốt kích thước mới đi dây, chọn
  bề rộng đồng phù hợp, kiểm tra DRC lần cuối và xuất Gerber/drill.
- Chưa đo dòng còi, mức 5V thực tế, hành vi lúc boot hoặc độ bền cơ khí.

## Nguồn thư viện

Symbol và footprint được lấy từ [Espressif KiCad Library](https://github.com/espressif/kicad-libraries)
ngày 05/12/2026. Symbol giữ sơ đồ chân, chỉ đổi đường dẫn footprint sang thư viện cục bộ.
Footprint giữ nguyên vị trí và kích thước pad, tăng chữ tên chân từ 0,7 lên 0,8 mm.
Giấy phép CC-BY-SA 4.0 kèm ngoại lệ cho thiết kế mạch nằm trong `LICENSE-Espressif.md`.

Sơ đồ chân tham chiếu ở [hướng dẫn ESP32-DevKitC V4](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html).
