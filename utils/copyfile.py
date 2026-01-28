import sys
import os
import subprocess

class UniversalClipboard:
    @staticmethod
    def copy_file(file_path):
        """
        跨平台将文件对象复制到剪贴板
        :param file_path: 文件的绝对路径或相对路径
        :return: Boolean (是否成功)
        """
        # 获取绝对路径，防止因路径错误导致复制失败
        abs_path = os.path.abspath(file_path)
        
        if not os.path.exists(abs_path):
            print(f"❌ [Clipboard] 错误：文件不存在 -> {abs_path}")
            return False

        platform = sys.platform
        
        try:
            if platform.startswith('win'):
                return UniversalClipboard._copy_win(abs_path)
            elif platform.startswith('darwin'):
                return UniversalClipboard._copy_mac(abs_path)
            elif platform.startswith('linux'):
                return UniversalClipboard._copy_linux(abs_path)
            else:
                print(f"❌ 不支持的操作系统: {platform}")
                return False
        except Exception as e:
            print(f"❌ 复制文件异常: {e}")
            return False

    @staticmethod
    def _copy_win(file_path):
        # Windows: 使用 PowerShell (无需额外安装pywin32，兼容性最好)
        cmd = f'PowerShell -Command "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Clipboard]::SetFileDropList({{\'{file_path}\'}})"'
        subprocess.run(cmd, shell=True, check=True)
        return True

    @staticmethod
    def _copy_mac(file_path):
        # macOS: 使用 AppleScript
        script = f'set the clipboard to (POSIX file "{file_path}")'
        subprocess.run(['osascript', '-e', script], check=True)
        return True

    @staticmethod
    def _copy_linux(file_path):
        # Linux: 使用 xclip
        uri = f"file://{file_path}"
        p = subprocess.Popen(
            ['xclip', '-selection', 'clipboard', '-t', 'text/uri-list', '-i'], 
            stdin=subprocess.PIPE
        )
        p.communicate(input=uri.encode('utf-8'))
        return p.returncode == 0