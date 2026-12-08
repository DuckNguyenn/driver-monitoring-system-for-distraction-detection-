# PCB V3 · ESP32 và còi · Mặt đồng GND

Mở `DA2_ESP32_Compact_V3_GND.kicad_pro` bằng KiCad 10. Trong PCB Editor, chọn B.Cu để xem vùng `GND_BOTTOM`. Phím B cập nhật lớp đồng sau khi sửa PCB.

![Mặt đồng và chi tiết hai pad](preview-gnd.png)

Vùng đồng mặt dưới thay cho tám đoạn đường GND trên bản V2. Vị trí và chân của linh kiện, 19 đoạn đường nguồn và tín hiệu, kích thước bo 42 × 55 mm và mạch GPIO25 điều khiển còi qua BC547 đều giữ nguyên. Không có via. BZ1 là hai pad hàn dây ra còi 5 V. Trên cụm ESP32, phía anten nằm ở cạnh trên của hình.

| Hạng mục | Giá trị trên PCB đã lưu |
|---|---|
| Vùng GND | B.Cu, đổ đặc, loại bỏ đảo đồng cô lập |
| Khe hở tới đồng khác net | 0,50 mm |
| Bề rộng đồng tối thiểu của vùng | 0,30 mm |
| Kết nối nhiệt cho pad | Khe 0,40 mm, nhánh đồng rộng 0,40 mm |
| Các pad nối GND | U1.14, U1.32, U1.38 và Q1.3 (E) |
| GPIO0 / BOOT | Khe từ mép pad U1.25 tới đồng GND xấp xỉ 0,50 mm |
| Anten | Diện tích giao giữa vùng đồng đã đổ và vùng cấm anten bằng 0 mm² |
| Kiểm tra KiCad | DRC 0 vi phạm, 0 pad hở, 0 sai khác schematic/PCB. ERC 0 lỗi, 0 cảnh báo |

Có thể mở [lớp đồng KiCad xuất trực tiếp](B_Cu.svg), [báo cáo DRC](verification/drc.rpt), [báo cáo ERC](verification/erc.rpt) và [số đo trên PCB](verification/result.json). Ảnh minh họa nhìn từ phía linh kiện, dùng màu riêng để phân biệt các net. Đây là ảnh duyệt bố trí.

Symbol và footprint DevKitC 38 chân dựa trên thư viện Espressif. Giấy phép và hai mô hình socket đi kèm trong project. Bản này chưa có Gerber, chưa đo độ vừa linh kiện thật và chưa thử điện trên bo gia công.
