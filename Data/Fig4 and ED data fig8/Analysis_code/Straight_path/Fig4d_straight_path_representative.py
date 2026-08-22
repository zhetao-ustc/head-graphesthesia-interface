import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.collections import LineCollection
import os
import re
from glob import glob
from pathlib import Path

# ==================== 配置参数 ====================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FOLDER = str(PROJECT_ROOT / 'Raw_data' / 'Straight_path')  # 输入文件夹
FIXED_INTERVALS_FILE = str(PROJECT_ROOT / 'Processed_data' / 'Straight_path_fixed_intervals.xlsx')
FIXED_INTERVALS_SHEET = '全部起止点'
OUTPUT_FOLDER = '直线实验分析'  # 输出文件夹
SPEED_THRESHOLD = 0.1  # 速度阈值（米/秒）
INTERACTIVE_MODE = True  # 交互模式：True=每文件询问，False=自动处理
TARGET_PARTICIPANT = 'BP5'  # 只处理BP5这个参与者

# 创建输出文件夹
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

# 仅创建实际使用的图像输出文件夹
FIGS_FOLDER = os.path.join(OUTPUT_FOLDER, 'figures')
if not os.path.exists(FIGS_FOLDER):
    os.makedirs(FIGS_FOLDER)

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


def load_fixed_intervals():
    interval_df = pd.read_excel(FIXED_INTERVALS_FILE, sheet_name=FIXED_INTERVALS_SHEET, header=3)
    fixed_intervals = {}
    for _, row in interval_df.iterrows():
        filename = str(row['Raw CSV filename'])
        if filename and filename != 'nan':
            fixed_intervals[filename] = (float(row['Start time (s)']), float(row['End time (s)']))
    return fixed_intervals


