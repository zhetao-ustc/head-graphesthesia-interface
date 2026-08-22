import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import os
import re
from glob import glob
from pathlib import Path

# ==================== 配置参数 ====================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FOLDER = str(PROJECT_ROOT / 'Raw_data' / 'Maze')  # 输入文件夹
OUTPUT_FOLDER = '迷宫实验分析'  # 输出文件夹
SPEED_THRESHOLD = 0.1  # 速度阈值（米/秒）
TARGET_PARTICIPANT = 'BP5'  # 只处理BP5这个参与者

# 创建输出文件夹（虽然不保存，但保持结构一致）
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['lines.linewidth'] = 0.5  # 设置全局线条宽度
plt.rcParams['axes.linewidth'] = 0.5  # 设置坐标轴线宽
plt.rcParams['xtick.major.width'] = 0.5  # 设置刻度线宽度
plt.rcParams['ytick.major.width'] = 0.5  # 设置刻度线宽度


# ==================== 辅助函数 ====================
def parse_filename(filename):
    """解析文件名提取信息"""
    pattern = r'(\d{4})_BP(\d+)_(\w+)_No(\d+)_(\w+)_\d+\.csv'
    match = re.match(pattern, filename)
    if match:
        return {
            'date': match.group(1),
            'participant': f'BP{match.group(2)}',
            'participant_num': int(match.group(2)),
            'exp_type': match.group(3),
            'round': int(match.group(4)),
            'nav_method': match.group(5)
        }
    return None


def process_single_csv(filepath):
    """处理单个CSV文件，返回分析结果"""
    filename = os.path.basename(filepath)
    file_info = parse_filename(filename)
    if file_info is None:
        print(f"警告: 无法解析文件名 {filename}")
        return None

    print(f"  处理: {filename}")

    # 检查是否为特殊文件（需要时间截断）
    is_special_file = (filename == '0409_BP5_maze_No1_helmet_005.csv')

    # 读取数据
    df = pd.read_csv(filepath, skiprows=6)

    # 找到第一个完整帧
    data_columns = [col for col in df.columns if col not in ['Frame', 'Time']]
    all_valid_mask = df[data_columns].notna().all(axis=1)
    first_valid_idx = all_valid_mask.idxmax()
    df = df.loc[first_valid_idx:].reset_index(drop=True)

    # 插值处理缺失数据
    missing_count = df[data_columns].isna().any(axis=1).sum()
    if missing_count > 0:
        df[data_columns] = df[data_columns].interpolate(method='linear', limit_direction='forward')
        df[data_columns] = df[data_columns].ffill().bfill()

    # 提取数据
    time = df['Time'].values

    # 位置数据
    if 'X.1' in df.columns:
        pos_x = df['X.1'].values
        pos_y = df['Y.1'].values
        pos_z = df['Z.1'].values
    else:
        pos_x = df['X.2'].values
        pos_y = df['Y.2'].values
        pos_z = df['Z.2'].values

    # 速度数据
    x_speed = df['XSpeed'].values
    y_speed = df['YSpeed'].values
    z_speed = df['ZSpeed'].values
    speed = df['Speed'].values

    # 单位转换
    x = pos_x / 1000
    y = pos_y / 1000
    z = pos_z / 1000

    # ========== 数据裁剪：根据文件类型选择不同策略 ==========
    if is_special_file:
        # 特殊文件：使用时间截断（15秒到32秒）
        print(f"    特殊文件，使用时间截断: 15s ~ 32s")

        # 找到时间在15秒到32秒之间的索引
        start_idx = np.argmin(np.abs(time - 15.0))  # 最接近15秒的索引
        end_idx = np.argmin(np.abs(time - 32.0))  # 最接近32秒的索引

        # 确保start_idx < end_idx
        if start_idx >= end_idx:
            print(f"    警告: 时间范围无效，使用默认速度阈值")
            # 回退到速度阈值方法
            start_idx = 0
            for i in range(len(speed)):
                if speed[i] >= SPEED_THRESHOLD:
                    start_idx = i
                    break

            end_idx = len(speed)
            for i in range(len(speed) - 1, -1, -1):
                if speed[i] >= SPEED_THRESHOLD:
                    end_idx = i + 1
                    break
        else:
            print(f"    时间截断: {time[start_idx]:.2f}s ~ {time[end_idx - 1]:.2f}s, 共{end_idx - start_idx}个数据点")

    else:
        # 普通文件：使用速度阈值截断
        start_idx = 0
        for i in range(len(speed)):
            if speed[i] >= SPEED_THRESHOLD:
                start_idx = i
                break

        end_idx = len(speed)
        for i in range(len(speed) - 1, -1, -1):
            if speed[i] >= SPEED_THRESHOLD:
                end_idx = i + 1
                break
        print(f"    速度阈值截断: {time[start_idx]:.2f}s ~ {time[end_idx - 1]:.2f}s")

    # 裁剪数据
    time = time[start_idx:end_idx]
    x = x[start_idx:end_idx]
    y = y[start_idx:end_idx]
    z = z[start_idx:end_idx]
    x_speed = x_speed[start_idx:end_idx]
    y_speed = y_speed[start_idx:end_idx]
    z_speed = z_speed[start_idx:end_idx]
    speed = speed[start_idx:end_idx]

    if len(time) < 10:
        print(f"    警告: 有效数据点太少 ({len(time)}), 跳过")
        return None

    # 计算指标
    dt = np.diff(time)
    total_time = time[-1] - time[0]
    total_distance = np.sum(speed[:-1] * dt)
    xy_speed = np.sqrt(x_speed ** 2 + y_speed ** 2)
    total_distance_xy = np.sum(xy_speed[:-1] * dt)
    avg_speed = total_distance / total_time if total_time > 0 else 0
    avg_speed_xy = total_distance_xy / total_time if total_time > 0 else 0

    # 直线位移
    displacement_3d = np.sqrt((x[-1] - x[0]) ** 2 + (y[-1] - y[0]) ** 2 + (z[-1] - z[0]) ** 2)
    displacement_xy = np.sqrt((x[-1] - x[0]) ** 2 + (y[-1] - y[0]) ** 2)

    # 直线性比率
    straightness = displacement_3d / total_distance if total_distance > 0 else 0

    print(f"    数据点数: {len(time)}")
    print(f"    运动时长: {total_time:.2f}s")
    print(f"    总路程: {total_distance:.2f}m")
    print(f"    平均速度: {avg_speed:.2f}m/s")

    return {
        'filename': filename,
        'date': file_info['date'],
        'participant': file_info['participant'],
        'participant_num': file_info['participant_num'],
        'exp_type': file_info['exp_type'],
        'round': file_info['round'],
        'nav_method': file_info['nav_method'],
        'total_time': total_time,
        'total_distance': total_distance,
        'total_distance_xy': total_distance_xy,
        'avg_speed': avg_speed,
        'avg_speed_xy': avg_speed_xy,
        'displacement_3d': displacement_3d,
        'displacement_xy': displacement_xy,
        'straightness': straightness,
        'max_speed': np.max(speed),
        'min_speed': np.min(speed),
        'mean_speed': np.mean(speed),
        'data_points': len(time),
        'trajectory': {'x': x, 'y': y, 'z': z, 'time': time, 'speed': speed}
    }


