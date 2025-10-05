import tkinter as tk
from tkinter import messagebox
import random
import time
import json
import os
from math import sqrt

class MathRainGame:
    def __init__(self):
        # 游戏配置
        self.width = 800
        self.height = 600
        self.block_width = 100
        self.block_height = 40
        self.falling_speed = 100  # 下落速度(毫秒)
        self.difficulty = 1  # 当前难度级别
        self.max_blocks = 8    # 屏幕最大方块数
        self.current_time = 0
        self.target_time = 35  # 目标时间
        self.score = 0
        self.correct_answers = 0
        self.total_answers = 0
        self.accuracy_required = 0.6  # 准确率要求
        self.game_data = {"unlocked_levels": [1], "level_scores": {}}
        
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("快算降雨 - 心算训练")
        self.root.geometry(f"{self.width}x{self.height}")
        self.root.protocol("WM_DELETE_WINDOW", self.save_game_data)
        
        # 加载游戏数据
        self.load_game_data()
        
        # 颜色配置
        self.colors = ["#FF6B6B", "#4ECDC4", "#FFE66D", "#1A535C"]
        
        # 状态标识
        self.game_running = False
        self.game_ended = False
        
        # 初始化界面
        self.show_menu()
        
        # 启动游戏循环
        self.root.mainloop()
    
    def load_game_data(self):
        """从文件加载游戏数据"""
        try:
            if os.path.exists("math_game_data.json"):
                with open("math_game_data.json", "r") as f:
                    self.game_data = json.load(f)
        except:
            self.game_data = {"unlocked_levels": [1], "level_scores": {}}
    
    def save_game_data(self, exit=False):
        """保存游戏数据到文件"""
        try:
            with open("math_game_data.json", "w") as f:
                json.dump(self.game_data, f)
            if exit:
                self.root.destroy()
        except Exception as e:
            print(f"保存数据失败: {e}")
             
    
    def unlock_level(self, level):
        """解锁关卡"""
        if level not in self.game_data["unlocked_levels"]:
            self.game_data["unlocked_levels"].append(level)
            self.save_game_data()
    
    def show_menu(self):
        """显示主菜单"""
        # 清除现有界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 设置状态
        self.game_running = False
        self.game_ended = False
        
        # 菜单标题
        self.menu_frame = tk.Frame(self.root)
        self.menu_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = tk.Label(self.menu_frame, text="快算降雨", font=("Arial", 32, "bold"))
        title_label.pack(pady=20)
        
        # 分页系统
        self.current_page = 1
        self.max_pages = 1  # 根据关卡数量计算页数
        
        # 关卡选择
        levels_frame = tk.Frame(self.menu_frame, name="levels_frame")
        levels_frame.pack(pady=20)
        
        # 翻页按钮
        page_frame = tk.Frame(self.menu_frame)
        page_frame.pack()
        
        prev_btn = tk.Button(page_frame, text="上一页", command=self.prev_page)
        prev_btn.pack(side=tk.LEFT, padx=10)
        
        next_btn = tk.Button(page_frame, text="下一页", command=self.next_page)
        next_btn.pack(side=tk.LEFT, padx=10)

        # 添加退出按钮（底部居中）
        exit_frame = tk.Frame(self.menu_frame)
        exit_frame.pack(pady=30)
        
        exit_btn = tk.Button(exit_frame, text="退出游戏", 
                            command=self.on_exit_confirmation,
                            bg="#ff6b6b", fg="white", 
                            font=("Arial", 12, "bold"),
                            width=15, height=2)
        exit_btn.pack()
    
    
        self.update_level_buttons()
    

    def on_exit_confirmation(self):
        """退出确认对话框"""
        if messagebox.askokcancel("退出游戏", "确定要退出游戏吗？"):
            self.save_game_data()
            self.root.destroy()
    def prev_page(self):
        """上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self.update_level_buttons()
    
    def next_page(self):
        """下一页"""
        self.current_page += 1
        self.update_level_buttons()
    
    def update_level_buttons(self):
        """更新关卡按钮显示"""
        # 清除旧按钮
        for child in self.menu_frame.winfo_children():
            if child.winfo_name() == "levels_frame":
                child.destroy()
        
        levels_frame = tk.Frame(self.menu_frame, name="levels_frame")
        levels_frame.pack(pady=20)
        
        # 计算本页显示的关卡范围
        start_level = (self.current_page - 1) * 16 + 1
        end_level = min(start_level + 15, 999)  # 最多999关
        
        # 创建关卡按钮 (4x4网格)
        row, col = 0, 0
        for level in range(start_level, end_level + 1):
            level_btn = tk.Button(levels_frame, text=f"关卡 {level}", 
                                 width=15, height=3,
                                 font=("Arial", 12),
                                 state=tk.NORMAL if level in self.game_data["unlocked_levels"] else tk.DISABLED,
                                 command=lambda l=level: self.start_game(l))
            level_btn.grid(row=row, column=col, padx=10, pady=10)
            col += 1
            if col >= 4:
                col = 0
                row += 1
    
    def start_game(self, level):
        """开始游戏"""
        # 设置游戏运行状态
        self.game_running = True
        self.game_ended = False
        self.level = level
        
        # 清除现有界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 游戏区域
        self.game_frame = tk.Frame(self.root)
        self.game_frame.pack(fill=tk.BOTH, expand=True)
        
        # 信息面板
        info_frame = tk.Frame(self.game_frame, name="info_frame")
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.score_label = tk.Label(info_frame, text=f"得分: {self.score}", font=("Arial", 12))
        self.score_label.pack(side=tk.LEFT, padx=10)
        
        self.time_label = tk.Label(info_frame, text=f"剩余时间: {self.current_time}/{self.target_time}", font=("Arial", 12))
        self.time_label.pack(side=tk.LEFT, padx=10)
        
        self.accuracy_label = tk.Label(info_frame, text=f"准确率要求: {self.accuracy_required*100}%", font=("Arial", 12))
        self.accuracy_label.pack(side=tk.LEFT, padx=10)
        
        # 下落区域
        self.canvas = tk.Canvas(self.game_frame, bg="white", name="game_canvas")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 输入区域
        input_frame = tk.Frame(self.game_frame)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.input_var = tk.StringVar()
        entry = tk.Entry(input_frame, textvariable=self.input_var, font=("Arial", 14))
        entry.pack(fill=tk.X, expand=True)
        entry.bind("<Return>", self.check_answer)
        entry.focus_set()
        
        # 按钮区域
        btn_frame = tk.Frame(self.game_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        menu_btn = tk.Button(btn_frame, text="返回菜单", command=self.show_menu)
        menu_btn.pack(side=tk.LEFT, padx=10)
        
        restart_btn = tk.Button(btn_frame, text="重新开始", command=lambda: self.start_game(self.level))
        restart_btn.pack(side=tk.LEFT, padx=10)
        
        # 初始化游戏状态
        self.score = 0
        self.correct_answers = 0
        self.total_answers = 0
        self.current_time = self.target_time
        self.blocks = []
        self.last_block_time = time.time()
        self.last_creation_time = time.time()
        
        # 根据关卡设置难度
        self.set_difficulty(level)
        
        # 启动游戏循环
        self.update()
    
    def set_difficulty(self, level):
        """根据关卡设置难度参数"""
        # 每5关增加一个数字位数
        digit_level = min((level - 1) // 5 + 1, 3)  # 1-5关: 1位数, 6-10: 2位数...
        
        # 计算数字个数 (2-6)
        numbers_count = min(2 + (level - 1) // 2, 6)
        
        # 倒计时 (35-60秒)
        self.target_time = max(60 - max(0, 60 - level * 0.5), 35)
        
        # 准确率要求 (60%-100%)
        self.accuracy_required = min(0.6 + (level - 1) * 0.02, 1.0)
        
        # 保存难度参数
        self.digit_level = digit_level
        self.numbers_count = numbers_count
        self.falling_speed = max(10, 150 - level * 2)  # 下落速度随难度增加
        
        # 更新界面显示
        if hasattr(self, 'accuracy_label'):
            self.accuracy_label.config(text=f"准确率要求: {self.accuracy_required*100:.0f}%")
            self.time_label.config(text=f"剩余时间: {self.current_time:.1f}/{self.target_time}")
    
    def generate_math_expression(self):
        """生成数学表达式 - 确保结果为正"""
        # 根据难度确定数字范围
        min_num = 10 ** (self.digit_level - 1)
        max_num = (10 ** self.digit_level) - 1
        
        while True:
            # 生成表达式
            numbers = [random.randint(min_num, max_num) for _ in range(self.numbers_count)]
            expression = f"{numbers[0]}"
            total = numbers[0]
            
            for i in range(1, len(numbers)):
                if random.random() < 0.5:
                    expression += f" - {numbers[i]}"
                    total -= numbers[i]
                else:
                    expression += f" + {numbers[i]}"
                    total += numbers[i]
            
            # 确保结果为正数
            if total > 0:
                return expression, total
            # 如果结果为负数，重新生成
    
    def create_block(self):
        """创建新的方块 - 每秒钟最多一个"""
        if len(self.blocks) < self.max_blocks and time.time() - self.last_creation_time > 1.0:
            x = random.randint(0, self.width - self.block_width)
            expression, result = self.generate_math_expression()
            
            block = {
                'id': None,
                'x': x,
                'y': 0,
                'expression': expression,
                'result': result,
                'color': random.choice(self.colors)
            }
            
            self.blocks.append(block)
            self.last_creation_time = time.time()
    
    def move_blocks(self):
        """移动所有方块"""
        # 清除所有旧方块
        self.canvas.delete("all")
        
        now = time.time()
        time_passed = now - self.last_block_time
        speed = self.falling_speed
        
        block_height = self.block_height
        max_y = self.height
        
        # 移除移出屏幕的方块
        for block in self.blocks[:]:
            if block['y'] >= max_y:
                self.blocks.remove(block)
                self.total_answers += 1
                continue
            
            # 移动方块
            block['y'] += time_passed * (max_y / (max_y / block_height * (speed / 100)))
            
            # 绘制方块
            fill = block['color']
            
            # 方块消失效果
            if block['y'] + block_height > max_y - 20:
                # 接近底部时透明度变化
                ratio = (max_y - block['y']) / block_height
                alpha = min(0.7, max(0.1, ratio))
                fill = self.adjust_alpha(fill, alpha)
            
            block['id'] = self.canvas.create_rectangle(
                block['x'], 
                block['y'], 
                block['x'] + self.block_width, 
                block['y'] + block_height,
                fill=fill,
                outline="black"
            )
            
            # 绘制表达式文本
            self.canvas.create_text(
                block['x'] + self.block_width // 2,
                block['y'] + block_height // 2,
                text=block['expression'],
                font=("Arial", 10, "bold"),
                fill="black"
            )
        
        self.last_block_time = now
    
    def adjust_alpha(self, color, alpha):
        """调整颜色透明度"""
        r = int(int(color[1:3], 16))
        g = int(int(color[3:5], 16))
        b = int(int(color[5:7], 16))
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def check_answer(self, event=None):
        """检查输入的答案"""
        if not self.game_running or self.game_ended:
            return
            
        user_input = self.input_var.get().strip()
        if not user_input:
            return
        
        # 验证输入是否为数字
        try:
            answer = int(user_input)
        except ValueError:
            self.input_var.set("")
            return
        
        # 在方块的答案中查找匹配
        block_found = None
        for block in self.blocks:
            if block['result'] == answer:
                block_found = block
                break
        
        if block_found:
            # 移除方块并添加得分
            self.blocks.remove(block_found)
            self.score += 10 * self.digit_level * self.numbers_count
            self.correct_answers += 1
            self.total_answers += 1
            
            # 方块消失特效
            self.create_explosion(block_found['x'] + self.block_width // 2, 
                                 block_found['y'] + self.block_height // 2,
                                 block_found['color'])
        
        self.score_label.config(text=f"得分: {self.score}")
        self.input_var.set("")
    
    def create_explosion(self, x, y, color):
        """创建粒子爆炸效果"""
        particles = []
        for _ in range(15):
            particles.append({
                'x': x,
                'y': y,
                'vx': random.uniform(-5, 5),
                'vy': random.uniform(-5, 5),
                'size': random.randint(3, 8),
                'life': 1.0,
                'color': color
            })
        
        def update_explosion():
            if not self.game_running or self.game_ended:
                return
                
            # 移除粒子
            self.canvas.delete("explosion")
            
            new_particles = []
            for p in particles:
                if p['life'] > 0:
                    # 更新粒子位置
                    p['x'] += p['vx']
                    p['y'] += p['vy']
                    p['life'] -= 0.05
                    
                    # 绘制粒子
                    alpha = p['life']
                    color = self.adjust_alpha(p['color'], alpha)
                    self.canvas.create_oval(
                        p['x'] - p['size'],
                        p['y'] - p['size'],
                        p['x'] + p['size'],
                        p['y'] + p['size'],
                        fill=color,
                        outline="",
                        tags="explosion"
                    )
                    new_particles.append(p)
            
            # 继续动画
            if new_particles and self.game_running and not self.game_ended:
                self.root.after(30, update_explosion)
        
        # 开始粒子动画
        update_explosion()
    
    def update(self):
        """更新游戏状态"""
        # 检查游戏是否仍在运行
        if not self.game_running or self.game_ended:
            return
            
        # 更新倒计时
        self.current_time -= 0.1
        if self.current_time <= 0:
            self.end_game()
            return
        
        # 安全更新UI控件
        try:
            self.time_label.config(text=f"剩余时间: {self.current_time:.1f}/{self.target_time}")
        except:
            # 控件已被销毁，直接返回
            self.game_running = False
            return
        
        # 创建新方块 - 每秒最多创建一个
        self.create_block()
        
        # 移动方块
        self.move_blocks()
        
        # 继续游戏循环
        self.root.after(100, self.update)
    
    def end_game(self):
        """游戏结束处理"""
        self.game_running = False
        self.game_ended = True
        
        # 计算准确率
        accuracy = self.correct_answers / self.total_answers if self.total_answers > 0 else 0
        passed = accuracy >= self.accuracy_required
        
        # 解锁下一关
        if passed and self.level not in self.game_data["level_scores"] or \
           self.score > self.game_data["level_scores"].get(self.level, 0):
            self.game_data["level_scores"][self.level] = self.score
        
        # 如果通过当前关卡，解锁下一关
        if passed and (self.level + 1) not in self.game_data["unlocked_levels"]:
            self.game_data["unlocked_levels"].append(self.level + 1)
        
        # 保存游戏进度
        self.save_game_data()
        
        # 创建结果面板
        self.result_frame = tk.Frame(self.root, bd=5, relief=tk.RIDGE, bg="#f0f0f0")
        self.result_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=400, height=300)
        
        # 结果标题
        title = tk.Label(self.result_frame, text="游戏结束", font=("Arial", 24, "bold"), bg="#f0f0f0")
        title.pack(pady=10)
        
        # 结果信息
        info_frame = tk.Frame(self.result_frame, bg="#f0f0f0")
        info_frame.pack(pady=10)
        
        tk.Label(info_frame, text=f"最终得分: {self.score}", font=("Arial", 14), bg="#f0f0f0").pack(pady=5)
        tk.Label(info_frame, text=f"准确率: {accuracy*100:.1f}%", font=("Arial", 14), bg="#f0f0f0").pack(pady=5)
        
        # 结果显示
        result_color = "green" if passed else "red"
        tk.Label(self.result_frame, text="通关成功!" if passed else "未通关", 
                font=("Arial", 18, "bold"), fg=result_color, bg="#f0f0f0").pack(pady=10)
        
        # 按钮区域
        btn_frame = tk.Frame(self.result_frame, bg="#f0f0f0")
        btn_frame.pack(pady=20)
        
        def back_to_menu():
            self.result_frame.destroy()
            self.show_menu()
            
        def play_again():
            self.result_frame.destroy()
            self.start_game(self.level)
        
        def next_level():
            next_level = self.level + 1
            self.result_frame.destroy()
            self.start_game(next_level)
        
        menu_btn = tk.Button(btn_frame, text="返回菜单", command=back_to_menu, width=10)
        menu_btn.pack(side=tk.LEFT, padx=10)
        
        replay_btn = tk.Button(btn_frame, text="再玩一次", command=play_again, width=10)
        replay_btn.pack(side=tk.LEFT, padx=10)
        
        # 如果解锁了下一关，显示下一关按钮
        if passed and (self.level + 1) in self.game_data["unlocked_levels"]:
            next_btn = tk.Button(btn_frame, text="下一关", command=next_level, width=10)
            next_btn.pack(side=tk.LEFT, padx=10)

# 启动游戏
if __name__ == "__main__":
    game = MathRainGame()