def process_single_csv(filepath, manual_start_time=None, manual_end_time=None, interactive=True):
    """处理单个CSV文件，返回分析结果"""
    filename = os.path.basename(filepath)
    file_info = parse_filename(filename)
    if file_info is None:
        print(f"警告: 无法解析文件名 {filename}")
        return None

    print(f"\n处理: {filename}")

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
    time_original = df['Time'].values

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
    x_speed_original = df['XSpeed'].values
    y_speed_original = df['YSpeed'].values
    z_speed_original = df['ZSpeed'].values
    speed_original = df['Speed'].values

    # 单位转换
    x_original = pos_x / 1000
    y_original = pos_y / 1000
    z_original = pos_z / 1000

    # ==================== 确定裁剪边界 ====================
    use_manual = False

    if interactive and manual_start_time is None and manual_end_time is None:
        # 交互模式：显示预览，让用户决定
        # 先创建带轨迹的预览图
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))

        # 子图1：速度曲线
        start_idx_auto = 0
        for i in range(len(speed_original)):
            if speed_original[i] >= SPEED_THRESHOLD:
                start_idx_auto = i
                break

        end_idx_auto = len(speed_original)
        for i in range(len(speed_original) - 1, -1, -1):
            if speed_original[i] >= SPEED_THRESHOLD:
                end_idx_auto = i + 1
                break

        start_time_auto = time_original[start_idx_auto]
        end_time_auto = time_original[end_idx_auto - 1]

        axes[0].plot(time_original, speed_original, 'b-', linewidth=0.5, alpha=0.7, label='速度曲线')
        axes[0].axvline(x=start_time_auto, color='green', linestyle='--', linewidth=0.5,
                        label=f'自动开始: {start_time_auto:.2f}s')
        axes[0].axvline(x=end_time_auto, color='red', linestyle='--', linewidth=0.5,
                        label=f'自动结束: {end_time_auto:.2f}s')
        axes[0].axhline(y=SPEED_THRESHOLD, color='gray', linestyle=':', linewidth=0.5,
                        label=f'速度阈值: {SPEED_THRESHOLD} m/s')
        axes[0].set_xlabel('时间 (s)')
        axes[0].set_ylabel('速度 (m/s)')
        axes[0].set_title('速度-时间曲线（虚线为自动检测的运动边界）')
        axes[0].legend(loc='best')
        axes[0].grid(True, alpha=0.3)

        # 子图2：XY轨迹（用速度着色）
        # 先画出整个轨迹
        points_2d = np.array([x_original, y_original]).T.reshape(-1, 1, 2)
        segments_2d = np.concatenate([points_2d[:-1], points_2d[1:]], axis=1)
        lc = LineCollection(segments_2d, cmap='plasma', linewidth=0.5, alpha=0.7)
        lc.set_array(speed_original[:-1])
        axes[1].add_collection(lc)
        axes[1].scatter(x_original[0], y_original[0], c='black', s=60, marker='o', label='起点', zorder=5)
        axes[1].scatter(x_original[-1], y_original[-1], c='red', s=60, marker='s', label='终点', zorder=5)
        axes[1].set_xlabel('X (m)')
        axes[1].set_ylabel('Y (m)')
        axes[1].set_title('完整轨迹（颜色代表速度）')
        axes[1].legend(loc='best')
        axes[1].axis('equal')
        axes[1].grid(True, alpha=0.3)

        plt.suptitle(
            f'{filename}\n自动检测: {start_time_auto:.2f}s ~ {end_time_auto:.2f}s (时长: {end_time_auto - start_time_auto:.2f}s)')
        plt.tight_layout()
        plt.show(block=True)
        plt.close()

        # 询问用户
        print("\n" + "=" * 70)
        print(f"文件: {filename}")
        print(
            f"自动检测结果: 开始={start_time_auto:.2f}s, 结束={end_time_auto:.2f}s, 时长={end_time_auto - start_time_auto:.2f}s")
        print("=" * 70)

        while True:
            user_input = input("是否需要手动修正时间点？(y=手动修正 / n=使用自动检测 / s=跳过此文件): ").strip().lower()
            if user_input in ['y', 'yes', '是']:
                while True:
                    try:
                        start_manual = float(input("请输入修正后的开始时间（秒）: "))
                        end_manual = float(input("请输入修正后的结束时间（秒）: "))
                        if start_manual >= end_manual:
                            print("错误：开始时间必须小于结束时间，请重新输入")
                            continue
                        if start_manual < time_original[0] or end_manual > time_original[-1]:
                            print(f"警告：时间超出范围 [{time_original[0]:.2f}, {time_original[-1]:.2f}]")
                        start_idx = np.argmin(np.abs(time_original - start_manual))
                        end_idx = np.argmin(np.abs(time_original - end_manual)) + 1
                        start_idx = max(0, min(start_idx, len(time_original) - 1))
                        end_idx = max(start_idx + 1, min(end_idx, len(time_original)))
                        print(f"已应用手动时间点: {time_original[start_idx]:.2f}s ~ {time_original[end_idx - 1]:.2f}s")
                        use_manual = True
                        break
                    except ValueError:
                        print("输入无效，请输入数字")
                break
            elif user_input in ['n', 'no', '否', '']:
                print(f"使用自动检测: {start_time_auto:.2f}s ~ {end_time_auto:.2f}s")
                start_idx, end_idx = start_idx_auto, end_idx_auto
                break
            elif user_input in ['s', 'skip', '跳过']:
                print("跳过此文件")
                return None
            else:
                print("输入无效，请输入 y/n/s")

    elif manual_start_time is not None and manual_end_time is not None:
        # 直接使用手动设置的时间点
        start_idx = np.argmin(np.abs(time_original - manual_start_time))
        end_idx = np.argmin(np.abs(time_original - manual_end_time)) + 1
        start_idx = max(0, min(start_idx, len(time_original) - 1))
        end_idx = max(start_idx + 1, min(end_idx, len(time_original)))
        use_manual = True
        print(f"使用预设手动时间点: {time_original[start_idx]:.2f}s ~ {time_original[end_idx - 1]:.2f}s")
    else:
        # 自动检测模式（非交互）
        start_idx = 0
        for i in range(len(speed_original)):
            if speed_original[i] >= SPEED_THRESHOLD:
                start_idx = i
                break

        end_idx = len(speed_original)
        for i in range(len(speed_original) - 1, -1, -1):
            if speed_original[i] >= SPEED_THRESHOLD:
                end_idx = i + 1
                break
        print(f"自动检测: {time_original[start_idx]:.2f}s ~ {time_original[end_idx - 1]:.2f}s")

    # 裁剪数据
    time = time_original[start_idx:end_idx]
    x = x_original[start_idx:end_idx]
    y = y_original[start_idx:end_idx]
    z = z_original[start_idx:end_idx]
    x_speed = x_speed_original[start_idx:end_idx]
    y_speed = y_speed_original[start_idx:end_idx]
    z_speed = z_speed_original[start_idx:end_idx]
    speed = speed_original[start_idx:end_idx]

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

    # 打印结果
    print(f"  数据点数: {len(time)}")
    print(f"  运动时长: {total_time:.2f}s")
    print(f"  总路程: {total_distance:.2f}m")
    print(f"  平均速度: {avg_speed:.2f}m/s")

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
        'use_manual': use_manual,
        'trajectory': {'x': x, 'y': y, 'z': z, 'time': time, 'speed': speed}
    }


