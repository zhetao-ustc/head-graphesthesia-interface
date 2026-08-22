# 批量处理转体实验数据（统一时间轴、仅导出最终PDF）
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import re
from glob import glob
from pathlib import Path

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ==================== 配置参数 ====================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FOLDER = str(PROJECT_ROOT / 'Raw_data' / 'Turning')  # 输入文件夹
OUTPUT_FOLDER = '转体实验分析'  # 输出文件夹
MARKER_EXCEL = str(PROJECT_ROOT / 'Processed_data' / 'Turning_fixed_intervals.xlsx')  # 自动读取恢复后的起止时间
MARKER_SHEET = '标记点汇总'
TOLERANCE = 10  # 目标方向容差（度）

# 汇总图中的显示顺序：BP1–BP10
DISPLAY_PATIENT_ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
DISPLAY_PATIENT_LABELS = {
    1: 'BP1', 2: 'BP2', 3: 'BP3', 4: 'BP4', 5: 'BP5',
    6: 'BP6', 7: 'BP7', 8: 'BP8', 9: 'BP9', 10: 'BP10'
}

# 创建输出文件夹
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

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

def get_instructions_and_targets(nav_method):
    """根据导航方式返回指令顺序和目标角度"""
    if nav_method == 'voice':
        instructions = ['右下', '左', '右上', '后', '左上', '左下', '右']
        target_directions = {
            '右下': -135, '左': 90, '右上': -45, '后': 180,
            '左上': 45, '左下': 135, '右': -90
        }
    else:  # helmet
        instructions = ['左上', '右', '左下', '右上', '后', '左', '右下']
        target_directions = {
            '左上': 45, '右': -90, '左下': 135, '右上': -45,
            '后': -180, '左': 90, '右下': -135
        }
    return instructions, target_directions

def quaternion_to_yaw(qx, qy, qz, qw):
    """四元数转Yaw角"""
    yaw = np.arctan2(2.0 * (qw * qz + qx * qy),
                     1.0 - 2.0 * (qy * qy + qz * qz))
    return yaw

def get_angle_ranges(target_angle, tolerance=TOLERANCE):
    """返回所有等效的角度范围"""
    ranges = []
    lines = []
    
    # 主范围
    ranges.append((target_angle - tolerance, target_angle + tolerance))
    lines.append(target_angle)
    
    # +360° 范围
    ranges.append((target_angle + 360 - tolerance, target_angle + 360 + tolerance))
    lines.append(target_angle + 360)
    
    # -360° 范围
    ranges.append((target_angle - 360 - tolerance, target_angle - 360 + tolerance))
    lines.append(target_angle - 360)
    
    # +720° 范围
    ranges.append((target_angle + 720 - tolerance, target_angle + 720 + tolerance))
    lines.append(target_angle + 720)
    
    # -720° 范围
    ranges.append((target_angle - 720 - tolerance, target_angle - 720 + tolerance))
    lines.append(target_angle - 720)
    
    return ranges, lines

def calculate_error(actual_turn, target_angle):
    """计算误差，对于后(180°)方向取最小值"""
    if abs(target_angle) == 180:
        # 后方向：计算与180°和-180°的误差，取最小值
        error1 = actual_turn - 180
        error2 = actual_turn - (-180)
        # 取绝对值较小的误差
        if abs(error1) <= abs(error2):
            return error1
        else:
            return error2
    else:
        return actual_turn - target_angle

def load_click_points_from_excel(filename, expected_turns):
    """
    从恢复结果Excel读取某个CSV对应的起止时间。

    Excel中每行对应一次转体，必须包含：
    文件名、转体序号、开始时间 (s)、结束时间 (s)
    """
    marker_df = pd.read_excel(MARKER_EXCEL, sheet_name=MARKER_SHEET)
    required_columns = ['文件名', '转体序号', '开始时间 (s)', '结束时间 (s)']
    missing_columns = [col for col in required_columns if col not in marker_df.columns]
    if missing_columns:
        raise ValueError(
            f'标记点Excel缺少列: {missing_columns}\n'
            f'当前列名: {list(marker_df.columns)}'
        )

    rows = marker_df[marker_df['文件名'].astype(str) == filename].copy()
    rows = rows.sort_values('转体序号')

    if len(rows) != expected_turns:
        raise ValueError(
            f'{filename} 在标记点Excel中应有 {expected_turns} 段，'
            f'实际找到 {len(rows)} 段'
        )

    expected_numbers = list(range(1, expected_turns + 1))
    actual_numbers = rows['转体序号'].astype(int).tolist()
    if actual_numbers != expected_numbers:
        raise ValueError(
            f'{filename} 的转体序号不完整：{actual_numbers}'
        )

    click_points = []
    for _, row in rows.iterrows():
        start_time = float(row['开始时间 (s)'])
        end_time = float(row['结束时间 (s)'])
        if end_time <= start_time:
            raise ValueError(
                f'{filename} 第{int(row["转体序号"])}段结束时间不大于开始时间'
            )
        click_points.extend([start_time, end_time])

    return click_points

