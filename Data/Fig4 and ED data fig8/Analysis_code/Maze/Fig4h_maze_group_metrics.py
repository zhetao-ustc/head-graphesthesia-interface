import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import matplotlib.gridspec as gridspec
from pathlib import Path

# ==================== 配置 ====================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = PROJECT_ROOT / 'Source_data' / 'Fig4h_maze_source_data.xlsx'
OUTPUT_FILE_PDF = '2x2_comparison_grid_1round.pdf'
OUTPUT_FILE_SVG = '2x2_comparison_grid_1round.svg'

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

# 颜色分配（为每个参与者分配不同的颜色）
custom_colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink',
                 'cyan', 'magenta', 'lime', 'teal', 'lavender',
                 'salmon', 'gold', 'hotpink', 'indigo', 'coral', 'navy', 'olive']


def get_significance_stars(p_value):
    """根据p值返回星号"""
    if p_value < 0.001:
        return '***'
    elif p_value < 0.01:
        return '**'
    elif p_value < 0.05:
        return '*'
    else:
        return 'ns'


def calculate_paired_stats(helmet_values, cane_values):
    """计算配对t检验"""
    helmet_arr = np.array(helmet_values)
    cane_arr = np.array(cane_values)
    t_stat, p_value = stats.ttest_rel(helmet_arr, cane_arr)
    return t_stat, p_value


def plot_subplot(ax, helmet_data, cane_data, ylabel, t_stat, p_value, ylim=None):
    """绘制单个箱线图，带个体数据点和显著性星号"""

    # 箱线图位置
    positions_helmet = [0]
    positions_cane = [1]

    # 绘制箱线图 - Helmet（黑色）
    bp_helmet = ax.boxplot([helmet_data], positions=positions_helmet,
                           widths=0.35, patch_artist=False,
                           showmeans=True,
                           meanprops=dict(marker='s', markerfacecolor='black',
                                          markeredgecolor='black', markersize=8),
                           medianprops=dict(color='black', linewidth=0.8),
                           boxprops=dict(color='black', linewidth=0.8),
                           whiskerprops=dict(color='black', linewidth=0.8),
                           capprops=dict(color='black', linewidth=0.8),
                           flierprops=dict(marker='', alpha=0))

    # 绘制箱线图 - Cane（灰色）
    bp_cane = ax.boxplot([cane_data], positions=positions_cane,
                         widths=0.35, patch_artist=False,
                         showmeans=True,
                         meanprops=dict(marker='s', markerfacecolor='gray',
                                        markeredgecolor='gray', markersize=8),
                         medianprops=dict(color='gray', linewidth=0.8),
                         boxprops=dict(color='gray', linewidth=0.8),
                         whiskerprops=dict(color='gray', linewidth=0.8),
                         capprops=dict(color='gray', linewidth=0.8),
                         flierprops=dict(marker='', alpha=0))

    # 添加个体数据点（每个参与者的数据，带随机抖动）
    np.random.seed(42)

    for i, participant in enumerate(participants):
        # Helmet 数据点
        jitter = np.random.uniform(-0.15, 0.15)
        ax.scatter(0 + jitter, helmet_data[i],
                   color=color_dict[participant], marker=marker,
                   s=22, edgecolor='none', zorder=5)

        # Cane 数据点
        jitter = np.random.uniform(-0.15, 0.15)
        ax.scatter(1 + jitter, cane_data[i],
                   color=color_dict[participant], marker=marker,
                   s=22, edgecolor='none', zorder=5)

    # 设置标签和标题
    ax.set_ylabel(ylabel, fontsize=11)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(['Helmet', 'Cane'], fontsize=10)

    # 设置Y轴范围（如果提供）
    if ylim:
        ax.set_ylim(ylim)

    # 添加显著性星号
    sig_stars = get_significance_stars(p_value)
    if sig_stars != 'ns':
        # 找到两组数据的最大值
        y_max = max(max(helmet_data), max(cane_data))
        y_pos = y_max * 1.05

        ax.plot([0, 1], [y_pos, y_pos], 'k-', linewidth=0.8)
        ax.text(0.5, y_pos * 1.01, sig_stars,
                ha='center', va='bottom', fontsize=14, fontweight='bold')

    # 修改坐标线框宽度
    for spine in ax.spines.values():
        spine.set_linewidth(0.5)

    # 修改刻度线
    ax.tick_params(axis='both', width=0.5, length=4, direction='out')
    ax.grid(False)


# ==================== 读取数据 ====================
print("读取数据...")
df = pd.read_excel(INPUT_FILE)


print(f"数据条数: {len(df)}")
print(f"参与者: {sorted(df['participant'].unique())}")

# ==================== 只保留第1轮数据 ====================
df_round1 = df[df['round'] == 1].copy()
print(f"\n第1轮数据条数: {len(df_round1)}")

# ==================== 提取两组数据 ====================
helmet = df_round1[df_round1['nav_method'] == 'helmet'].copy()
cane = df_round1[df_round1['nav_method'] == 'cane'].copy()

# 确保按参与者编号排序
helmet = helmet.sort_values('participant')
cane = cane.sort_values('participant')

# 对齐数据（同一参与者）
common_participants = set(helmet['participant']) & set(cane['participant'])
helmet = helmet[helmet['participant'].isin(common_participants)]
cane = cane[cane['participant'].isin(common_participants)]

