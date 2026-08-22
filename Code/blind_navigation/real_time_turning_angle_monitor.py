#完整版上位机角度测试,带有刷新功能
import LuMoSDKClient
import tkinter as tk
import math
import threading
import time

# ========== 添加线程锁 ==========
angle_lock = threading.Lock()
current_angle = 0.0
zero_offset = 0.0
running = True

DIRECTIONS = [
    {"name": "前", "angle": 0, "range": 10},
    {"name": "左前", "angle": 45, "range": 10},
    {"name": "左", "angle": 90, "range": 10},
    {"name": "左后", "angle": 135, "range": 10},
    {"name": "后", "angle": 180, "range": 10},
    {"name": "右后", "angle": -135, "range": 10},
    {"name": "右", "angle": -90, "range": 10},
    {"name": "右前", "angle": -45, "range": 10},
]

def fetch_motion_data():
    """数据采集线程"""
    global current_angle, running
    try:
        LuMoSDKClient.Init()
        LuMoSDKClient.Connnect("127.0.0.1")
        print("已连接动捕服务器")
        while running:
            frame = LuMoSDKClient.ReceiveData(0)
            if frame:
                for rigid in frame.rigidBodys:
                    if rigid.IsTrack:
                        # 写入时加锁
                        with angle_lock:
                            current_angle = rigid.eulerAngle.Z
                        # 指针实时更新
                        app.update_pointer_position()
    except Exception as e:
        print(f"数据采集错误: {e}")
    finally:
        LuMoSDKClient.Close()
        print("动捕连接已关闭")

