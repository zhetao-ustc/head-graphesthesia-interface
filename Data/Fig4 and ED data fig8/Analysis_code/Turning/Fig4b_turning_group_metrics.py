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

# 输出文件夹（仅用于保存绘图结果）
OUTPUT_FOLDER = Path(__file__).resolve().parent / 'Fig4b_output'
OUTPUT_FOLDER.mkdir(exist_ok=True)

# 参与者列表
participants = sorted(df['participant'].unique(), key=lambda x: int(str(x).replace('BP', '')))
n_participants = len(participants)

print(f"Number of participants: {n_participants}")
print(f"Participants: {participants}")

# 参与者列表
participants = sorted(
    df['participant'].unique(),
    key=lambda x: int(str(x).replace('BP', ''))
)
n_participants = len(participants)

print(f"Number of participants: {n_participants}")
print(f"Participants: {participants}")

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


# ==================== 统计分析函数 ====================
def add_significance_bars(ax, x1, x2, y, p_value, bar_height=2):
    """添加显著性标注"""
    if p_value < 0.001:
        text = '***'
    elif p_value < 0.01:
        text = '**'
    elif p_value < 0.05:
        text = '*'
    else:
        text = 'n.s.'

    # 画线
    ax.plot([x1, x1, x2, x2], [y, y + bar_height, y + bar_height, y],
            color='black', linewidth=1)
    # 添加文字
    ax.text((x1 + x2) / 2, y + bar_height + 0.5, text,
            ha='center', va='bottom', fontsize=12, fontweight='bold')

    return text


# ==================== Figure 1: Mean Absolute Error (Helmet vs Voice) ====================
print("\n1. Plotting Mean Absolute Error: Helmet vs Voice...")

fig1, ax1 = plt.subplots(figsize=(4, 5))

# 计算每个参与者的平均绝对误差
helmet_error_means = []
voice_error_means = []

for participant in participants:
    helmet_err_mean = df[(df['nav_method'] == 'helmet') & (df['participant'] == participant)]['abs_error'].mean()
    voice_err_mean = df[(df['nav_method'] == 'voice') & (df['participant'] == participant)]['abs_error'].mean()
    helmet_error_means.append(helmet_err_mean)
    voice_error_means.append(voice_err_mean)

# 配对t检验
t_stat, p_value_error = stats.ttest_rel(helmet_error_means, voice_error_means)
print(f"\nMean Absolute Error - Paired t-test:")
print(f"  Helmet mean: {np.mean(helmet_error_means):.2f} ± {np.std(helmet_error_means):.2f}")
print(f"  Voice mean: {np.mean(voice_error_means):.2f} ± {np.std(voice_error_means):.2f}")
print(f"  t-statistic: {t_stat:.3f}")
print(f"  p-value: {p_value_error:.4f}")
if p_value_error < 0.05:
    print(f"  Conclusion: Helmet is SIGNIFICANTLY better than Voice (p < 0.05)")
else:
    print(f"  Conclusion: No significant difference")

# 箱线图位置
positions_helmet = [0]
positions_voice = [1]

# 绘制箱线图 - Helmet
bp_helmet = ax1.boxplot([helmet_error_means], positions=positions_helmet,
                        widths=0.35, patch_artist=False,
                        showmeans=True,
                        meanprops=dict(marker='s', markerfacecolor='black',
                                       markeredgecolor='black', markersize=6),
                        medianprops=dict(color='black', linewidth=0.8),
                        boxprops=dict(color='black', linewidth=0.5),
                        whiskerprops=dict(color='black', linewidth=0.5),
                        capprops=dict(color='black', linewidth=0.5),
                        flierprops=dict(marker='', alpha=0))

# 绘制箱线图 - Voice
bp_voice = ax1.boxplot([voice_error_means], positions=positions_voice,
                       widths=0.35, patch_artist=False,
                       showmeans=True,
                       meanprops=dict(marker='s', markerfacecolor='gray',
                                      markeredgecolor='gray', markersize=6),
                       medianprops=dict(color='gray', linewidth=0.8),
                       boxprops=dict(color='gray', linewidth=0.5),
                       whiskerprops=dict(color='gray', linewidth=0.5),
                       capprops=dict(color='gray', linewidth=0.5),
                       flierprops=dict(marker='', alpha=0))

