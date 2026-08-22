import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import os
from pathlib import Path

# 设置字体
plt.rcParams['font.sans-serif'] = ['Arial']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
PROJECT_ROOT = Path(__file__).resolve().parents[2]
file_path = PROJECT_ROOT / 'Source_data' / 'Fig4b_turning_source_data.xlsx'
df = pd.read_excel(file_path)

# 创建保存图片的文件夹
output_dir = '转体实验分析'
os.makedirs(output_dir, exist_ok=True)

# 方向定义（按照目标角度排序，从-180°开始到135°结束）
direction_angles = [-180, -135, -90, -45, 45, 90, 135]
# 对应的方向名称
direction_names = ['后', '右下', '右', '右上', '左上', '左', '左下']

# 参与者列表
participants = sorted(
    df['participant'].unique(),
    key=lambda x: int(str(x).replace('BP', ''))
)
n_participants = len(participants)

# 固定参与者颜色，与文章 Fig. 4b 保持一致
color_dict = {
    'BP1': 'red',
    'BP2': 'green',
    'BP3': 'orange',
    'BP4': 'purple',
    'BP5': 'brown',
    'BP6': 'pink',
    'BP7': 'cyan',
    'BP8': 'magenta',
    'BP9': 'lime',
    'BP10': 'blue'
}

marker = 'D'

print("=" * 80)
print("Start plotting...")
print("=" * 80)

# ==================== Figure 1: Boxplot with individual data points ====================
print("\n1. Plotting boxplot...")
print("Note: The horizontal line inside each box represents the MEDIAN.")
print("Note: The black square represents the MEAN.")

# 图片宽高比1:2
fig1, ax1 = plt.subplots(figsize=(5, 6))

# 准备数据
helmet_data_per_direction = []
voice_data_per_direction = []
positions_helmet = []
positions_voice = []

for i, direction_name in enumerate(direction_names):
    # Helmet数据
    helmet_errors = df[(df['nav_method'] == 'helmet') & (df['direction'] == direction_name)]['abs_error'].values
    helmet_data_per_direction.append(helmet_errors)
    positions_helmet.append(i - 0.21)

    # Voice数据
    voice_errors = df[(df['nav_method'] == 'voice') & (df['direction'] == direction_name)]['abs_error'].values
    voice_data_per_direction.append(voice_errors)
    positions_voice.append(i + 0.21)

# 绘制箱线图 - Helmet用黑色实线，线条变细
bp_helmet = ax1.boxplot(helmet_data_per_direction, positions=positions_helmet,
                        widths=0.35, patch_artist=False,
                        showmeans=True,  # 显示平均值
                        meanprops=dict(marker='s', markerfacecolor='black',
                                      markeredgecolor='black', markersize=6),  # 黑色正方形，大小8
                        medianprops=dict(color='black', linewidth=0.8, linestyle='-'),  # 线宽从2改为1
                        boxprops=dict(color='black', linewidth=0.5, linestyle='-'),  # 线宽从1.5改为0.8
                        whiskerprops=dict(color='black', linewidth=0.5),  # 线宽从1改为0.8
                        capprops=dict(color='black', linewidth=0.5),  # 线宽从1改为0.8
                        flierprops=dict(marker='', markerfacecolor='gray',
                                       markeredgecolor='gray', markersize=3, alpha=0.5))

# 绘制箱线图 - Voice用灰色，线条变细
bp_voice = ax1.boxplot(voice_data_per_direction, positions=positions_voice,
                       widths=0.35, patch_artist=False,
                       showmeans=True,  # 显示平均值
                       meanprops=dict(marker='s', markerfacecolor='gray',
                                     markeredgecolor='gray', markersize=6),  # 灰色正方形，大小8
                       medianprops=dict(color='gray', linewidth=0.8, linestyle='-'),  # 线宽从2改为1
                       boxprops=dict(color='gray', linewidth=0.5, linestyle='-'),  # 线宽从1.5改为0.8
                       whiskerprops=dict(color='gray', linewidth=0.5),  # 线宽从1改为0.8
                       capprops=dict(color='gray', linewidth=0.5),  # 线宽从1改为0.8
                       flierprops=dict(marker='', markerfacecolor='gray',
                                      markeredgecolor='gray', markersize=3, alpha=0.5))