def plot_target_zones(ax, yaw_data, time_data, instructions, target_directions, tolerance=10):
    """绘制目标方向范围和回正范围"""
    y_min = np.min(yaw_data)
    y_max = np.max(yaw_data)
    
    # 绘制0°（回正）的所有等效范围和中心虚线
    zero_ranges, zero_lines = get_angle_ranges(0, tolerance)
    for idx, (low, high) in enumerate(zero_ranges):
        low_val = low if isinstance(low, (int, float)) else low[0] if len(low) > 0 else low
        high_val = high if isinstance(high, (int, float)) else high[0] if len(high) > 0 else high
        center_line = zero_lines[idx]
        
        if high_val < y_min or low_val > y_max:
            continue
        ax.axhspan(low_val, high_val, alpha=0.15, color='blue')
        ax.axhline(y=center_line, color='blue', linestyle='--', linewidth=1.5, alpha=0.7)
        
        mid_y = (low_val + high_val) / 2
        label_x = time_data[0] + (time_data[-1] - time_data[0]) * 0.02
        if low_val >= -20 and low_val <= 20:
            ax.text(label_x, mid_y, f'回正\n0°±{tolerance}°', 
                   fontsize=8, color='blue', va='center', alpha=0.8,
                   bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7))
        else:
            ax.text(label_x, mid_y, f'回正\n{center_line:.0f}°±{tolerance}°', 
                   fontsize=7, color='blue', va='center', alpha=0.7,
                   bbox=dict(boxstyle='round,pad=0.1', facecolor='white', alpha=0.6))
    
    # 绘制各目标方向范围和中心虚线
    for instr in instructions:
        target_angle = target_directions[instr]
        ranges, lines = get_angle_ranges(target_angle, tolerance)
        
        for idx, (low, high) in enumerate(ranges):
            low_val = low if isinstance(low, (int, float)) else low[0] if len(low) > 0 else low
            high_val = high if isinstance(high, (int, float)) else high[0] if len(high) > 0 else high
            center_line = lines[idx]
            
            if high_val < y_min or low_val > y_max:
                continue
            
            ax.axhspan(low_val, high_val, alpha=0.15, color='green')
            ax.axhline(y=center_line, color='black', linestyle='--', linewidth=1, alpha=0.8)
            
            mid_y = (low_val + high_val) / 2
            label_x = time_data[0] + (time_data[-1] - time_data[0]) * 0.02
            if abs(center_line - target_angle) < 10:
                ax.text(label_x, mid_y, f'{instr}\n{target_angle}°±{tolerance}°', 
                       fontsize=8, color='green', va='center', alpha=0.8,
                       bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7))
            else:
                ax.text(label_x, mid_y, f'{instr}\n{center_line:.0f}°±{tolerance}°', 
                       fontsize=7, color='green', va='center', alpha=0.6,
                       bbox=dict(boxstyle='round,pad=0.1', facecolor='white', alpha=0.5))

