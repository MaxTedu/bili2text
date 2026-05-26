from bili2text.main import app
import sys
import io
import os

if sys.platform == "win32":
    import ctypes
    kernel32 = ctypes.windll.kernel32
    kernel32.SetConsoleCP(65001)       # 设置控制台输入代码页
    kernel32.SetConsoleOutputCP(65001)  # 设置控制台输出代码页（关键）
    
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    os.environ["PYTHONIOENCODING"] = "utf-8"
    
if __name__ == "__main__":
    app()