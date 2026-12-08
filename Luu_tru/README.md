# Lưu trữ DA2

Để chạy camera trực tiếp hoặc nạp ESP32, dùng [hướng dẫn chạy dự án](../HUONG_DAN_CHAY_CHUONG_TRINH.md). Báo cáo đang viết vẫn ở `BaocaoDA/DA2_demo.docx`.

| Vị trí | Nội dung |
| --- | --- |
| `esp32_buzzer/` | Sketch Arduino và ghi chú đối chiếu. [Firmware ESP-IDF đang dùng](../esp32_buzzer_idf/README.md). |
| `Bao_cao/` | Bản Word tham khảo và ba bản duyệt cũ của Chương 1–2. |
| `Cuc_bo/dist/` | Hai gói cũ của dashboard PC và bản thử model ngáp ngày 18/11. Gói triển khai đang dùng ở `dist/DA2.zip`. |
| `Cuc_bo/reports/` | Nhật ký các phiên kiểm tra camera, giao diện và phát lại trước đây. |
| `Cuc_bo/.cache/` | Bản nháp, ảnh kiểm tra bố cục và lần đóng gói thử. |
| `Cuc_bo/test-results/`, `Cuc_bo/.playwright-mcp/` | Trạng thái lần chạy Playwright cũ và nhật ký trình duyệt. |

Trên máy làm việc, `Cuc_bo/DANH_MUC.json` ghi đường dẫn cũ, đường dẫn mới, dung lượng và mã SHA-256 tại thời điểm di chuyển. Các đường dẫn trong đó được tính từ gốc DA2. Thư mục `Cuc_bo/` chỉ lưu tại máy.
