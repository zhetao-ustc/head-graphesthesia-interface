import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from pathlib import Path

# ==================== 配置参数 ====================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FILE = str(PROJECT_ROOT / 'Raw_data' / 'Turning' / '0329_BP5_zhuanti_No1_helmet_001.csv')
FIXED_INTERVALS_FILE = str(PROJECT_ROOT / 'Processed_data' / 'Turning_fixed_intervals.xlsx')
FIXED_INTERVALS_SHEET = '标记点汇总'
TIME_WINDOW = 1.5  # 保留但不用
TOLERANCE = 10

INSTRUCTIONS_VOICE = ['右下', '左', '右上', '后', '左上', '左下', '右']
INSTRUCTIONS_VIBRO = ['左上', '右', '左下', '右上', '后', '左', '右下']
TARGET_DIRECTIONS = {
    '右下': -135, '左': 90, '右上': -45, '后': 180,
    '左上': 45, '左下': 135, '右': -90
}

DIRECTION_EN = {
    '右下': 'Lower Right', '左': 'Left', '右上': 'Upper Right', '后': 'Backward',
    '左上': 'Upper Left', '左下': 'Lower Left', '右': 'Right'
}

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['font.size'] = 12
plt.rcParams['axes.unicode_minus'] = False


def quaternion_to_yaw(qx, qy, qz, qw):
    return np.arctan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))


def preprocess_angle(csv_path):
    print(f"Reading: {csv_path}")
    df = pd.read_csv(csv_path, skiprows=6)

    time = df['Time'].values
    rot_x, rot_y, rot_z, rot_w = df['X'].values, df['Y'].values, df['Z'].values, df['W'].values
    angular_vel = df['ZPalstance'].values

    yaw_rad = np.array([quaternion_to_yaw(rot_x[i], rot_y[i], rot_z[i], rot_w[i]) for i in range(len(rot_x))])
    yaw_deg_original = np.degrees(yaw_rad)

    angular_vel_deg = np.degrees(angular_vel)
    angular_vel_series = pd.Series(angular_vel_deg).interpolate().bfill().ffill()
    angular_vel_deg = angular_vel_series.values

    dt = np.diff(time)
    first_valid = np.where(~np.isnan(yaw_deg_original))[0][0]
    initial_angle = yaw_deg_original[first_valid]

    angle_change = np.cumsum(angular_vel_deg[first_valid:-1] * dt[first_valid:])
    yaw_integrated = np.full_like(yaw_deg_original, np.nan)
    yaw_integrated[first_valid] = initial_angle
    yaw_integrated[first_valid + 1:] = initial_angle + angle_change

    yaw_quat_clean = yaw_deg_original.copy()
    for i in range(1, len(yaw_quat_clean)):
        if not np.isnan(yaw_quat_clean[i]) and not np.isnan(yaw_quat_clean[i - 1]):
            diff = yaw_quat_clean[i] - yaw_quat_clean[i - 1]
            if diff > 300:
                yaw_quat_clean[i:] -= 360
            elif diff < -300:
                yaw_quat_clean[i:] += 360

    valid_idx = ~np.isnan(yaw_quat_clean)
    if np.sum(valid_idx) > 0:
        bias = yaw_quat_clean[valid_idx] - yaw_integrated[valid_idx]
        bias_series = pd.Series(bias).reindex(np.arange(len(yaw_integrated))).interpolate().bfill().ffill()
        yaw_deg_final = yaw_integrated + bias_series.values
    else:
        yaw_deg_final = yaw_integrated

    yaw_deg_final = yaw_deg_final - yaw_deg_final[first_valid]

    print(f"MoCap FPS: {1.0 / np.mean(np.diff(time)):.1f} Hz")
    print(f"Duration: {time[-1]:.2f}s")

    return time, yaw_deg_final