def process_single_csv(filepath, combined_yaw_plots=None):
    """处理单个CSV文件，返回分析结果"""
    filename = os.path.basename(filepath)
    file_info = parse_filename(filename)
    if file_info is None:
        print(f"警告: 无法解析文件名 {filename}")
        return None
    
    print(f"\n处理: {filename}")
    
    # 读取数据
    df = pd.read_csv(filepath, skiprows=6)
    
    # ==================== 最先进行：空白帧插值 ====================
    data_columns = [col for col in df.columns if col not in ['Frame', 'Time']]
    missing_count = df[data_columns].isna().any(axis=1).sum()
    if missing_count > 0:
        print(f"  发现 {missing_count} 个空白帧，正在进行线性插值...")
        df[data_columns] = df[data_columns].interpolate(method='linear', limit_direction='both')
        df[data_columns] = df[data_columns].ffill().bfill()
        print(f"  插值完成")
    else:
        print(f"  无空白帧")
    # ============================================================
    
    # 获取指令顺序
    instructions, target_directions = get_instructions_and_targets(file_info['nav_method'])
    
    # 提取数据
    time = df['Time'].values
    rot_x = df['X'].values
    rot_y = df['Y'].values
    rot_z = df['Z'].values
    rot_w = df['W'].values
    
    # 四元数转Yaw角
    yaw_rad = np.array([quaternion_to_yaw(rot_x[i], rot_y[i], rot_z[i], rot_w[i]) for i in range(len(rot_x))])
    yaw_deg_original = np.degrees(yaw_rad)
    
    # 角速度
    angular_vel = df['ZPalstance'].values
    angular_vel_deg = np.degrees(angular_vel)
    
    # 填充NaN
    angular_vel_series = pd.Series(angular_vel_deg)
    angular_vel_series = angular_vel_series.interpolate()
    angular_vel_series = angular_vel_series.bfill()
    angular_vel_series = angular_vel_series.ffill()
    angular_vel_deg = angular_vel_series.values
    
    dt = np.diff(time)
    
    # 找到第一个有效角度
    first_valid = np.where(~np.isnan(yaw_deg_original))[0][0]
    initial_angle = yaw_deg_original[first_valid]
    
    # 积分
    angle_change = np.cumsum(angular_vel_deg[first_valid:-1] * dt[first_valid:])
    yaw_integrated = np.zeros_like(yaw_deg_original)
    yaw_integrated[:first_valid] = np.nan
    yaw_integrated[first_valid] = initial_angle
    yaw_integrated[first_valid+1:] = initial_angle + angle_change
    
    # 修正跳变
    yaw_quat_clean = yaw_deg_original.copy()
    for i in range(1, len(yaw_quat_clean)):
        if not np.isnan(yaw_quat_clean[i]) and not np.isnan(yaw_quat_clean[i-1]):
            diff = yaw_quat_clean[i] - yaw_quat_clean[i-1]
            if diff > 300:
                yaw_quat_clean[i:] = yaw_quat_clean[i:] - 360
            elif diff < -300:
                yaw_quat_clean[i:] = yaw_quat_clean[i:] + 360
    
    # 去除漂移
    valid_idx = ~np.isnan(yaw_quat_clean)
    if np.sum(valid_idx) > 0:
        bias = yaw_quat_clean[valid_idx] - yaw_integrated[valid_idx]
        bias_smooth = np.zeros_like(yaw_integrated)
        bias_smooth[valid_idx] = bias
        bias_series = pd.Series(bias_smooth)
        bias_series = bias_series.interpolate()
        bias_series = bias_series.bfill()
        bias_series = bias_series.ffill()
        bias_smooth = bias_series.values
        yaw_deg_final = yaw_integrated + bias_smooth
    else:
        yaw_deg_final = yaw_integrated
    
    # 基线校正
    baseline = np.median(yaw_deg_final[:int(2.0 / (time[1] - time[0]))])
    yaw_deg_final = yaw_deg_final - baseline
    
    # 重新计算角速度
    yaw_rate_final = np.diff(yaw_deg_final) / dt
    
    print(f"基线校正完成，初始角度: {baseline:.1f}°")
    
    # ==================== 自动读取起止时间 ====================
    # 原程序在这里显示交互窗口并手动点击14次。
    # 现在直接根据CSV文件名，从恢复后的Excel读取7组开始/结束时间。
    try:
        click_points = load_click_points_from_excel(filename, len(instructions))
    except Exception as exc:
        print(f"读取自动标记点失败: {exc}")
        return None

    print("已从Excel读取7组转体起止时间：")
    for i in range(len(instructions)):
        print(
            f"  第{i + 1}段 {instructions[i]}: "
            f"{click_points[i * 2]:.6f}–{click_points[i * 2 + 1]:.6f} s"
        )
    # ==========================================================
    
    # 处理点击的点
    results = []
    for i in range(len(instructions)):
        start_time = click_points[i * 2]
        end_time = click_points[i * 2 + 1]
        
        start_idx = np.argmin(np.abs(time - start_time))
        end_idx = np.argmin(np.abs(time - end_time))
        
        pre_start = max(0, start_idx - 10)
        pre_angle = np.mean(yaw_deg_final[pre_start:start_idx])
        
        post_end = min(len(yaw_deg_final) - 1, end_idx + 10)
        post_angle = np.mean(yaw_deg_final[end_idx:post_end])
        
        actual_turn = post_angle - pre_angle
        target = instructions[i]
        target_angle = target_directions[target]
        
        # 使用新的误差计算函数（对后方向取最小值）
        error = calculate_error(actual_turn, target_angle)
        duration = time[end_idx] - time[start_idx]
        avg_speed = abs(actual_turn) / duration if duration > 0 else 0
        
        results.append({
            'filename': filename,
            'participant': file_info['participant'],
            'nav_method': file_info['nav_method'],
            'turn_num': i + 1,
            'direction': target,
            'target_angle': target_angle,
            'start_time_s': round(float(time[start_idx]), 6),
            'end_time_s': round(float(time[end_idx]), 6),
            'start_frame': int(df['Frame'].iloc[start_idx]),
            'end_frame': int(df['Frame'].iloc[end_idx]),
            'actual_angle': round(actual_turn, 1),
            'error': round(error, 1),
            'abs_error': round(abs(error), 1),
            'duration': round(duration, 2),
            'avg_speed': round(avg_speed, 1)
        })
    
    # 只收集最终PDF需要的曲线数据，不导出任何中间文件。
    if combined_yaw_plots is not None:
        combined_yaw_plots.append({
            'filename': filename,
            'participant': file_info['participant'],
            'participant_num': file_info['participant_num'],
            'nav_method': file_info['nav_method'],
            'time': time.copy(),
            'yaw': yaw_deg_final.copy(),
            'intervals': [
                (click_points[i * 2], click_points[i * 2 + 1])
                for i in range(len(instructions))
            ]
        })
    return results

    # 以下为原程序的中间结果导出代码；PDF专用版本不会执行。
    # 保存个体结果
    df_result = pd.DataFrame(results)
    result_filename = f"{filename}_结果.xlsx"
    result_path = os.path.join(INDIVIDUAL_FOLDER, result_filename)
    df_result.to_excel(result_path, index=False)
    print(f"结果已保存: {result_path}")

    # 单独保存该实验的7组起止时间
    turn_times_columns = [
        'filename', 'participant', 'nav_method', 'turn_num', 'direction',
        'start_time_s', 'end_time_s', 'start_frame', 'end_frame'
    ]
    turn_times_path = os.path.join(
        INDIVIDUAL_FOLDER, f"{filename}_转体时间点.xlsx"
    )
    df_result[turn_times_columns].to_excel(turn_times_path, index=False)
    print(f"起止时间已保存: {turn_times_path}")
    
    # 绘制个体分析图
    # 图1：Yaw角曲线
    fig_yaw, ax_yaw = plt.subplots(figsize=(14, 8))
    ax_yaw.plot(time, yaw_deg_final, 'b-', linewidth=1.5)
    for i, r in enumerate(results):
        start_idx = np.argmin(np.abs(time - click_points[i*2]))
        end_idx = np.argmin(np.abs(time - click_points[i*2+1]))
        ax_yaw.axvspan(time[start_idx], time[end_idx], alpha=0.3, color='steelblue')
    ax_yaw.set_xlabel('时间 (s)', fontsize=12)
    ax_yaw.set_ylabel('Yaw角 (度)', fontsize=12)
    ax_yaw.set_title(f'{filename} - XOY平面角度随时间变化', fontsize=14)
    ax_yaw.grid(True, alpha=0.3)
    ax_yaw.axhline(y=0, color='k', linestyle='--', alpha=0.5)
    fig_yaw.tight_layout()

    # 每张图仍单独保存为PNG
    fig_yaw.savefig(
        os.path.join(INDIVIDUAL_FOLDER, f'{filename}_1_Yaw角曲线.png'),
        dpi=150
    )
    if combined_yaw_plots is not None:
        combined_yaw_plots.append({
            'filename': filename,
            'participant': file_info['participant'],
            'participant_num': file_info['participant_num'],
            'nav_method': file_info['nav_method'],
            'time': time.copy(),
            'yaw': yaw_deg_final.copy(),
            'intervals': [
                (click_points[i * 2], click_points[i * 2 + 1])
                for i in range(len(instructions))
            ]
        })
    plt.close(fig_yaw)
    
    # 图2：角速度曲线
    plt.figure(figsize=(14, 8))
    plt.plot(time[:-1], yaw_rate_final, 'r-', linewidth=1)
    plt.xlabel('时间 (s)', fontsize=12)
    plt.ylabel('角速度 (度/秒)', fontsize=12)
    plt.title(f'{filename} - 角速度随时间变化', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.axhline(y=0, color='k', linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(INDIVIDUAL_FOLDER, f'{filename}_2_角速度曲线.png'), dpi=150)
    plt.close()
    
    # 图3：目标角度 vs 实际转动角度对比
    target_angles = [r['target_angle'] for r in results]
    actual_turns = [r['actual_angle'] for r in results]
    x_pos = np.arange(len(instructions))
    width = 0.35
    
    plt.figure(figsize=(12, 8))
    bars1 = plt.bar(x_pos - width/2, target_angles, width, label='目标角度', color='steelblue')
    bars2 = plt.bar(x_pos + width/2, actual_turns, width, label='实际转动', color='coral')
    plt.xticks(x_pos, instructions, fontsize=11)
    plt.ylabel('角度 (度)', fontsize=12)
    plt.title(f'{filename} - 目标角度 vs 实际转动角度对比', fontsize=14)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3, axis='y')
    for bar, val in zip(bars1, target_angles):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, f'{val}°', ha='center', fontsize=9)
    for bar, val in zip(bars2, actual_turns):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, f'{val:.0f}°', ha='center', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(INDIVIDUAL_FOLDER, f'{filename}_3_目标vs实际对比.png'), dpi=150)
    plt.close()
    
    # 图4：误差柱状图
    errors = [r['error'] for r in results]
    colors = ['green' if e >= 0 else 'red' for e in errors]
    plt.figure(figsize=(12, 8))
    bars = plt.bar(x_pos, errors, color=colors)
    plt.xticks(x_pos, instructions, fontsize=11)
    plt.ylabel('误差 (度)', fontsize=12)
    plt.title(f'{filename} - 各方向转向误差（正=转过了，负=转少了）', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')
    plt.axhline(y=0, color='black', linestyle='-', linewidth=1)
    for bar, err in zip(bars, errors):
        offset = 3 if err >= 0 else -8
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + offset,
                 f'{err:.1f}°', ha='center', va='bottom' if err >= 0 else 'top', fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(INDIVIDUAL_FOLDER, f'{filename}_4_误差柱状图.png'), dpi=150)
    plt.close()
    
    # 图5：耗时柱状图
    times = [r['duration'] for r in results]
    plt.figure(figsize=(12, 8))
    bars = plt.bar(x_pos, times, color='steelblue')
    plt.xticks(x_pos, instructions, fontsize=11)
    plt.ylabel('耗时 (秒)', fontsize=12)
    plt.title(f'{filename} - 各方向转向耗时', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')
    for bar, t in zip(bars, times):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                 f'{t:.2f}s', ha='center', va='bottom', fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(INDIVIDUAL_FOLDER, f'{filename}_5_耗时柱状图.png'), dpi=150)
    plt.close()
    
    # 图6：平均角速度柱状图
    avg_speeds = [r['avg_speed'] for r in results]
    plt.figure(figsize=(12, 8))
    bars = plt.bar(x_pos, avg_speeds, color='coral')
    plt.xticks(x_pos, instructions, fontsize=11)
    plt.ylabel('平均角速度 (度/秒)', fontsize=12)
    plt.title(f'{filename} - 各方向转向平均角速度', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')
    for bar, v in zip(bars, avg_speeds):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                 f'{v:.1f}°/s', ha='center', va='bottom', fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(INDIVIDUAL_FOLDER, f'{filename}_6_平均角速度柱状图.png'), dpi=150)
    plt.close()
    
    return results

