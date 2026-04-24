# Lộ Trình Xây Dựng Hệ Thống AI Testing Agent

---

## Phase 1: Xây dựng nền tảng và Tương tác trình duyệt (Tuần 1 - 2)

**Mục tiêu:** Thiết lập môi trường, kết nối API và xây dựng công cụ để AI có thể tương tác vật lý với website.

- **Thiết lập môi trường:** Cài đặt Python và các thư viện cần thiết (LangChain, LangGraph, OpenAI/Anthropic/Google SDK).
- **Web Automation Engine:** Tích hợp Playwright hoặc Selenium (ưu tiên Playwright vì tốc độ nhanh và hỗ trợ tốt việc chụp ảnh màn hình/DOM snapshot).
- **Xây dựng Tool API:** Tạo các hàm cơ bản mà Agent có thể gọi (Tool calling/Function calling):
  - `navigate(url)`: Truy cập trang.
  - `click_element(x, y)`: Click vào tọa độ.
  - `input_text(x, y, text)`: Nhập dữ liệu vào ô text.
  - `take_screenshot()`: Chụp ảnh màn hình toàn trang hoặc vùng hiển thị.

---

## Phase 2: Xây dựng Module Nhận thức (Perception & Vision) (Tuần 3 - 4)

**Mục tiêu:** Giúp hệ thống "nhìn" và hiểu giao diện UI/UX thông qua VLM. Đây là bước cốt lõi để xác định tọa độ tương tác.

- **Tích hợp VLM:** Xây dựng module gọi API các model đa phương thức (như Gemini 1.5 Pro, GPT-4o, Claude 3.5 Sonnet).
- **Trích xuất Tọa độ (Bounding Box):**
  - **Phương pháp 1 (Set-of-Mark Prompting):** Dùng script để vẽ các hộp số (number tags) đè lên các element tương tác được trên ảnh chụp màn hình trước khi gửi cho VLM. VLM chỉ cần trả về con số tương ứng.
  - **Phương pháp 2 (DOM + Vision):** Kết hợp việc đọc cây DOM (lọc các thẻ `button`, `input`, `a`) và đối chiếu với ảnh chụp để tính toán chính xác tọa độ $(x, y)$.
- **Xử lý "Reasoning Gap":** Thiết lập cơ chế fallback. Nếu model nhận diện sai tọa độ hoặc element bị ẩn, hệ thống tự động cuộn trang (scroll) hoặc yêu cầu VLM phân tích lại ở góc nhìn hẹp hơn.

---

## Phase 3: Phát triển Core Agents và Logic Lập kế hoạch (Tuần 5 - 6)

**Mục tiêu:** Thiết kế các Agent chuyên biệt và ghép nối chúng thành một quy trình Plan → Act → Validate hoàn chỉnh.

- **Planner Agent:** Nhận yêu cầu kiểm thử ở mức high-level (VD: *"Test chức năng đăng nhập với sai mật khẩu"*) và phân rã thành các bước tuần tự (Step 1: Tìm nút Login, Step 2: Nhập user, v.v.).
- **Action/Execution Agent:** Nhận từng task nhỏ từ Planner, gọi module Vision ở Phase 2 để tìm vị trí, sau đó thực thi các lệnh click/nhập text thông qua Playwright.
- **Validator Agent:** Sau mỗi hành động của Action Agent, Validator sẽ chụp lại màn hình và đánh giá trạng thái hiện tại so với mục tiêu (Goal). Nếu thất bại, nó báo lỗi về Planner để lên kế hoạch lại (Re-plan).

---

## Phase 4: Sinh kịch bản và Báo cáo tự động (Tuần 7 - 8)

**Mục tiêu:** Đóng gói tính năng đầu cuối (End-to-End) của dự án.

- **Scenario Generator Agent:** Đọc tài liệu yêu cầu (Requirements/PRD) hoặc quét sơ bộ qua toàn bộ website để tự động sinh ra file danh sách các test case (Happy path, Edge cases).
- **Reporting Module:** Xây dựng hệ thống ghi log chi tiết cho từng session:
  - Ghi lại hội thoại giữa các agents.
  - Lưu lại ảnh chụp màn hình ở các bước lỗi.
  - Tổng hợp tỷ lệ Pass/Fail.
- **Backend API** *(Tùy chọn)*: Đóng gói toàn bộ hệ thống bằng FastAPI để nhận request chạy test và trả về file báo cáo JSON/HTML.

---

## Phase 5: Tối ưu hóa và Đánh giá (Tuần 9 - 10)

**Mục tiêu:** Giảm thiểu độ trễ, tiết kiệm chi phí gọi API và tăng độ ổn định.

- **Tối ưu Prompt & Context Window:** Cắt giảm các DOM node không cần thiết hoặc nén ảnh độ phân giải vừa đủ trước khi gửi cho LLM/VLM để giảm token.
- **Benchmarking:** Chạy thử nghiệm trên các website có độ phức tạp khác nhau (ví dụ: các trang web có nhiều dynamic content, popup) để đánh giá khả năng xử lý của hệ thống.