def select_turn_times(time, yaw_deg, csv_path):
    filename = os.path.basename(csv_path)
    interval_df = pd.read_excel(FIXED_INTERVALS_FILE, sheet_name=FIXED_INTERVALS_SHEET)
    rows = interval_df[interval_df['文件名'].astype(str) == filename].copy()
    rows = rows.sort_values('转体序号')

    if len(rows) != 7:
        print(f"错误：{filename} 在固定区间文件中应有7段转体，实际找到 {len(rows)} 段")
        return None

    click_points = []
    for _, row in rows.iterrows():
        click_points.extend([float(row['开始时间 (s)']), float(row['结束时间 (s)'])])

    print(f"已从固定区间文件读取 {len(rows)} 段转体时间点")
    return click_points

def create_annotated_plot(time, yaw_deg, turn_times, csv_path):
    """生成标注了转体区间的图片（PNG和SVG格式）"""

    if 'voice' in csv_path.lower():
        instructions = INSTRUCTIONS_VOICE
    else:
        instructions = INSTRUCTIONS_VIBRO

    turn_starts = turn_times[0::2]
    turn_ends = turn_times[1::2]

    # 只取时间到95秒的数据
    time_mask = time <= 95
    time = time[time_mask]
    yaw_deg = yaw_deg[time_mask]

    # 重新调整turn_times，只保留95秒以内的
    filtered_starts = []
    filtered_ends = []
    for start, end in zip(turn_starts, turn_ends):
        if start <= 95:
            filtered_starts.append(start)
            filtered_ends.append(min(end, 95))
    turn_starts = filtered_starts
    turn_ends = filtered_ends

    # 计算Y轴范围
    y_min, y_max = np.min(yaw_deg), np.max(yaw_deg)
    y_margin = max(30, (y_max - y_min) * 0.1)

    # Y轴刻度：-180, -135, -90, -45, 0, 45, 90, 135, 180
    y_ticks = np.arange(-180, 181, 45)
    y_ticks = y_ticks[(y_ticks >= y_min - y_margin) & (y_ticks <= y_max + y_margin)]

    # 创建图形
    fig, ax = plt.subplots(figsize=(14, 8))

    # 设置X轴范围0-95秒，步长10秒
    ax.set_xlim(0, 95)
    ax.set_xticks(np.arange(0, 96, 10))

    # 设置Y轴范围和刻度
    ax.set_ylim(y_min - y_margin, y_max + y_margin)
    ax.set_yticks(y_ticks)

    # 绘制Yaw角曲线
    ax.plot(time, yaw_deg, 'b-', linewidth=1.5)

    # 目标方向参考线
    for instr in instructions:
        target_angle = TARGET_DIRECTIONS[instr]

        # 特殊处理：后(Backward)需要同时显示180°和-180°
        if instr == '后':
            # 180°
            if y_min - y_margin <= 180 <= y_max + y_margin:
                ax.axhline(y=180, color='green', linestyle='--', linewidth=1, alpha=0.6)
                ax.axhspan(180 - TOLERANCE, 180 + TOLERANCE, alpha=0.1, color='green')
                ax.text(0.5, 180 + 4, DIRECTION_EN[instr],
                        fontsize=9, color='green', va='bottom', ha='left', alpha=0.8)
            # -180°
            if y_min - y_margin <= -180 <= y_max + y_margin:
                ax.axhline(y=-180, color='green', linestyle='--', linewidth=1, alpha=0.6)
                ax.axhspan(-180 - TOLERANCE, -180 + TOLERANCE, alpha=0.1, color='green')
                ax.text(0.5, -180 + 4, DIRECTION_EN[instr],
                        fontsize=9, color='green', va='bottom', ha='left', alpha=0.8)
        else:
            if y_min - y_margin <= target_angle <= y_max + y_margin:
                ax.axhline(y=target_angle, color='green', linestyle='--', linewidth=1, alpha=0.6)
                ax.axhspan(target_angle - TOLERANCE, target_angle + TOLERANCE, alpha=0.1, color='green')
                ax.text(0.5, target_angle + 4, DIRECTION_EN[instr],
                        fontsize=9, color='green', va='bottom', ha='left', alpha=0.8)

    # 标注转体区间（黑色虚线）
    for i, (start, end) in enumerate(zip(turn_starts, turn_ends)):
        # 开始时间虚线（黑色）
        ax.axvline(x=start, color='black', linestyle='--', linewidth=1.5, alpha=0.7)
        # 结束时间虚线（黑色）
        ax.axvline(x=end, color='black', linestyle='--', linewidth=1.5, alpha=0.7)
        # 添加阴影区域表示转体过程
        ax.axvspan(start, end, alpha=0.15, color='gray')

    # 设置标签和标题
    ax.set_xlabel('Time (s)', fontsize=14)
    ax.set_ylabel('Yaw Angle (deg)', fontsize=14)
    ax.tick_params(labelsize=12)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.axhline(y=0, color='k', linestyle='-', linewidth=0.8, alpha=0.5)

    # 添加图例
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color='b', linewidth=1.5, label='Yaw Angle'),
        Line2D([0], [0], color='black', linewidth=1.5, linestyle='--', label='Turn Start/End'),
        Patch(facecolor='gray', alpha=0.15, label='Turning Period'),
        Line2D([0], [0], color='green', linewidth=1, linestyle='--', label='Target Direction'),
        Patch(facecolor='green', alpha=0.1, label='Tolerance Range')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)

    plt.tight_layout()

    # 保存图片
    output_base = os.path.splitext(csv_path)[0]

    # 保存PNG
    png_path = f'{output_base}_annotated.png'
    plt.savefig(png_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"PNG saved: {png_path}")

    # 保存SVG
    svg_path = f'{output_base}_annotated.svg'
    plt.savefig(svg_path, format='svg', bbox_inches='tight', facecolor='white')
    print(f"SVG saved: {svg_path}")


    # 保存PDF（矢量格式，AI兼容性更好）
    pdf_path = f'{output_base}_annotated.pdf'
    plt.savefig(pdf_path, format='pdf', bbox_inches='tight', facecolor='white')
    print(f"PDF saved: {pdf_path}")

    plt.show()
    print(f"\nImages saved successfully!")