def save_combined_yaw_pdf(plot_data, output_path):
    """
    将20个实验的Yaw曲线排在同一页PDF中。

    固定布局为4行×5列：
    第1行为BP1–BP5 helmet；
    第2行为BP1–BP5 voice；
    第3行为BP6–BP10 helmet；
    第4行为BP6–BP10 voice。
    参与者使用公开编号BP1–BP10。
    每张图的X轴根据自身实验时长设置，并固定显示5个均匀刻度（包括0）。
    Y轴保持各自自适应。
    """
    if not plot_data:
        return

    item_lookup = {
        (item['participant_num'], item['nav_method']): item
        for item in plot_data
    }

    nrows, ncols = 4, 5
    # 210 mm宽 × 约70 mm高：对应纵向A4纸顶部约四分之一版面
    figsize = (8.27, 2.75)
    arranged_items = []
    row_specs = [
        ('helmet', DISPLAY_PATIENT_ORDER[:5], 'Helmet'),
        ('voice', DISPLAY_PATIENT_ORDER[:5], 'Voice'),
        ('helmet', DISPLAY_PATIENT_ORDER[5:], 'Helmet'),
        ('voice', DISPLAY_PATIENT_ORDER[5:], 'Voice')
    ]
    for row, (method, patient_group, row_label) in enumerate(row_specs):
        for col, participant_num in enumerate(patient_group):
            arranged_items.append(
                (
                    row,
                    col,
                    item_lookup.get((participant_num, method)),
                    DISPLAY_PATIENT_LABELS[participant_num],
                    row_label
                )
            )

    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, squeeze=False)

    for row, col, item, display_label, row_label in arranged_items:
        ax = axes[row, col]
        if item is None:
            ax.axis('off')
            continue

        ax.plot(item['time'], item['yaw'], color='blue', linewidth=0.55)
        for start_time, end_time in item['intervals']:
            ax.axvspan(
                start_time, end_time, alpha=0.25,
                color='steelblue', linewidth=0
            )

        ax.axhline(
            y=0, color='black', linestyle='--',
            linewidth=0.45, alpha=0.55
        )

        # 每张图固定显示5个均匀刻度（包括0）。
        # 步长根据自身时长向上取整到整秒。
        # 最后一个刻度最多只比实际结束时间多几秒，避免产生大片空白。
        finite_time = np.asarray(item['time'], dtype=float)
        finite_time = finite_time[np.isfinite(finite_time)]
        if len(finite_time) > 0:
            time_max = float(np.max(finite_time))
            tick_step = max(1.0, float(np.ceil(time_max / 4.0)))

            x_ticks = np.arange(5, dtype=float) * tick_step
            ax.set_xlim(0, x_ticks[-1])
            ax.set_xticks(x_ticks)

        ax.set_title(display_label, fontsize=5.3, pad=0.8)
        if col == 0:
            ax.set_ylabel(row_label, fontsize=5.0, labelpad=2)
        ax.grid(True, alpha=0.22, linewidth=0.35)
        ax.tick_params(
            axis='both', labelsize=3.2,
            length=1.0, width=0.35, pad=0.6
        )
        ax.locator_params(axis='y', nbins=5)
        # 强制每个曲线坐标框呈扁平形状
        ax.set_box_aspect(0.28)
        for spine in ax.spines.values():
            spine.set_linewidth(0.45)

    fig.supxlabel('Time (s)', fontsize=5.5, y=0.025)
    fig.supylabel('Yaw angle (°)', fontsize=5.5, x=0.006)
    fig.subplots_adjust(
        left=0.06, right=0.998, bottom=0.12, top=0.96,
        wspace=0.22, hspace=0.12
    )
    fig.savefig(output_path, format='pdf')
    plt.close(fig)