# 添加个体数据点（每个参与者的平均值，带随机抖动）
np.random.seed(42)

for i, participant in enumerate(participants):
    # Helmet
    jitter = np.random.uniform(-0.15, 0.15)
    ax1.scatter(0 + jitter, helmet_error_means[i], color=color_dict[participant],
                marker=marker, s=25, edgecolor='none', zorder=5)

    # Voice
    jitter = np.random.uniform(-0.15, 0.15)
    ax1.scatter(1 + jitter, voice_error_means[i], color=color_dict[participant],
                marker=marker, s=25, edgecolor='none', zorder=5)

# 设置x轴
ax1.set_xticks([0, 1])
ax1.set_xticklabels(['Helmet', 'Voice'], fontsize=12)
ax1.set_xlabel('Navigation Method', fontsize=12)
ax1.set_ylabel('Mean Absolute Error (degrees)', fontsize=11)
ax1.grid(True, alpha=0.3, axis='y')

# Y轴范围
max_error = max(max(helmet_error_means), max(voice_error_means))
ax1.set_ylim(0, max_error + 8)

# 添加显著性标注
max_y = max_error + 5
sig_text = add_significance_bars(ax1, 0, 1, max_y, p_value_error, bar_height=1.5)

# 添加图例
legend_elements = []
for participant in participants:  # 只显示前8个避免太长
    legend_elements.append(plt.Line2D([0], [0], marker=marker,
                                      color='w', markerfacecolor=color_dict[participant],
                                      markersize=6, label=participant,
                                      markeredgecolor='none'))
legend_elements.append(plt.Line2D([0], [0], color='black', linewidth=1, label='Helmet'))
legend_elements.append(plt.Line2D([0], [0], color='gray', linewidth=1, label='Voice'))
legend_elements.append(plt.Line2D([0], [0], marker='s', color='w',
                                  markerfacecolor='black', markersize=8, label='Mean'))

ax1.legend(handles=legend_elements, loc='upper left', fontsize=7, ncol=2, framealpha=0.9)

# 修改坐标线框宽度
for spine in ax1.spines.values():
    spine.set_linewidth(0.5)

# 修改刻度线
ax1.tick_params(axis='both', width=0.5, length=3, direction='out')

plt.tight_layout()
fig1.savefig(OUTPUT_FOLDER / 'Fig4b_mean_absolute_error.pdf', bbox_inches='tight')
plt.show()

# ==================== Figure 2: Mean Angular Speed (Helmet vs Voice) ====================
print("\n2. Plotting Mean Angular Speed: Helmet vs Voice...")

fig2, ax2 = plt.subplots(figsize=(4, 5))

# 计算每个参与者的平均角速度
helmet_speed_means = []
voice_speed_means = []

for participant in participants:
    helmet_speed_mean = df[(df['nav_method'] == 'helmet') & (df['participant'] == participant)]['avg_speed'].mean()
    voice_speed_mean = df[(df['nav_method'] == 'voice') & (df['participant'] == participant)]['avg_speed'].mean()
    helmet_speed_means.append(helmet_speed_mean)
    voice_speed_means.append(voice_speed_mean)

# 配对t检验
t_stat_speed, p_value_speed = stats.ttest_rel(helmet_speed_means, voice_speed_means)
print(f"\nMean Angular Speed - Paired t-test:")
print(f"  Helmet mean: {np.mean(helmet_speed_means):.2f} ± {np.std(helmet_speed_means):.2f}")
print(f"  Voice mean: {np.mean(voice_speed_means):.2f} ± {np.std(voice_speed_means):.2f}")
print(f"  t-statistic: {t_stat_speed:.3f}")
print(f"  p-value: {p_value_speed:.4f}")
if p_value_speed < 0.05:
    print(f"  Conclusion: Helmet is SIGNIFICANTLY faster than Voice (p < 0.05)")