# 转换为列表
participants = sorted(common_participants, key=lambda x: int(x[2:]))
n_participants = len(participants)

# 提取数据
helmet_speeds = [helmet[helmet['participant'] == p]['avg_speed_xy'].values[0] for p in participants]
cane_speeds = [cane[cane['participant'] == p]['avg_speed_xy'].values[0] for p in participants]

helmet_distances = [helmet[helmet['participant'] == p]['total_distance_xy'].values[0] for p in participants]
cane_distances = [cane[cane['participant'] == p]['total_distance_xy'].values[0] for p in participants]

helmet_collisions = [helmet[helmet['participant'] == p]['Collusion count'].values[0] for p in participants]
cane_collisions = [cane[cane['participant'] == p]['Collusion count'].values[0] for p in participants]

# 为每个参与者分配颜色
colors = [custom_colors[i % len(custom_colors)] for i in range(n_participants)]
color_dict = {p: colors[i] for i, p in enumerate(participants)}
marker = 'D'

print(f"\n有效参与者数: {n_participants}")
print(f"参与者: {participants}")

# ==================== 计算配对t检验 ====================
speed_t, speed_p = calculate_paired_stats(helmet_speeds, cane_speeds)
dist_t, dist_p = calculate_paired_stats(helmet_distances, cane_distances)
collision_t, collision_p = calculate_paired_stats(helmet_collisions, cane_collisions)

print(f"\n配对t检验结果:")
print(f"  XY平均速度: t={speed_t:.3f}, p={speed_p:.4f}, {get_significance_stars(speed_p)}")
print(f"  XY总路程: t={dist_t:.3f}, p={dist_p:.4f}, {get_significance_stars(dist_p)}")
print(f"  碰撞次数: t={collision_t:.3f}, p={collision_p:.4f}, {get_significance_stars(collision_p)}")

# ==================== 绘制自定义布局（左边一列占满，右边上下平分） ====================
print("\n绘制自定义布局...")

# 创建图形，尺寸6x7
fig = plt.figure(figsize=(6, 7))

# 使用GridSpec创建2x2网格，但左边一列合并两行
gs = gridspec.GridSpec(2, 2, width_ratios=[1, 1], height_ratios=[1, 1])

# 左边一列：平均速度（占据第0行第0列到第1行第0列，即整个左侧）
ax_speed = fig.add_subplot(gs[:, 0])  # [:, 0] 表示所有行，第0列

# 右边上边：总路程（第0行第1列）
ax_distance = fig.add_subplot(gs[0, 1])

# 右边下边：碰撞次数（第1行第1列）
ax_collision = fig.add_subplot(gs[1, 1])

# 绘制三个子图
plot_subplot(ax_speed, helmet_speeds, cane_speeds,
             'Average speed XY (m/s)', speed_t, speed_p)

plot_subplot(ax_distance, helmet_distances, cane_distances,
             'Total distance XY (m)', dist_t, dist_p)

plot_subplot(ax_collision, helmet_collisions, cane_collisions,
             'Collision count', collision_t, collision_p)

# 调整子图间距
plt.tight_layout()

# ==================== 保存和显示 ====================
#plt.savefig(OUTPUT_FILE_PDF, bbox_inches='tight')
#plt.savefig(OUTPUT_FILE_SVG, bbox_inches='tight')
plt.show()
#plt.close()

print(f"\n✅ 已生成: {OUTPUT_FILE_PDF}")
print(f"✅ 已生成: {OUTPUT_FILE_SVG}")

# ==================== 打印详细统计信息 ====================
print("\n" + "=" * 60)
print("详细统计信息 (第1轮实验):")
print("=" * 60)

print(f"\nXY平面平均速度 (m/s):")
print(f"  Helmet: 均值={np.mean(helmet_speeds):.3f}, 标准差={np.std(helmet_speeds):.3f}")
print(f"  Cane:   均值={np.mean(cane_speeds):.3f}, 标准差={np.std(cane_speeds):.3f}")
print(f"  配对t检验: t={speed_t:.3f}, p={speed_p:.4f}")

print(f"\nXY平面总路程 (m):")
print(f"  Helmet: 均值={np.mean(helmet_distances):.2f}, 标准差={np.std(helmet_distances):.2f}")
print(f"  Cane:   均值={np.mean(cane_distances):.2f}, 标准差={np.std(cane_distances):.2f}")
print(f"  配对t检验: t={dist_t:.3f}, p={dist_p:.4f}")

print(f"\n碰撞次数:")
print(f"  Helmet: 均值={np.mean(helmet_collisions):.2f}, 标准差={np.std(helmet_collisions):.2f}")
print(f"  Cane:   均值={np.mean(cane_collisions):.2f}, 标准差={np.std(cane_collisions):.2f}")
print(f"  配对t检验: t={collision_t:.3f}, p={collision_p:.4f}")

print("\n" + "=" * 60)
print("图例说明:")
print("  - 箱线图: 展示整体分布（盒子=四分位距，中线=中位数，方块=均值）")
print("  - 菱形: 每个参与者的数据（颜色区分参与者）")
print("  - 星号: 配对t检验显著性 (* p<0.05, ** p<0.01, *** p<0.001)")
print("  - 布局: 左侧=平均速度，右上=总路程，右下=碰撞次数")
print("=" * 60)