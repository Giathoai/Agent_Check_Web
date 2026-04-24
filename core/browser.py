import base64
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext

class BrowserManager:
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.playwright = None
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.page: Page = None

    def start(self):
        """Khởi động trình duyệt Playwright."""
        if not self.playwright:
            self.playwright = sync_playwright().start()
        
        if not self.browser:
            self.browser = self.playwright.chromium.launch(headless=self.headless)
            self.context = self.browser.new_context(
                viewport={"width": 1280, "height": 720}
            )
            self.page = self.context.new_page()
        print("Browser started.")

    def close(self):
        """Đóng trình duyệt."""
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        self.page = None
        self.context = None
        self.browser = None
        self.playwright = None
        print("Browser closed.")

    def navigate(self, url: str):
        """Truy cập vào một URL."""
        if not self.page:
            self.start()
        print(f"Navigating to {url}...")
        self.page.goto(url, wait_until="networkidle")

    def click_element(self, x: int, y: int):
        """Click vào tọa độ (x, y) trên trang."""
        if not self.page:
            raise Exception("Browser not started. Call start() or navigate() first.")
        print(f"Clicking at ({x}, {y})...")
        self.page.mouse.click(x, y)

    def input_text(self, x: int, y: int, text: str):
        """Click vào tọa độ (x, y) để focus, sau đó nhập text."""
        if not self.page:
            raise Exception("Browser not started. Call start() or navigate() first.")
        print(f"Typing '{text}' at ({x}, {y})...")
        self.page.mouse.click(x, y)
        # Tùy chọn: Xóa text cũ nếu cần thiết, ví dụ bằng cách select all và backspace
        self.page.keyboard.type(text, delay=50) # delay nhỏ để giả lập người dùng gõ

    def take_screenshot(self, save_path: str = "outputs/screenshots/screenshot.png", full_page: bool = False) -> str:
        """
        Chụp ảnh màn hình.
        Lưu ra file theo save_path và trả về chuỗi base64 của ảnh.
        """
        if not self.page:
            raise Exception("Browser not started. Call start() or navigate() first.")
        
        print(f"Taking screenshot (saved to {save_path})...")
        # Chụp ảnh và lấy dạng bytes trực tiếp
        screenshot_bytes = self.page.screenshot(path=save_path, full_page=full_page)
        
        # Chuyển đổi sang base64
        base64_img = base64.b64encode(screenshot_bytes).decode("utf-8")
        return base64_img

# ---- Cung cấp các wrapper dưới dạng Tool của LangChain ----
from langchain_core.tools import tool

# Chúng ta cần một instance global hoặc truyền qua context, 
# nhưng để đơn giản khi tạo Tool, ta có thể khởi tạo một singleton.
_global_browser = BrowserManager(headless=False)

@tool
def navigate_tool(url: str) -> str:
    """Truy cập trang web thông qua URL."""
    try:
        _global_browser.navigate(url)
        return f"Successfully navigated to {url}"
    except Exception as e:
        return f"Error navigating to {url}: {str(e)}"

@tool
def click_element_tool(x: int, y: int) -> str:
    """Click chuột vào tọa độ (x, y) trên trang web hiện tại."""
    try:
        _global_browser.click_element(x, y)
        return f"Successfully clicked at ({x}, {y})"
    except Exception as e:
        return f"Error clicking at ({x}, {y}): {str(e)}"

@tool
def input_text_tool(x: int, y: int, text: str) -> str:
    """Click chuột vào tọa độ (x, y) và nhập nội dung text vào ô tương ứng."""
    try:
        _global_browser.input_text(x, y, text)
        return f"Successfully inputted text '{text}' at ({x}, {y})"
    except Exception as e:
        return f"Error inputting text: {str(e)}"

@tool
def take_screenshot_tool(save_path: str = "outputs/screenshots/screenshot.png", full_page: bool = False) -> str:
    """Chụp ảnh màn hình trang web hiện tại, lưu vào file và trả về chuỗi base64 của ảnh."""
    try:
        base64_img = _global_browser.take_screenshot(save_path, full_page)
        # Cắt bớt base64 khi log/return để tránh làm nghẽn prompt (trong thực tế có thể trả về dict)
        return f"Screenshot saved to {save_path}. Base64 preview: {base64_img[:50]}..."
    except Exception as e:
        return f"Error taking screenshot: {str(e)}"
