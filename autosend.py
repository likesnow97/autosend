import json
import time
import os
import sys
import pyautogui as pg
import pyperclip
from datetime import datetime

# 引入自定义的剪贴板工具
from utils.copyfile import UniversalClipboard

# === 配置区域 ===
# 微信唤醒快捷键 (Windows默认 Ctrl+Alt+W, Mac通常需自定义)
sysinfo=sys.platform


# 自动识别当前系统的粘贴键 (Mac用command, Win用ctrl)

if sysinfo == 'darwin':
    PASTE_KEY = 'command'
    AROUSE1='command'
    AROUSE2='shift'
else:
    PASTE_KEY ='ctrl'
    AROUSE1='ctrl'
    AROUSE2='alt'


# 路径配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # 当前脚本所在目录
IMG_DIR = os.path.join(BASE_DIR, 'img')               # 图片文件夹路径
JSON_FILE = os.path.join(BASE_DIR, 'tasks.json')      # 任务文件路径

# 安全设置：鼠标移动到屏幕左上角可强制终止脚本
pg.FAILSAFE = True 

def load_pending_tasks():
    """读取 JSON 并返回未完成的任务"""
    if not os.path.exists(JSON_FILE):
        print("❌ 未找到 tasks.json 文件")
        return []
    
    try:
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            tasks = json.load(f)
        return tasks
    except json.JSONDecodeError:
        print("❌ JSON 文件格式错误，请检查逗号或引号")
        return []

def mark_task_done(task_id):
    """回写 JSON 标记完成"""
    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        tasks = json.load(f)
    
    for t in tasks:
        if t['id'] == task_id:
            t['status'] = 'done'
            t['sent_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
    with open(JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)

def perform_send(target, text, image_names):
    """执行发送逻辑"""
    print(f"\n🚀 开始执行任务 -> 发送给 [{target}]")
    
    print("   -> 正在唤醒微信...")
    
    # 1. 按下修饰键 (不松手)
    pg.keyDown(AROUSE1)
    pg.keyDown(AROUSE2)
    
    # 2. 给系统一点反应时间 (关键细节)
    time.sleep(0.2) 
    
    # 3. 按一下 'w'
    pg.press('w')
    
    # 4. 再次等待确保信号被接收
    time.sleep(0.2)
    
    # 5. 松开修饰键 (倒序松开是个好习惯)
    pg.keyUp(AROUSE2)
    pg.keyUp(AROUSE1)
    # === 修改结束 ===

    time.sleep(1) 

    pg.hotkey(AROUSE1, 'f')

    time.sleep(0.5)
    
    pyperclip.copy(target)
    pg.hotkey(PASTE_KEY, 'v')
    time.sleep(1.0)          # 等待搜索结果出现
    pg.press('enter') # 进入聊天窗口
    time.sleep(0.5)

    # 定位消息框
    pg.click(x=560,y=880)

    # 3. 发送文本
    if text:
        pyperclip.copy(text)
        pg.hotkey(PASTE_KEY, 'v')
        time.sleep(0.5)
        pg.press('enter') # 发送文本
        time.sleep(0.5)

    # 4. 发送图片
    for img_name in image_names:
        # 拼接图片的完整路径
        full_img_path = os.path.join(IMG_DIR, img_name)
        
        print(f"   -> 处理图片: {img_name}")
        # 调用我们的 utils 工具
        if UniversalClipboard.copy_file(full_img_path):
            time.sleep(0.5) # 等待剪贴板写入
            pg.hotkey(PASTE_KEY, 'v')
            time.sleep(1.0) # 等待图片预览加载 (大图需要更久)
            pg.press('enter')
            time.sleep(1.0) # 防止发太快
        else:
            print(f"   ⚠️ 跳过，文件可能不存在")

    print(f"✅ 发送完毕！")

def main():
    print(f"📂 工作目录: {BASE_DIR}")
    print(f"📂 图片目录: {IMG_DIR}")
    print("⏳ 监控服务启动... (按 Ctrl+C 退出)")
    screen_width, screen_height = pg.size()
    pg.click(screen_width - 10, screen_height // 2)

    while True:
        # 获取 年-月-日 时:分 (必须与 JSON 中的格式完全一致)
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        tasks = load_pending_tasks()

        pending_count = sum(1 for t in tasks if t['status'] == 'pending')
        
        if pending_count == 0:
            break  # 直接跳出 while True 循环，程序结束

        task_triggered = False
        
        for task in tasks:
            if task['status'] == 'pending': #and task['time'] == current_time:
                task_triggered = True
                perform_send(task['target'], task['text'], task['images'])
                mark_task_done(task['id'])
        
        if task_triggered:
            print("💤 任务完成，暂停 5 秒避免重复触发...")
            time.sleep(5)
        else:
            time.sleep(5) # 每5秒检查一次时间

    print("\n🎉 检测到所有任务均已执行完毕 (All Done)。")
    print("👋 无剩余任务，脚本自动退出。")

if __name__ == "__main__":
    main()