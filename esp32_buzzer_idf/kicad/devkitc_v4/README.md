# ESP32 và còi · PCB V4

Mở DA2_ESP32_V4.kicad_pro trong KiCad 10. Xem layout-v4.png để đối chiếu với hình mẫu. File layout.svg do KiCad xuất trực tiếp.

Bo 42 × 55 mm. Mặt linh kiện đặt ESP32-DevKitC 38 chân bên phải. Cột trái lần lượt gồm R1 820 Ω, Q1 BC547 dạng TO-92 chân choãi 2,54 mm, BZ1 là điểm hàn dây còi ngoài và D1 1N4007 nằm ngang bên dưới. Nhìn từ mặt linh kiện, ba pad Q1 từ trái sang phải là 3/E, 2/B, 1/C. Đầu có vạch của D1 hướng sang phải và nối với cực dương của còi. Không có điện trở 10 kΩ.

Đường tín hiệu rộng 0,5 mm, đường âm còi 0,6 mm và nguồn 5 V rộng 0,8 mm. Chỉ đi dây và đổ đồng trên B.Cu, không dùng via. Hai mặt đều có pad xuyên lỗ trong file KiCad. Giữ vùng cấm đồng ở anten. Xem báo cáo ERC, DRC và số đo GPIO0 trong thư mục verification.

Giữ nguyên V3 ở thư mục bên cạnh. Chưa đo trên bo thật. Trước khi gia công, đo khoảng cách hai hàng socket, kiểm tra chiều cắm DevKit, thứ tự chân BC547 và đối chiếu cực của còi. Thư viện ESP32 dựa trên Espressif, giấy phép đi kèm.