# 添加个体数据点（统一使用菱形，不同颜色，无边框，点更小）
'''for participant in participants:
    for i, direction_name in enumerate(direction_names):
        # Helmet数据点
        helmet_vals = df[(df['nav_method'] == 'helmet') &
                         (df['direction'] == direction_name) &
                         (df['participant'] == participant)]['abs_error'].values
        for val in helmet_vals:
            ax1.scatter(i - 0.21, val, color=color_dict[participant],
                        marker=marker, s=15,
                        edgecolor='none', linewidth=0, zorder=5)

        # Voice数据点
        voice_vals = df[(df['nav_method'] == 'voice') &
                        (df['direction'] == direction_name) &
                        (df['participant'] == participant)]['abs_error'].values
        for val in voice_vals:
            ax1.scatter(i + 0.21, val, color=color_dict[participant],
                        marker=marker, s=15,
                        edgecolor='none', linewidth=0, zorder=5)'''
# 添加个体数据点（统一使用菱形，不同颜色，无边框，点更小）
# 添加随机抖动
'''np.random.seed(42)  # 设置随机种子，确保每次运行结果一致

for participant in participants:
    for i, direction_name in enumerate(direction_names):
        # Helmet数据点
        helmet_vals = df[(df['nav_method'] == 'helmet') &
                         (df['direction'] == direction_name) &
                         (df['participant'] == participant)]['abs_error'].values
        for val in helmet_vals:
            # 添加X轴抖动：在箱线图中心位置 ±0.08 范围内随机偏移
            jitter = np.random.uniform(-0.05, 0.08)
            ax1.scatter(i - 0.21 + jitter, val, color=color_dict[participant],
                        marker=marker, s=15,
                        edgecolor='none', linewidth=0, zorder=5)

        # Voice数据点
        voice_vals = df[(df['nav_method'] == 'voice') &
                        (df['direction'] == direction_name) &
                        (df['participant'] == participant)]['abs_error'].values
        for val in voice_vals:
            # 添加X轴抖动：在箱线图中心位置 ±0.08 范围内随机偏移
            jitter = np.random.uniform(-0.05, 0.08)
            ax1.scatter(i + 0.21 + jitter, val, color=color_dict[participant],
                        marker=marker, s=15,
                        edgecolor='none', linewidth=0, zorder=5)
'''
# 设置x轴 - 只显示角度数字
ax1.set_xticks(range(len(direction_angles)))
ax1.set_xticklabels(direction_angles, fontsize=10)
ax1.set_xlabel('Target Direction (degrees)', fontsize=11)
ax1.set_ylabel('Absolute Error (degrees)', fontsize=11)
# 没有标题
#ax1.grid(True, alpha=0.3, axis='y')

# Y轴步长：最大值在20°以下时为1°
max_error = max(df['abs_error'])
if max_error <= 20:
    y_ticks = np.arange(0, max_error + 2, 1)
    ax1.set_yticks(y_ticks)
#ax1.set_ylim(-1, max_error + 5)
ax1.set_ylim(-1, 15)
# 添加图例
legend_elements = []
for participant in participants:
    legend_elements.append(plt.Line2D([0], [0], marker=marker,
                                      color='w', markerfacecolor=color_dict[participant],
                                      markersize=6, label=participant,
                                      markeredgecolor='none', markeredgewidth=0))
# Helmet图例：黑色实线 + 黑色正方形
legend_elements.append(plt.Line2D([0], [0], color='black', linewidth=1, label='Helmet'))
legend_elements.append(plt.Line2D([0], [0], marker='s', color='w',
                                  markerfacecolor='black', markersize=8, label='Helmet Mean'))
# Voice图例：黑色实线 + 灰色正方形
legend_elements.append(plt.Line2D([0], [0], color='black', linewidth=1, label='Voice'))
legend_elements.append(plt.Line2D([0], [0], marker='s', color='w',
                                  markerfacecolor='gray', markersize=8, label='Voice Mean'))

ax1.legend(handles=legend_elements, loc='upper left', fontsize=7, ncol=2)
# 修改坐标线框宽度
for spine in ax1.spines.values():
    spine.set_linewidth(0.5)  # 改为你想要的宽度，默认通常是1

# 修改刻度线宽度和长度
ax1.tick_params(axis='both', width=0.5, length=3, direction='out')
plt.tight_layout()