# ==================== 批量处理主程序 ====================
def main():
    print("=" * 60)
    print("转体实验数据分析 - 批量处理")
    print("=" * 60)
    print(f"输入文件夹: {INPUT_FOLDER}")
    print(f"输出文件夹: {OUTPUT_FOLDER}")
    print(f"标记点Excel: {MARKER_EXCEL}")
    print()

    if not os.path.exists(MARKER_EXCEL):
        print(f"错误: 未找到标记点Excel: {MARKER_EXCEL}")
        print("请确认 Processed_data/Turning_fixed_intervals.xlsx 存在。")
        return
    
    # 获取所有CSV文件
    csv_files = sorted(glob(os.path.join(INPUT_FOLDER, '*.csv')))
    print(f"找到 {len(csv_files)} 个CSV文件")
    
    if len(csv_files) == 0:
        print("错误: 未找到CSV文件!")
        return
    
    # 处理所有文件
    all_results = []
    failed_files = []
    combined_yaw_plots = []

    # 先处理20个实验并收集用于单页汇总的曲线
    for i, filepath in enumerate(csv_files, 1):
        print(f"\n[{i}/{len(csv_files)}]", end="")
        results = process_single_csv(filepath, combined_yaw_plots)
        if results:
            all_results.extend(results)
        else:
            failed_files.append(os.path.basename(filepath))

    # 20张Yaw曲线排在同一个PDF页面中，不分页
    combined_pdf_path = os.path.join(
        OUTPUT_FOLDER, '20张Yaw角曲线汇总.pdf'
    )
    save_combined_yaw_pdf(combined_yaw_plots, combined_pdf_path)
    print(f"\n20张Yaw角曲线单页汇总PDF已保存: {combined_pdf_path}")

    # PDF专用版本到此结束：不再导出PNG、Excel或统计文件。
    return
    
    if len(all_results) == 0:
        print("错误: 没有成功处理的文件!")
        if failed_files:
            df_failed = pd.DataFrame({'失败文件': failed_files})
            df_failed.to_excel(os.path.join(FAILED_FOLDER, 'failed_files.xlsx'), index=False)
            print(f"\n失败文件记录已保存: {FAILED_FOLDER}/failed_files.xlsx")
        return
    
    # 转换为DataFrame
    df_all = pd.DataFrame(all_results)
    
    # 保存所有结果
    excel_path = os.path.join(OUTPUT_FOLDER, 'all_results.xlsx')
    df_all.to_excel(excel_path, index=False)
    print(f"\n所有结果已保存: {excel_path}")

    # 另外汇总保存全部20个实验、140段转体的起止时间
    all_turn_times_columns = [
        'filename', 'participant', 'nav_method', 'turn_num', 'direction',
        'start_time_s', 'end_time_s', 'start_frame', 'end_frame'
    ]
    all_turn_times_path = os.path.join(
        OUTPUT_FOLDER, 'all_turn_times.xlsx'
    )
    df_all[all_turn_times_columns].to_excel(all_turn_times_path, index=False)
    print(f"全部起止时间已保存: {all_turn_times_path}")
    
    # 保存失败文件记录
    if failed_files:
        df_failed = pd.DataFrame({'失败文件': failed_files})
        df_failed.to_excel(os.path.join(FAILED_FOLDER, 'failed_files.xlsx'), index=False)
        print(f"失败文件记录已保存: {FAILED_FOLDER}/failed_files.xlsx")
    
    # ==================== 统计分析 ====================
    # 按导航方式分组统计
    helmet_results = df_all[df_all['nav_method'] == 'helmet']
    voice_results = df_all[df_all['nav_method'] == 'voice']
    
    helmet_mean_error = helmet_results['abs_error'].mean()
    voice_mean_error = voice_results['abs_error'].mean()
    error_improvement = (voice_mean_error - helmet_mean_error) / voice_mean_error * 100 if voice_mean_error > 0 else 0
    
    helmet_mean_speed = helmet_results['avg_speed'].mean()
    voice_mean_speed = voice_results['avg_speed'].mean()
    speed_improvement = (helmet_mean_speed - voice_mean_speed) / voice_mean_speed * 100 if voice_mean_speed > 0 else 0
    
    print("\n" + "=" * 60)
    print("整体统计结果")
    print("=" * 60)
    print(f"Helmet 平均绝对误差: {helmet_mean_error:.2f}°")
    print(f"Voice 平均绝对误差: {voice_mean_error:.2f}°")
    print(f"精度提升: {error_improvement:+.1f}%")
    print(f"Helmet 平均角速度: {helmet_mean_speed:.2f}°/s")
    print(f"Voice 平均角速度: {voice_mean_speed:.2f}°/s")
    print(f"角速度提升: {speed_improvement:+.1f}%")
    
    # ==================== 绘制对比图 ====================
    # 图1：整体误差对比箱线图
    fig1, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1 = axes[0]
    helmet_errors = helmet_results['abs_error'].values
    voice_errors = voice_results['abs_error'].values
    bp1 = ax1.boxplot([helmet_errors, voice_errors], tick_labels=['Helmet', 'Voice'], patch_artist=True)
    bp1['boxes'][0].set_facecolor('lightblue')
    bp1['boxes'][1].set_facecolor('lightcoral')
    ax1.set_ylabel('绝对误差 (度)')
    ax1.set_title(f'绝对误差对比\nHelmet: {helmet_mean_error:.2f}±{helmet_results["abs_error"].std():.2f}° | Voice: {voice_mean_error:.2f}±{voice_results["abs_error"].std():.2f}°\nHelmet提升: {error_improvement:+.1f}%')
    ax1.grid(True, alpha=0.3)
    
    ax2 = axes[1]
    helmet_speeds = helmet_results['avg_speed'].values
    voice_speeds = voice_results['avg_speed'].values
    bp2 = ax2.boxplot([helmet_speeds, voice_speeds], tick_labels=['Helmet', 'Voice'], patch_artist=True)
    bp2['boxes'][0].set_facecolor('lightblue')
    bp2['boxes'][1].set_facecolor('lightcoral')
    ax2.set_ylabel('平均角速度 (度/秒)')
    ax2.set_title(f'角速度对比\nHelmet: {helmet_mean_speed:.2f}±{helmet_results["avg_speed"].std():.2f}°/s | Voice: {voice_mean_speed:.2f}±{voice_results["avg_speed"].std():.2f}°/s\nHelmet提升: {speed_improvement:+.1f}%')
    ax2.grid(True, alpha=0.3)
    
    plt.suptitle('Helmet vs Voice - 整体性能对比')
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARE_FOLDER, 'overall_comparison.png'), dpi=150)
    plt.close()
    
    # 图2：各方向误差对比
    directions_order = ['左上', '右', '左下', '右上', '后', '左', '右下']
    direction_labels = ['左上(45°)', '右(-90°)', '左下(135°)', '右上(-45°)', '后(180°/-180°)', '左(90°)', '右下(-135°)']
    
    helmet_by_dir = []
    voice_by_dir = []
    
    for instr in directions_order:
        helmet_dir = helmet_results[helmet_results['direction'] == instr]['abs_error'].values
        voice_dir = voice_results[voice_results['direction'] == instr]['abs_error'].values
        helmet_by_dir.append(helmet_dir if len(helmet_dir) > 0 else [0])
        voice_by_dir.append(voice_dir if len(voice_dir) > 0 else [0])
    
    fig2, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(direction_labels))
    width = 0.35
    helmet_means = [np.mean(d) for d in helmet_by_dir]
    voice_means = [np.mean(d) for d in voice_by_dir]
    
    bars1 = ax.bar(x - width/2, helmet_means, width, label='Helmet', color='lightblue')
    bars2 = ax.bar(x + width/2, voice_means, width, label='Voice', color='lightcoral')
    
    for i, (h, v) in enumerate(zip(helmet_means, voice_means)):
        improvement = (v - h) / v * 100 if v > 0 else 0
        ax.annotate(f'{h:.1f}', xy=(i - width/2, h), xytext=(0, 3), textcoords="offset points", ha='center', fontsize=8)
        ax.annotate(f'{v:.1f}', xy=(i + width/2, v), xytext=(0, 3), textcoords="offset points", ha='center', fontsize=8)
        ax.annotate(f'↓{improvement:.0f}%', xy=(i, max(h, v) + 2), ha='center', fontsize=8, color='green')
    
    ax.set_xlabel('目标方向')
    ax.set_ylabel('绝对误差 (度)')
    ax.set_title('各方向绝对误差对比')
    ax.set_xticks(x)
    ax.set_xticklabels(direction_labels, rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARE_FOLDER, 'direction_error_comparison.png'), dpi=150)
    plt.close()
    
    # 图3：各参与者平均误差对比
    fig3, ax = plt.subplots(figsize=(14, 6))
    participants = sorted(df_all['participant'].unique())
    helmet_participant_errors = []
    voice_participant_errors = []
    
    for p in participants:
        helmet_p = df_all[(df_all['participant'] == p) & (df_all['nav_method'] == 'helmet')]['abs_error'].mean()
        voice_p = df_all[(df_all['participant'] == p) & (df_all['nav_method'] == 'voice')]['abs_error'].mean()
        helmet_participant_errors.append(helmet_p if not np.isnan(helmet_p) else 0)
        voice_participant_errors.append(voice_p if not np.isnan(voice_p) else 0)
    
    x = np.arange(len(participants))
    width = 0.35
    bars1 = ax.bar(x - width/2, helmet_participant_errors, width, label='Helmet', color='lightblue')
    bars2 = ax.bar(x + width/2, voice_participant_errors, width, label='Voice', color='lightcoral')
    
    for i, (h, v) in enumerate(zip(helmet_participant_errors, voice_participant_errors)):
        ax.annotate(f'{h:.1f}', xy=(i - width/2, h), xytext=(0, 3), textcoords="offset points", ha='center', fontsize=8)
        ax.annotate(f'{v:.1f}', xy=(i + width/2, v), xytext=(0, 3), textcoords="offset points", ha='center', fontsize=8)
    
    ax.set_xlabel('参与者')
    ax.set_ylabel('平均绝对误差 (度)')
    ax.set_title('各参与者平均绝对误差对比')
    ax.set_xticks(x)
    ax.set_xticklabels(participants)
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARE_FOLDER, 'participant_error_comparison.png'), dpi=150)
    plt.close()
    
    # 保存统计汇总
    summary_stats = {
        '指标': ['平均绝对误差(°)', '平均角速度(°/s)'],
        'Helmet_mean': [helmet_mean_error, helmet_mean_speed],
        'Helmet_std': [helmet_results['abs_error'].std(), helmet_results['avg_speed'].std()],
        'Voice_mean': [voice_mean_error, voice_mean_speed],
        'Voice_std': [voice_results['abs_error'].std(), voice_results['avg_speed'].std()],
        'Helmet提升(%)': [error_improvement, speed_improvement]
    }
    df_stats = pd.DataFrame(summary_stats)
    df_stats.to_excel(os.path.join(STATS_FOLDER, 'summary_statistics.xlsx'), index=False)
    
    # 各方向统计
    direction_stats = []
    for instr, label in zip(directions_order, direction_labels):
        helmet_dir = helmet_results[helmet_results['direction'] == instr]
        voice_dir = voice_results[voice_results['direction'] == instr]
        direction_stats.append({
            '方向': label,
            'Helmet_误差均值': helmet_dir['abs_error'].mean() if len(helmet_dir) > 0 else np.nan,
            'Helmet_误差标准差': helmet_dir['abs_error'].std() if len(helmet_dir) > 0 else np.nan,
            'Voice_误差均值': voice_dir['abs_error'].mean() if len(voice_dir) > 0 else np.nan,
            'Voice_误差标准差': voice_dir['abs_error'].std() if len(voice_dir) > 0 else np.nan,
            'Helmet提升(%)': ((voice_dir['abs_error'].mean() - helmet_dir['abs_error'].mean()) / voice_dir['abs_error'].mean() * 100) if len(helmet_dir) > 0 and len(voice_dir) > 0 and voice_dir['abs_error'].mean() > 0 else np.nan
        })
    df_dir_stats = pd.DataFrame(direction_stats)
    df_dir_stats.to_excel(os.path.join(STATS_FOLDER, 'direction_statistics.xlsx'), index=False)
    
    print("\n" + "=" * 60)
    print("分析完成!")
    print(f"结果保存在: {OUTPUT_FOLDER}")
    print("=" * 60)

if __name__ == '__main__':
    main()
