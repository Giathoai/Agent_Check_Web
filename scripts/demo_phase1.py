import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.browser import navigate_tool, click_element_tool, input_text_tool, take_screenshot_tool, _global_browser
import time

def run_demo():
    print("--- Starting Phase 1 Demo ---")
    
    # Mở trình duyệt thông qua Manager
    _global_browser.start()
    
    # 1. Truy cập vào trang Wikipedia tiếng Việt
    print("\n1. Navigating to Wikipedia...")
    res = navigate_tool.invoke({"url": "https://vi.wikipedia.org/"})
    print(res)
    time.sleep(2) # Đợi trang tải xong hẳn
    
    # 2. Chụp ảnh màn hình toàn trang
    print("\n2. Taking initial screenshot...")
    res = take_screenshot_tool.invoke({"save_path": "outputs/screenshots/wiki_home.png", "full_page": False})
    print(res)
    
    # 3. Input text vào ô tìm kiếm (Giả sử tọa độ ô tìm kiếm ở góc trên phải, ta dùng click và input - tuy nhiên trên wiki có ID rõ ràng. 
    # Nhưng vì yêu cầu là click(x,y) và input(x,y) nên ta giả lập một tọa độ tương đối.
    # Tọa độ này có thể thay đổi tùy độ phân giải màn hình, ở đây dùng tạm một giá trị xấp xỉ).
    # Wikipedia search bar usually around x=800, y=30 on 1280x720 (or something similar depending on the exact layout).
    # Để chắc chắn không bị click ra ngoài, ta cứ thử click vào khoảng giữa trang.
    # Hoặc ta click vào logo Wikipedia (thường ở góc trái trên).
    print("\n3. Testing click and input...")
    # Click vào giữa màn hình
    res = click_element_tool.invoke({"x": 600, "y": 400})
    print(res)
    time.sleep(1)
    
    # Thử nhập text vào tọa độ đó (nếu đó là input thì sẽ nhận, nếu không thì ko sao)
    res = input_text_tool.invoke({"x": 600, "y": 400, "text": "Testing Playwright input"})
    print(res)
    time.sleep(2)
    
    # Chụp ảnh sau khi thao tác
    print("\n4. Taking second screenshot...")
    res = take_screenshot_tool.invoke({"save_path": "outputs/screenshots/wiki_after_action.png", "full_page": False})
    print(res)
    
    # Đóng trình duyệt
    print("\n5. Closing browser...")
    _global_browser.close()
    print("--- Demo Finished ---")

if __name__ == "__main__":
    run_demo()