def save_turn_times(turn_times, csv_path):
    """保存点击的时间点到文件"""
    times_file = csv_path.replace('.csv', '_turn_times.txt')
    with open(times_file, 'w') as f:
        f.write("# Turn start and end times (alternating: start1, end1, start2, end2, ...)\n")
        for i, t in enumerate(turn_times):
            point_type = "Start" if i % 2 == 0 else "End"
            turn_num = i // 2 + 1
            f.write(f"Turn {turn_num} {point_type}: {t:.3f}s\n")
    print(f"Turn times saved to: {times_file}")

    # 同时保存一个简洁版（仅时间数值）
    simple_file = csv_path.replace('.csv', '_turn_times_simple.txt')
    with open(simple_file, 'w') as f:
        for t in turn_times:
            f.write(f"{t:.3f}\n")
    print(f"Simple times saved to: {simple_file}")


if __name__ == '__main__':
    # 1. 处理角度数据
    time, yaw_deg = preprocess_angle(CSV_FILE)

    # 2. 手动选择转体时间点
    turn_times = select_turn_times(time, yaw_deg, CSV_FILE)

    if turn_times:
        # 3. 保存点击的时间点
        save_turn_times(turn_times, CSV_FILE)

        # 4. 生成标注图片（PNG和SVG）
        create_annotated_plot(time, yaw_deg, turn_times, CSV_FILE)

        print("\n完成！已生成：")
        print("  - PNG图片（高分辨率）")
        print("  - SVG矢量图（可编辑）")
        print("  - 时间点文件（txt格式）")
    else:
        print("错误：未正确选择所有时间点！")