# ==================== 主程序 ====================
def main():
    print("=" * 60)
    print("盲人导航实验数据分析 - 迷宫实验（只处理BP5）")
    print("=" * 60)
    print(f"输入文件夹: {INPUT_FOLDER}")
    print(f"速度阈值: {SPEED_THRESHOLD} m/s")
    print(f"目标参与者: {TARGET_PARTICIPANT}")
    print()

    # 获取所有CSV文件
    all_csv_files = glob(os.path.join(INPUT_FOLDER, '*.csv'))

    # 筛选出包含BP5的文件
    csv_files = [f for f in all_csv_files if f'_{TARGET_PARTICIPANT}_' in f]

    print(f"找到 {len(all_csv_files)} 个CSV文件，其中 {len(csv_files)} 个是{TARGET_PARTICIPANT}的")

    if len(csv_files) == 0:
        print(f"错误: 未找到{TARGET_PARTICIPANT}的CSV文件!")
        return

    # 处理所有文件
    all_results = []
    failed_files = []

    for i, filepath in enumerate(csv_files, 1):
        print(f"\n[{i}/{len(csv_files)}]")
        result = process_single_csv(filepath)

        if result:
            all_results.append(result)
        else:
            failed_files.append(os.path.basename(filepath))

    print(f"\n{'=' * 60}")
    print(f"处理完成!")
    print(f"成功处理: {len(all_results)} 个文件")
    if failed_files:
        print(f"跳过: {len(failed_files)} 个文件")

    if len(all_results) == 0:
        print("错误: 没有成功处理的文件!")
        return

    # 分离helmet和cane数据
    helmet_data = None
    cane_data = None

    for r in all_results:
        if r['nav_method'] == 'helmet':
            helmet_data = r
        elif r['nav_method'] == 'cane':
            cane_data = r

    if helmet_data is None and cane_data is None:
        print("错误: 没有找到helmet或cane的数据!")
        return

    # ==================== 画BP5的轨迹对比图 ====================
    print(f"\n生成{TARGET_PARTICIPANT}的迷宫轨迹对比图...")

    # 计算坐标范围（根据实际数据）
    all_x = []
    all_y = []

    if helmet_data is not None:
        all_x.extend(helmet_data['trajectory']['x'])
        all_y.extend(helmet_data['trajectory']['y'])

    if cane_data is not None:
        all_x.extend(cane_data['trajectory']['x'])
        all_y.extend(cane_data['trajectory']['y'])

    # 添加10%的边距
    x_min, x_max = min(all_x), max(all_x)
    y_min, y_max = min(all_y), max(all_y)
    x_margin = (x_max - x_min) * 0.1
    y_margin = (y_max - y_min) * 0.1
    x_limits = (x_min - x_margin, x_max + x_margin)
    y_limits = (y_min - y_margin, y_max + y_margin)

    # 创建图形，比例6:7（宽度6，高度7）
    fig, ax = plt.subplots(figsize=(6,6))

    # 绘制Helmet轨迹（蓝色实线）
    if helmet_data is not None:
        x = helmet_data['trajectory']['x']
        y = helmet_data['trajectory']['y']
        ax.plot(x, y, 'b-', linewidth=1.5, alpha=0.9, label='Helmet', zorder=2)

        # 起点和终点标记（空心）
        ax.scatter(x[0], y[0], facecolors='none', edgecolors='blue', marker='o', s=80,
                   linewidth=1.5, label='Helmet起点', zorder=3)
        ax.scatter(x[-1], y[-1], facecolors='none', edgecolors='blue', marker='s', s=80,
                   linewidth=1.5, label='Helmet终点', zorder=3)

    # 绘制Cane轨迹（红色实线）
    if cane_data is not None:
        x = cane_data['trajectory']['x']
        y = cane_data['trajectory']['y']
        ax.plot(x, y, 'r-', linewidth=1.5, alpha=0.9, label='Cane', zorder=2)

        # 起点和终点标记（空心）
        ax.scatter(x[0], y[0], facecolors='none', edgecolors='red', marker='o', s=80,
                   linewidth=1.5, label='Cane起点', zorder=3)
        ax.scatter(x[-1], y[-1], facecolors='none', edgecolors='red', marker='s', s=80,
                   linewidth=1.5, label='Cane终点', zorder=3)

    # 设置坐标轴
    x_limits = (-2.5, 2.5)  # 根据您的数据修改
    y_limits = (-3.5, 2.5)  # 根据您的数据修改

    ax.set_xlim(x_limits)
    ax.set_ylim(y_limits)
    ax.set_xlabel('X (m)', fontsize=14)
    ax.set_ylabel('Y (m)', fontsize=14)
    ax.tick_params(width=0.5, labelsize=10)

    # 设置坐标轴刻度线宽度
    for spine in ax.spines.values():
        spine.set_linewidth(0.5)

    # 标题和速度信息
    if helmet_data and cane_data:
        speed_improvement = (helmet_data['avg_speed'] - cane_data['avg_speed']) / cane_data['avg_speed'] * 100
        title = f'{TARGET_PARTICIPANT} - 迷宫实验轨迹对比\nHelmet速度: {helmet_data["avg_speed"]:.2f}m/s  Cane速度: {cane_data["avg_speed"]:.2f}m/s  速度提升: {speed_improvement:+.1f}%'
    elif helmet_data:
        title = f'{TARGET_PARTICIPANT} - 迷宫实验 Helmet轨迹\n平均速度: {helmet_data["avg_speed"]:.2f}m/s  总路程: {helmet_data["total_distance"]:.2f}m'
    elif cane_data:
        title = f'{TARGET_PARTICIPANT} - 迷宫实验 Cane轨迹\n平均速度: {cane_data["avg_speed"]:.2f}m/s  总路程: {cane_data["total_distance"]:.2f}m'
    else:
        title = f'{TARGET_PARTICIPANT} - 迷宫实验轨迹'

    #ax.set_title(title, fontsize=12, fontweight='bold')
    ax.legend(loc='best', fontsize=10)
    #ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')  # 保持等比例，让轨迹形状不变形

    plt.tight_layout()
    plt.show()

    print(f"\n完成！已显示{TARGET_PARTICIPANT}的迷宫轨迹对比图。")


if __name__ == '__main__':
    main()