# ==================== 主程序 ====================
def main():
    print("=" * 60)
    print("盲人导航实验数据分析 - 直线实验（只处理BP5）")
    print("=" * 60)
    print(f"输入文件夹: {INPUT_FOLDER}")
    print(f"输出文件夹: {OUTPUT_FOLDER}")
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

    fixed_intervals = load_fixed_intervals()

    # 处理所有文件
    all_results = []
    failed_files = []

    for i, filepath in enumerate(csv_files, 1):
        print(f"\n{'=' * 60}")
        print(f"[{i}/{len(csv_files)}]")

        filename = os.path.basename(filepath)
        if filename not in fixed_intervals:
            print(f"错误: 固定区间文件中未找到 {filename}")
            failed_files.append(filename)
            continue

        manual_start_time, manual_end_time = fixed_intervals[filename]
        result = process_single_csv(filepath, manual_start_time=manual_start_time,
                                    manual_end_time=manual_end_time, interactive=False)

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

    # ==================== 画BP5的3张轨迹图 ====================
    print(f"\n生成{TARGET_PARTICIPANT}的3轮轨迹图...")

    # 固定坐标轴范围
    x_limits = (-1.5, 1)
    y_limits = (-3.3, 3)

    # 定义每轮障碍物的位置
    obstacles_round1 = [(-0.1, 1.55-3), (-0.3, 2.55-3), (-0.5, 3.6-3), (-0.3, 4.6-3)]
    obstacles_round2 = [(-0.5, 1.55-3), (-0.3, 2.55-3), (-0.3, 3.6-3), (-0.1, 4.6-3)]
    obstacles_round3 = [(-0.3, 1.55-3), (-0.3, 2.55-3), (-0.1, 3.6-3), (-0.5, 4.6-3)]

    # 按轮次绘制3张图
    for round_num in [1, 2, 3]:
        # 获取该轮次的数据
        helmet_data = None
        cane_data = None

        for r in all_results:
            if r['round'] == round_num:
                if r['nav_method'] == 'helmet':
                    helmet_data = r
                elif r['nav_method'] == 'cane':
                    cane_data = r

        if helmet_data is None and cane_data is None:
            print(f"  第{round_num}轮没有{TARGET_PARTICIPANT}的数据，跳过")
            continue

        # 创建图形，长宽比1:2（宽度6，高度12）
        fig, ax = plt.subplots(figsize=(4, 12))

        # 绘制障碍物（黑色方块）
        if round_num == 1:
            obstacles = obstacles_round1
        elif round_num == 2:
            obstacles = obstacles_round2
        else:
            obstacles = obstacles_round3

        for obs_x, obs_y in obstacles:
            # 绘制黑色方块，边长0.3
            square = plt.Rectangle((obs_x - 0.15, obs_y - 0.15), 0.3, 0.3,
                                    facecolor='black', edgecolor='black', linewidth=0.5)
            ax.add_patch(square)

        # 绘制Helmet轨迹（蓝色实线）
        if helmet_data is not None:
            x = helmet_data['trajectory']['x']
            y = helmet_data['trajectory']['y']
            ax.plot(x, y, 'b-', linewidth=1.5, alpha=0.9, label='Helmet')

            # 起点和终点标记（空心）
            ax.scatter(x[0], y[0], facecolors='none', edgecolors='blue', marker='o', s=80,
                       linewidth=1.5, label='Helmet起点', zorder=5)
            ax.scatter(x[-1], y[-1], facecolors='none', edgecolors='blue', marker='s', s=80,
                       linewidth=1.5, label='Helmet终点', zorder=5)

        # 绘制Cane轨迹（红色实线）
        if cane_data is not None:
            x = cane_data['trajectory']['x']
            y = cane_data['trajectory']['y']
            ax.plot(x, y, 'r-', linewidth=1.5, alpha=0.9, label='Cane')

            # 起点和终点标记（空心）
            ax.scatter(x[0], y[0], facecolors='none', edgecolors='red', marker='o', s=80,
                       linewidth=1.5, label='Cane起点', zorder=5)
            ax.scatter(x[-1], y[-1], facecolors='none', edgecolors='red', marker='s', s=80,
                       linewidth=1.5, label='Cane终点', zorder=5)

        # 设置坐标轴
        ax.set_xlim(x_limits)
        ax.set_ylim(y_limits)
        ax.set_xlabel('X (m)', fontsize=14)
        ax.set_ylabel('Y (m)', fontsize=14)
        ax.tick_params(width=0.5, labelsize=10)

        # 设置坐标轴刻度线宽度
        for spine in ax.spines.values():
            spine.set_linewidth(0.5)

        # 标题
        if helmet_data and cane_data:
            speed_improvement = (helmet_data['avg_speed'] - cane_data['avg_speed']) / cane_data['avg_speed'] * 100
            title = f'{TARGET_PARTICIPANT} - 第{round_num}轮轨迹对比\nHelmet速度: {helmet_data["avg_speed"]:.2f}m/s  Cane速度: {cane_data["avg_speed"]:.2f}m/s  速度提升: {speed_improvement:+.1f}%'
        elif helmet_data:
            title = f'{TARGET_PARTICIPANT} - 第{round_num}轮 Helmet轨迹\n平均速度: {helmet_data["avg_speed"]:.2f}m/s  总路程: {helmet_data["total_distance"]:.2f}m'
        elif cane_data:
            title = f'{TARGET_PARTICIPANT} - 第{round_num}轮 Cane轨迹\n平均速度: {cane_data["avg_speed"]:.2f}m/s  总路程: {cane_data["total_distance"]:.2f}m'
        else:
            title = f'{TARGET_PARTICIPANT} - 第{round_num}轮轨迹'

        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.legend(loc='best', fontsize=10)

        plt.tight_layout()

        # 保存当前轮次轨迹图
        output_pdf = os.path.join(
            FIGS_FOLDER,
            f'{TARGET_PARTICIPANT}_round{round_num}_trajectory.pdf'
        )
        plt.savefig(output_pdf, bbox_inches='tight')

        plt.show()

        print(f"  已保存第{round_num}轮{TARGET_PARTICIPANT}的轨迹图: {output_pdf}")

    print(f"\n完成！{TARGET_PARTICIPANT}的3轮轨迹图已保存到: {FIGS_FOLDER}")


if __name__ == '__main__':
    main()