else:
    print(f"  Conclusion: No significant difference")

# 绘制箱线图 - Helmet
bp_helmet_speed = ax2.boxplot([helmet_speed_means], positions=positions_helmet,
                              widths=0.35, patch_artist=False,
                              showmeans=True,
                              meanprops=dict(marker='s', markerfacecolor='black',
                                             markeredgecolor='black', markersize=6),
                              medianprops=dict(color='black', linewidth=0.8),
                              boxprops=dict(color='black', linewidth=0.5),
                              whiskerprops=dict(color='black', linewidth=0.5),
                              capprops=dict(color='black', linewidth=0.5),
                              flierprops=dict(marker='', alpha=0))

# 绘制箱线图 - Voice
bp_voice_speed = ax2.boxplot([voice_speed_means], positions=positions_voice,
                             widths=0.35, patch_artist=False,
                             showmeans=True,
                             meanprops=dict(marker='s', markerfacecolor='gray',
                                            markeredgecolor='gray', markersize=6),
                             medianprops=dict(color='gray', linewidth=0.8),
                             boxprops=dict(color='gray', linewidth=0.5),
                             whiskerprops=dict(color='gray', linewidth=0.5),
                             capprops=dict(color='gray', linewidth=0.5),
                             flierprops=dict(marker='', alpha=0))

# 添加个体数据点
np.random.seed(42)

for i, participant in enumerate(participants):
    # Helmet
    jitter = np.random.uniform(-0.15, 0.15)
    ax2.scatter(0 + jitter, helmet_speed_means[i], color=color_dict[participant],
                marker=marker, s=25, edgecolor='none', zorder=5)

    # Voice
    jitter = np.random.uniform(-0.15, 0.15)
    ax2.scatter(1 + jitter, voice_speed_means[i], color=color_dict[participant],
                marker=marker, s=25, edgecolor='none', zorder=5)

# 设置x轴
ax2.set_xticks([0, 1])
ax2.set_xticklabels(['Helmet', 'Voice'], fontsize=12)
ax2.set_xlabel('Navigation Method', fontsize=12)
ax2.set_ylabel('Mean Angular Speed (deg/s)', fontsize=11)
ax2.grid(True, alpha=0.3, axis='y')

# Y轴范围
max_speed = max(max(helmet_speed_means), max(voice_speed_means))
ax2.set_ylim(0, max_speed + 15)

# 添加显著性标注
max_y_speed = max_speed + 10
sig_text_speed = add_significance_bars(ax2, 0, 1, max_y_speed, p_value_speed, bar_height=2)

# 添加图例
legend_elements = []
for participant in participants[:8]:
    legend_elements.append(plt.Line2D([0], [0], marker=marker,
                                      color='w', markerfacecolor=color_dict[participant],
                                      markersize=6, label=participant,
                                      markeredgecolor='none'))
legend_elements.append(plt.Line2D([0], [0], color='black', linewidth=1, label='Helmet'))
legend_elements.append(plt.Line2D([0], [0], color='gray', linewidth=1, label='Voice'))
legend_elements.append(plt.Line2D([0], [0], marker='s', color='w',
                                  markerfacecolor='black', markersize=8, label='Mean'))

ax2.legend(handles=legend_elements, loc='upper left', fontsize=7, ncol=2, framealpha=0.9)

# 修改坐标线框宽度
for spine in ax2.spines.values():
    spine.set_linewidth(0.5)

# 修改刻度线
ax2.tick_params(axis='both', width=0.5, length=3, direction='out')

plt.tight_layout()
fig2.savefig(OUTPUT_FOLDER / 'Fig4b_mean_angular_speed.pdf', bbox_inches='tight')
plt.show()

print(f"\nFigures saved to: {OUTPUT_FOLDER}")
print("\n" + "=" * 80)
print("Significance levels: * p < 0.05, ** p < 0.01, *** p < 0.001")
print("=" * 80)