# 保存图1
png_path1 = os.path.join(output_dir, 'boxplot_absolute_errors5.png')
svg_path1 = os.path.join(output_dir, 'boxplot_absolute_errors5.svg')
pdf_path1 = os.path.join(output_dir, 'boxplot_absolute_errors5.pdf')
plt.savefig(png_path1, dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig(svg_path1, format='svg', bbox_inches='tight', facecolor='white')
plt.savefig(pdf_path1, format='pdf', bbox_inches='tight', facecolor='white')
print(f"  Saved: {png_path1}")
print(f"  Saved: {svg_path1}")
print(f"  Saved: {pdf_path1}")
plt.show()

# ==================== Figure 2: Dual Y-axis plot ====================
print("\n2. Plotting dual Y-axis plot...")

fig2, ax_left = plt.subplots(figsize=(5, 10))

# 计算每个方向两种导航方式的平均值和标准差
helmet_error_means = []
helmet_error_stds = []
voice_error_means = []
voice_error_stds = []
helmet_speed_means = []
helmet_speed_stds = []
voice_speed_means = []
voice_speed_stds = []

for direction_name in direction_names:
    # 误差数据
    helmet_err = df[(df['nav_method'] == 'helmet') & (df['direction'] == direction_name)]['abs_error']
    voice_err = df[(df['nav_method'] == 'voice') & (df['direction'] == direction_name)]['abs_error']
    helmet_error_means.append(helmet_err.mean())
    helmet_error_stds.append(helmet_err.std())
    voice_error_means.append(voice_err.mean())
    voice_error_stds.append(voice_err.std())

    # 角速度数据
    helmet_spd = df[(df['nav_method'] == 'helmet') & (df['direction'] == direction_name)]['avg_speed']
    voice_spd = df[(df['nav_method'] == 'voice') & (df['direction'] == direction_name)]['avg_speed']
    helmet_speed_means.append(helmet_spd.mean())
    helmet_speed_stds.append(helmet_spd.std())
    voice_speed_means.append(voice_spd.mean())
    voice_speed_stds.append(voice_spd.std())

x = np.arange(len(direction_angles))
width = 0.35

# 左Y轴：绝对误差（柱状图）
bars1 = ax_left.bar(x - width / 2, helmet_error_means, width, yerr=helmet_error_stds,
                    capsize=3, label='Helmet Error', color='lightblue',
                    error_kw={'ecolor': 'black', 'linewidth': 1})
bars2 = ax_left.bar(x + width / 2, voice_error_means, width, yerr=voice_error_stds,
                    capsize=3, label='Voice Error', color='lightcoral',
                    error_kw={'ecolor': 'black', 'linewidth': 1})

ax_left.set_xlabel('Target Direction (degrees)', fontsize=11)
ax_left.set_ylabel('Absolute Error (degrees)', fontsize=11, color='black')
ax_left.tick_params(axis='y', labelcolor='black')
ax_left.set_xticks(x)
ax_left.set_xticklabels(direction_angles, fontsize=10)
#ax_left.grid(True, alpha=0.3, axis='y')

# Y轴步长：最大值在20°以下时为1°
max_error_val = max(max(helmet_error_means + voice_error_means), 0)
y_max = max(max_error_val + 10, 20)
if max_error_val <= 20:
    y_ticks_left = np.arange(0, y_max + 1, 1)
    ax_left.set_yticks(y_ticks_left)
ax_left.set_ylim(0, y_max)

# 右Y轴：角速度（折线图）
ax_right = ax_left.twinx()
ax_right.plot(x - width / 2, helmet_speed_means, 'o-', color='blue', linewidth=2,
              markersize=6, label='Helmet Speed')
ax_right.plot(x + width / 2, voice_speed_means, 's-', color='red', linewidth=2,
              markersize=6, label='Voice Speed')
ax_right.set_ylabel('Average Angular Velocity (deg/s)', fontsize=11, color='black')
ax_right.tick_params(axis='y', labelcolor='black')

# 添加误差线（角速度）
for i, (x_pos, mean, std) in enumerate(zip(x - width / 2, helmet_speed_means, helmet_speed_stds)):
    ax_right.errorbar(x_pos, mean, yerr=std, fmt='none', ecolor='blue',
                      capsize=3, alpha=0.5)
for i, (x_pos, mean, std) in enumerate(zip(x + width / 2, voice_speed_means, voice_speed_stds)):
    ax_right.errorbar(x_pos, mean, yerr=std, fmt='none', ecolor='red',
                      capsize=3, alpha=0.5)

# 合并图例
lines1, labels1 = ax_left.get_legend_handles_labels()
lines2, labels2 = ax_right.get_legend_handles_labels()
ax_left.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=9)

# 没有标题

plt.tight_layout()



''''# 保存图2
png_path2 = os.path.join(output_dir, 'dual_axis_error_speed2.png')
svg_path2 = os.path.join(output_dir, 'dual_axis_error_speed2.svg')
pdf_path2 = os.path.join(output_dir, 'dual_axis_error_speed2.pdf')
plt.savefig(png_path2, dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig(svg_path2, format='svg', bbox_inches='tight', facecolor='white')
plt.savefig(pdf_path2, format='pdf', bbox_inches='tight', facecolor='white')
print(f"  Saved: {png_path2}")
print(f"  Saved: {svg_path2}")
print(f"  Saved: {pdf_path2}")
plt.show()'''

print("\n" + "=" * 80)
print("All plots completed!")
print(f"Saved in: {output_dir}")
print("=" * 80)