class DirectionPointer:
    def __init__(self, root):
        self.root = root
        self.root.title("盲人导航 - 方向指示器")
        self.root.geometry("500x750")  # 增加高度以容纳新按钮
        self.root.configure(bg='#1e1e2e')
        
        self.canvas_size = 400
        self.center = self.canvas_size // 2
        self.radius = 180
        
        self.canvas = tk.Canvas(
            root, width=self.canvas_size, height=self.canvas_size,
            bg='#2d2d3a', highlightthickness=0
        )
        self.canvas.pack(pady=20)
        
        self.draw_compass()
        
        self.pointer = self.canvas.create_line(
            self.center, self.center, self.center, self.center - self.radius,
            fill='#ff6b6b', width=5, capstyle=tk.ROUND
        )
        
        self.canvas.create_oval(
            self.center - 8, self.center - 8,
            self.center + 8, self.center + 8,
            fill='#ff6b6b', outline='white', width=2
        )
        
        self.angle_label = tk.Label(root, text="0.0°", font=('Arial', 48, 'bold'),
                                    fg='#ff6b6b', bg='#1e1e2e')
        self.angle_label.pack(pady=10)
        
        self.raw_label = tk.Label(root, text="原始: 0.0°", font=('Arial', 12),
                                  fg='#88c0ff', bg='#1e1e2e')
        self.raw_label.pack()
        
        self.direction_hint = tk.Label(root, text="", font=('Arial', 32, 'bold'),
                                       fg='#4caf50', bg='#1e1e2e')
        self.direction_hint.pack(pady=20)
        
        button_frame = tk.Frame(root, bg='#1e1e2e')
        button_frame.pack(pady=10)
        
        self.zero_button = tk.Button(button_frame, text="设置当前为前方",
                                     font=('Arial', 14), bg='#4caf50', fg='white',
                                     command=self.set_zero, relief=tk.FLAT, padx=20, pady=8)
        self.zero_button.pack(side=tk.LEFT, padx=10)
        
        self.reset_button = tk.Button(button_frame, text="恢复原始角度",
                                      font=('Arial', 14), bg='#ff6b6b', fg='white',
                                      command=self.reset_zero, relief=tk.FLAT, padx=20, pady=8)
        self.reset_button.pack(side=tk.LEFT, padx=10)
        
        # ========== 新增刷新按钮 ==========
        self.refresh_button = tk.Button(root, text="刷新连接",
                                        font=('Arial', 12), bg='#88c0ff', fg='#1e1e2e',
                                        command=self.refresh_connection, relief=tk.FLAT, padx=15, pady=5)
        self.refresh_button.pack(pady=5)
        # =================================
        
        self.status_label = tk.Label(root, text="等待数据...", font=('Arial', 10),
                                     fg='#88c0ff', bg='#1e1e2e')
        self.status_label.pack(pady=10)
        
        # 缓存变量
        self.last_display_angle = 0.0
        self.last_direction = None
        
        # 启动低频更新（20Hz）
        self.start_low_freq_update()
    
    def draw_compass(self):
        """绘制表盘"""
        self.canvas.create_oval(
            self.center - self.radius, self.center - self.radius,
            self.center + self.radius, self.center + self.radius,
            outline='#88c0ff', width=2
        )
        
        # 绘制方向区域
        for dir_info in DIRECTIONS:
            angle = dir_info["angle"]
            range_deg = dir_info["range"]
            
            start_angle = 90 - (angle + range_deg)
            extent = range_deg * 2
            
            self.canvas.create_arc(
                self.center - self.radius, self.center - self.radius,
                self.center + self.radius, self.center + self.radius,
                start=start_angle, extent=extent,
                outline='#4caf50', width=4, style=tk.ARC
            )
        
        # 表盘文字
        positions = [
            (0, "前"),
            (-45, "左前"),
            (-90, "左"),
            (-135, "左后"),
            (180, "后"),
            (135, "右后"),
            (90, "右"),
            (45, "右前"),
        ]
        
        for angle_deg, text in positions:
            rad = math.radians(angle_deg - 90)
            x = self.center + (self.radius - 35) * math.cos(rad)
            y = self.center + (self.radius - 35) * math.sin(rad)
            
            x1 = self.center + (self.radius - 15) * math.cos(rad)
            y1 = self.center + (self.radius - 15) * math.sin(rad)
            x2 = self.center + (self.radius - 5) * math.cos(rad)
            y2 = self.center + (self.radius - 5) * math.sin(rad)
            width = 3 if abs(angle_deg) % 90 == 0 else 1
            self.canvas.create_line(x1, y1, x2, y2, fill='#88c0ff', width=width)
            
            self.canvas.create_text(x, y, text=text, fill='#88c0ff', font=('Arial', 12, 'bold'))
    
    def refresh_connection(self):
            """刷新：重置数据缓存，不清连接"""
            global current_angle
            
            self.status_label.config(text="正在刷新...")
            
            # 只重置角度数据，不动连接
            with angle_lock:
                current_angle = 0.0
            
            # 重置界面显示
            self.angle_label.config(text="0.0°")
            self.direction_hint.config(text="")
            self.canvas.coords(self.pointer, self.center, self.center, self.center, self.center - self.radius)
            
            self.status_label.config(text="刷新完成")
            self.root.after(2000, lambda: self.status_label.config(text="实时追踪中" if current_angle != 0 else "等待数据..."))
    
    def update_pointer_position(self):
        """实时更新指针位置（由数据线程调用）"""
        global current_angle, zero_offset
        
        # 读取时加锁
        with angle_lock:
            angle = current_angle
        
        display_angle = angle - zero_offset
        display_angle = ((display_angle + 180) % 360) - 180
        
        # 计算指针终点
        rad = math.radians(-display_angle - 90)
        end_x = self.center + self.radius * math.cos(rad)
        end_y = self.center + self.radius * math.sin(rad)
        
        # 更新指针（在GUI线程中执行）
        self.root.after(0, lambda: self.canvas.coords(self.pointer, self.center, self.center, end_x, end_y))
    
    def start_low_freq_update(self):
        """低频更新文字和方向提示（20Hz）"""
        global current_angle, zero_offset
        
        # 读取时加锁
        with angle_lock:
            angle = current_angle
        
        display_angle = angle - zero_offset
        display_angle = ((display_angle + 180) % 360) - 180
        
        # 更新角度数字
        self.angle_label.config(text=f"{display_angle:.1f}°")
        self.raw_label.config(text=f"原始: {angle:.1f}°")
        
        # 更新方向提示
        current_dir = self.get_current_direction(display_angle)
        if current_dir:
            self.direction_hint.config(text=f"✓ {current_dir}", fg='#4caf50')
        else:
            self.direction_hint.config(text="", fg='#4caf50')
        
        # 更新状态
        if self.status_label.cget("text") == "等待数据..." and angle != 0:
            self.status_label.config(text="实时追踪中")
        
        # 每50ms执行一次（20Hz）
        self.root.after(50, self.start_low_freq_update)
    
    def set_zero(self):
        global zero_offset, current_angle
        with angle_lock:
            zero_offset = current_angle
        self.status_label.config(text="已设置当前方向为前方")
        self.zero_button.config(bg='#2e7d32')
        self.root.after(300, lambda: self.zero_button.config(bg='#4caf50'))
    
    def reset_zero(self):
        global zero_offset
        zero_offset = 0.0
        self.status_label.config(text="已恢复原始角度")
        self.reset_button.config(bg='#ff5252')
        self.root.after(300, lambda: self.reset_button.config(bg='#ff6b6b'))
    
    def get_current_direction(self, display_angle):
        for dir_info in DIRECTIONS:
            target = dir_info["angle"]
            range_deg = dir_info["range"]
            diff = abs(display_angle - target)
            if diff > 180:
                diff = 360 - diff
            if diff <= range_deg:
                return dir_info["name"]
        return None

if __name__ == "__main__":
    root = tk.Tk()
    app = DirectionPointer(root)
    
    # 启动数据采集线程
    data_thread = threading.Thread(target=fetch_motion_data, daemon=True)
    data_thread.start()
    
    def on_closing():
        global running
        running = False
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()