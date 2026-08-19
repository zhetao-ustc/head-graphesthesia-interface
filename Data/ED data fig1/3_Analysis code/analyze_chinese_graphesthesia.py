import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ttest_rel, wilcoxon, sem, t
from matplotlib.colors import LinearSegmentedColormap

# =========================================================
# 字体设置
# =========================================================

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

# =========================================================
# txt 报告系统
# =========================================================

report_lines = []


def log(text=""):
    print(text)
    report_lines.append(str(text))


# =========================================================
# 汉字列表（仅用于数据内部，不用于作图横坐标）
# =========================================================

characters = [
    "一", "乙", "丶", "十", "人", "厂", "口", "山", "小",
    "日", "木", "火", "田", "玉", "左", "耳", "竹", "年",
    "花", "村", "里", "国", "明", "雨", "前", "星", "春",
    "家", "海", "病", "常", "理", "得", "就", "然", "谢",
    "想", "满", "数", "歌", "算", "需", "镇", "影", "题"
]

# =========================================================
# 笔画组（1-15画，每组3个字符）
# =========================================================

stroke_groups = []
for stroke in range(1, 16):
    stroke_groups.extend([stroke] * 3)
stroke_groups = np.array(stroke_groups)

# =========================================================
# 参与者数据
# =========================================================

participants = {
    "P1": {
        "head": [
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0,
            0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0,
            1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1
        ],
        "hand": [
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0,
            0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0
        ]
    },
    "P2": {
        "head": [
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
            1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1,
            1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1
        ],
        "hand": [
            1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 1,
            0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0,
            1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0
        ]
    },
    "P3": {
        "head": [
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
            1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1,
            1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1
        ],
        "hand": [
            1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0,
            1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1, 1,
            1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0
        ]
    },
    "P4": {
        "head": [
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0,
            0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0,
            1, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 1, 0, 0
        ],
        "hand": [
            1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1, 0,
            0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0, 0,
            0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0
        ]
    },
    "P5": {
        "head": [
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1
        ],
        "hand": [
            1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1,
            1, 1, 0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0,
            1, 0, 0, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0
        ]
    }
}


# =========================================================
# 数据检查
# =========================================================

for pid, data in participants.items():
    if len(data["head"]) != 45:
        raise ValueError(f"{pid} 的 head 数据不是45个")
    if len(data["hand"]) != 45:
        raise ValueError(f"{pid} 的 hand 数据不是45个")

log("✓ 数据检查通过")

# =========================================================
# 每个参与者正确率（以参与者为单位）
# =========================================================

summary = []
participant_means_head = []
participant_means_hand = []

for pid, data in participants.items():
    head_acc = np.mean(data["head"])
    hand_acc = np.mean(data["hand"])

    participant_means_head.append(head_acc)
    participant_means_hand.append(hand_acc)

    summary.append({
        "Participant": pid,
        "Head Accuracy": head_acc,
        "Hand Accuracy": hand_acc
    })

summary_df = pd.DataFrame(summary)

log("\n" + "=" * 60)
log("每个参与者总体正确率")
log("=" * 60)
log(summary_df.to_string(index=False))

# =========================================================
# 群体统计（以参与者为单位）
# =========================================================

head_mean = np.mean(participant_means_head)
hand_mean = np.mean(participant_means_hand)
head_sd = np.std(participant_means_head, ddof=1)
hand_sd = np.std(participant_means_hand, ddof=1)

log("\n" + "=" * 60)
log("群体统计（参与者为单位）")
log("=" * 60)
log(f"头部条件平均正确率: {head_mean:.4f} ± {head_sd:.4f}")
log(f"手部条件平均正确率: {hand_mean:.4f} ± {hand_sd:.4f}")


# =========================================================
# 95% CI（以参与者为单位）
# =========================================================

def compute_ci(data):
    mean = np.mean(data)
    confidence = 0.95
    h = sem(data) * t.ppf((1 + confidence) / 2., len(data) - 1)
    return mean - h, mean + h


head_ci = compute_ci(participant_means_head)
hand_ci = compute_ci(participant_means_hand)

log("\n" + "=" * 60)
log("95% 置信区间（参与者为单位）")
log("=" * 60)
log(f"头部条件95% CI: [{head_ci[0]:.4f}, {head_ci[1]:.4f}]")
log(f"手部条件95% CI: [{hand_ci[0]:.4f}, {hand_ci[1]:.4f}]")

# =========================================================
# 配对 t 检验（以参与者为单位）
# =========================================================

t_stat, t_p = ttest_rel(participant_means_head, participant_means_hand)

log("\n" + "=" * 60)
log("配对 t 检验（以参与者为单位）")
log("=" * 60)
log(f"t = {t_stat:.6f}")
log(f"p = {t_p:.10f}")

if t_p < 0.001:
    log("结果表明：头部与手部之间存在极显著差异 (p < 0.001)。")
elif t_p < 0.05:
    log("结果表明：头部与手部之间存在显著差异 (p < 0.05)。")
else:
    log("结果表明：头部与手部之间不存在显著差异 (p >= 0.05)。")

# =========================================================
# Wilcoxon 检验（以参与者为单位）
# =========================================================

try:
    w_stat, w_p = wilcoxon(participant_means_head, participant_means_hand)
except:
    w_stat, w_p = np.nan, np.nan

log("\n" + "=" * 60)
log("Wilcoxon 符号秩检验（以参与者为单位）")
log("=" * 60)
log(f"W = {w_stat:.6f}")
log(f"p = {w_p:.10f}")

# =========================================================
# Cohen's d（以参与者为单位）
# =========================================================

diff = np.array(participant_means_head) - np.array(participant_means_hand)
cohens_d = np.mean(diff) / np.std(diff, ddof=1)

log("\n" + "=" * 60)
log("效应量 Cohen's d")
log("=" * 60)
log(f"Cohen's d = {cohens_d:.6f}")

# =========================================================
# 混淆矩阵
# =========================================================

head_all = []
hand_all = []
for pid, data in participants.items():
    head_all.extend(data["head"])
    hand_all.extend(data["hand"])
head_all = np.array(head_all)
hand_all = np.array(hand_all)

both_correct = np.sum((head_all == 1) & (hand_all == 1))
head_only = np.sum((head_all == 1) & (hand_all == 0))
hand_only = np.sum((head_all == 0) & (hand_all == 1))
both_wrong = np.sum((head_all == 0) & (hand_all == 0))

log("\n" + "=" * 60)
log("条件对比统计（字符级别）")
log("=" * 60)
log(f"头部和手部都识别正确: {both_correct}")
log(f"仅头部识别正确: {head_only}")
log(f"仅手部识别正确: {hand_only}")
log(f"头部和手部都识别错误: {both_wrong}")

# =========================================================
# 笔画复杂度分析（含参与者间误差带数据）
# =========================================================

# 存储每个笔画组的参与者均值（用于误差带）
stroke_participant_means_head = {s: [] for s in range(1, 16)}
stroke_participant_means_hand = {s: [] for s in range(1, 16)}

stroke_result = []  # 整体均值（用于表格和折线主体）
for stroke in range(1, 16):
    indices = np.where(stroke_groups == stroke)[0]
    head_scores_all = []
    hand_scores_all = []
    for pid, data in participants.items():
        head_p = np.array(data["head"])[indices]
        hand_p = np.array(data["hand"])[indices]
        head_scores_all.extend(head_p)
        hand_scores_all.extend(hand_p)
        # 每个参与者在当前笔画组的平均正确率
        stroke_participant_means_head[stroke].append(np.mean(head_p))
        stroke_participant_means_hand[stroke].append(np.mean(hand_p))
    stroke_result.append({
        "Stroke": stroke,
        "Head Accuracy": np.mean(head_scores_all),
        "Hand Accuracy": np.mean(hand_scores_all)
    })
stroke_df = pd.DataFrame(stroke_result)

# 计算每个笔画组的均值和标准误（SEM）
head_means = []
hand_means = []
head_sems = []
hand_sems = []
for stroke in range(1, 16):
    head_vals = stroke_participant_means_head[stroke]
    hand_vals = stroke_participant_means_hand[stroke]
    head_means.append(np.mean(head_vals))
    hand_means.append(np.mean(hand_vals))
    head_sems.append(sem(head_vals) if len(head_vals) > 1 else 0)
    hand_sems.append(sem(hand_vals) if len(hand_vals) > 1 else 0)

head_means = np.array(head_means)
hand_means = np.array(hand_means)
head_sems = np.array(head_sems)
hand_sems = np.array(hand_sems)

log("\n" + "=" * 60)
log("不同笔画复杂度识别率（整体均值）")
log("=" * 60)
log(stroke_df.to_string(index=False))

# =========================================================
# 每个汉字识别率（计算）
# =========================================================

head_char_acc = []
hand_char_acc = []
for i in range(45):
    head_tmp = [data["head"][i] for data in participants.values()]
    hand_tmp = [data["hand"][i] for data in participants.values()]
    head_char_acc.append(np.mean(head_tmp))
    hand_char_acc.append(np.mean(hand_tmp))

# =========================================================
# 图1：参与者总体正确率（分组柱状图）
# =========================================================

plt.figure(figsize=(7, 4.5))
x = np.arange(len(summary_df))
plt.bar(x - 0.18, summary_df["Head Accuracy"], width=0.36, label="Head", color='#D62728', alpha=0.8)
plt.bar(x + 0.18, summary_df["Hand Accuracy"], width=0.36, label="Hand", color='#1F77B4', alpha=0.8)
plt.xticks(x, summary_df["Participant"], fontsize=12)
plt.yticks(fontsize=11)
plt.ylabel("Accuracy", fontsize=13)
plt.ylim(0, 1.05)
plt.title("Participant Recognition Accuracy", fontsize=14)
plt.legend(fontsize=11)
plt.tight_layout()
plt.savefig("participant_accuracy.pdf", format='pdf', bbox_inches='tight')
plt.show()


# =========================================================
# 图2：笔画复杂度折线图（带半透明误差带 - 更淡的颜色）
# =========================================================

plt.figure(figsize=(6, 4.5))

# 绘制误差带（均值 ± SEM）- 使用更淡的颜色
plt.fill_between(stroke_df["Stroke"], head_means - head_sems, head_means + head_sems,
                 color='#D62728', alpha=0.08, label='_nolegend_')
plt.fill_between(stroke_df["Stroke"], hand_means - hand_sems, hand_means + hand_sems,
                 color='#1F77B4', alpha=0.08, label='_nolegend_')

# 绘制折线
plt.plot(stroke_df["Stroke"], head_means,
         marker='o', markersize=3, linewidth=0.5, label="Head", color='#D62728')
plt.plot(stroke_df["Stroke"], hand_means,
         marker='s', markersize=3, linewidth=0.5, label="Hand", color='#1F77B4')

plt.xlabel("Stroke Count", fontsize=13)
plt.ylabel("Accuracy", fontsize=13)

# 修改X轴刻度：显示1-15的所有整数
plt.xticks(np.arange(1, 16, 1), fontsize=11)
plt.yticks(fontsize=11)

plt.ylim(0, 1.05)
# plt.grid(True, alpha=0.3)  # 已关闭网格
plt.legend(fontsize=11)

ax = plt.gca()  # 获取当前坐标轴
ax.tick_params(axis='both', width=0.5)  # 设置刻线粗细为0.5
for spine in ax.spines.values():
    spine.set_linewidth(0.5)  # 设置边框线粗细为0.5

plt.tight_layout()
plt.savefig("stroke_complexity.pdf", format='pdf', bbox_inches='tight')
plt.show()


# =========================================================
# 图3：每个汉字识别率（柱状图，横坐标用数字编号）
# =========================================================

plt.figure(figsize=(16, 5))
x = np.arange(45)

width = 0.35
plt.bar(x - width / 2, head_char_acc, width, label="Head", color='#D62728', alpha=0.8)
plt.bar(x + width / 2, hand_char_acc, width, label="Hand", color='#1F77B4', alpha=0.8)

plt.xlabel("Character Index (1-45)", fontsize=13)
plt.ylabel("Accuracy", fontsize=13)
plt.title("Character Recognition Accuracy", fontsize=14)
plt.xticks(x[::5], [str(i + 1) for i in range(0, 45, 5)], fontsize=9)
plt.ylim(0, 1.05)
#plt.grid(True, alpha=0.3, axis='y')
plt.legend(fontsize=11)
plt.tight_layout()
plt.savefig("character_accuracy.pdf", format='pdf', bbox_inches='tight')
plt.show()

# =========================================================
# 图4：箱线图（完全按照您提供的样式）
# =========================================================

# 创建图形和坐标轴
fig, ax = plt.subplots(figsize=(5, 7))

# 准备数据
head_data = participant_means_head
hand_data = participant_means_hand

# 箱线图位置
positions_head = [0]
positions_hand = [1]

# 绘制箱线图 - Head（黑色）
bp_head = ax.boxplot([head_data], positions=positions_head,
                     widths=0.35, patch_artist=False,
                     showmeans=True,
                     meanprops=dict(marker='s', markerfacecolor='black',
                                    markeredgecolor='black', markersize=8),
                     medianprops=dict(color='black', linewidth=0.8),
                     boxprops=dict(color='black', linewidth=0.8),
                     whiskerprops=dict(color='black', linewidth=0.8),
                     capprops=dict(color='black', linewidth=0.8),
                     flierprops=dict(marker='', alpha=0))

# 绘制箱线图 - Hand（灰色）
bp_hand = ax.boxplot([hand_data], positions=positions_hand,
                     widths=0.35, patch_artist=False,
                     showmeans=True,
                     meanprops=dict(marker='s', markerfacecolor='gray',
                                    markeredgecolor='gray', markersize=8),
                     medianprops=dict(color='gray', linewidth=0.8),
                     boxprops=dict(color='gray', linewidth=0.8),
                     whiskerprops=dict(color='gray', linewidth=0.8),
                     capprops=dict(color='gray', linewidth=0.8),
                     flierprops=dict(marker='', alpha=0))

# 为每个参与者分配颜色
participant_colors = {
    "P1": '#E41A1C',
    "P2": '#377EB8',
    "P3": '#4DAF4A',
    "P4": '#984EA3',
    "P5": '#FF7F00'
}

# 添加个体数据点（每个参与者的数据，带随机抖动）
np.random.seed(42)

for i, pid in enumerate(participants.keys()):
    # Head 数据点（菱形）
    jitter = np.random.uniform(-0.15, 0.15)
    ax.scatter(0 + jitter, participant_means_head[i],
               color=participant_colors[pid], marker='D',
               s=22, edgecolor='none', zorder=5)

    # Hand 数据点（菱形）
    jitter = np.random.uniform(-0.15, 0.15)
    ax.scatter(1 + jitter, participant_means_hand[i],
               color=participant_colors[pid], marker='D',
               s=22, edgecolor='none', zorder=5)

# 设置标签
ax.set_ylabel('Recognition Accuracy', fontsize=11)
ax.set_xticks([0, 1])
ax.set_xticklabels(['Head', 'Hand'], fontsize=10)

# 设置Y轴范围
ax.set_ylim(0.2, 1.05)


# 添加显著性星号
def get_significance_stars(p_value):
    if p_value < 0.001:
        return '***'
    elif p_value < 0.01:
        return '**'
    elif p_value < 0.05:
        return '*'
    else:
        return 'ns'


sig_stars = get_significance_stars(t_p)
if sig_stars != 'ns':
    y_max = max(max(participant_means_head), max(participant_means_hand))
    y_pos = y_max * 1.05

    ax.plot([0, 1], [y_pos, y_pos], 'k-', linewidth=0.8)
    ax.text(0.5, y_pos * 1.01, sig_stars,
            ha='center', va='bottom', fontsize=14, fontweight='bold')

# 修改坐标线框宽度
for spine in ax.spines.values():
    spine.set_linewidth(0.5)

# 修改刻度线
ax.tick_params(axis='both', width=0.5, length=4, direction='out')

plt.tight_layout()
plt.savefig("boxplot_head_vs_hand.pdf", format='pdf', bbox_inches='tight')
plt.show()

# =========================================================
# 图5：配对图（Head vs Hand，黑色线连接，不同形状区分参与者）
# =========================================================

fig, ax = plt.subplots(figsize=(5, 7))

# 为每个参与者分配不同形状
participant_markers = {
    "P1": 'o',  # 圆圈
    "P2": 's',  # 正方形
    "P3": '^',  # 上三角
    "P4": 'p',  # 五角星（五边形）
    "P5": 'D'  # 菱形
}

# 设置X轴位置（拉近距离）
pos_head = 0.2
pos_hand = 0.8

# 绘制连接线（每个参与者从Head连接到Hand，统一黑色）
for i, pid in enumerate(participants.keys()):
    # 绘制连接线
    ax.plot([pos_head, pos_hand], [participant_means_head[i], participant_means_hand[i]],
            color='black', linewidth=1.2, alpha=0.7)

    # 绘制Head位置的点
    ax.scatter(pos_head, participant_means_head[i],
               marker=participant_markers[pid], color='black',
               s=50, zorder=5)

    # 绘制Hand位置的点
    ax.scatter(pos_hand, participant_means_hand[i],
               marker=participant_markers[pid], color='black',
               s=50, zorder=5)

# 设置x轴
ax.set_xticks([pos_head, pos_hand])
ax.set_xticklabels(['Head', 'Hand'], fontsize=10)
ax.set_xlabel('Condition', fontsize=11)

# 设置x轴范围，让点更居中
ax.set_xlim(0.1, 0.9)

# 设置y轴
ax.set_ylabel('Recognition Accuracy', fontsize=11)
ax.set_ylim(0.2, 1.05)

# 添加图例（显示形状对应的参与者）
legend_elements = []
for pid in participants.keys():
    legend_elements.append(plt.Line2D([0], [0], marker=participant_markers[pid],
                                      color='w', markerfacecolor='black',
                                      markersize=8, label=pid))
ax.legend(handles=legend_elements, loc='upper left', fontsize=9, framealpha=0.9)

# 修改坐标线框宽度
for spine in ax.spines.values():
    spine.set_linewidth(0.5)

# 修改刻度线
ax.tick_params(axis='both', width=0.5, length=4, direction='out')

plt.tight_layout()
plt.savefig("paired_plot_head_vs_hand.pdf", format='pdf', bbox_inches='tight')
plt.show()
# =========================================================
# 图5：热力图（黄色=识别失败，绿色=识别成功）
# =========================================================

colors = ['#FFD700', '#90EE90']
cmap_custom = LinearSegmentedColormap.from_list("custom_cmap", colors, N=2)

head_mat = np.array([data["head"] for data in participants.values()])
hand_mat = np.array([data["hand"] for data in participants.values()])


def draw_heatmap(mat, title, filename):
    plt.figure(figsize=(14, 5))

    im = plt.imshow(mat, cmap=cmap_custom, vmin=0, vmax=1, aspect='auto')

    plt.title(title, fontsize=14)
    plt.xlabel("Character Index (1-45)", fontsize=12)
    plt.ylabel("Participant", fontsize=12)

    plt.xticks(ticks=np.arange(0, 45, 5),
               labels=[str(i + 1) for i in range(0, 45, 5)],
               fontsize=8)

    plt.yticks(ticks=np.arange(len(participants)),
               labels=list(participants.keys()),
               fontsize=10)

    plt.gca().set_xticks(np.arange(-0.5, 45, 1), minor=True)
    plt.gca().set_yticks(np.arange(-0.5, len(participants), 1), minor=True)
    plt.grid(which="minor", color="black", linewidth=0.3)

    cbar = plt.colorbar(im, shrink=0.6)
    cbar.set_ticks([0, 1])
    cbar.set_ticklabels(['Fail (0)', 'Success (1)'])
    cbar.set_label('Recognition Result', fontsize=10)

    plt.tight_layout()
    plt.savefig(filename, format='pdf', bbox_inches='tight')
    plt.show()


draw_heatmap(head_mat, "Head Condition - Recognition Results", "heatmap_head.pdf")
draw_heatmap(hand_mat, "Hand Condition - Recognition Results", "heatmap_hand.pdf")

# =========================================================
# 保存CSV文件
# =========================================================

summary_df.to_csv("participant_accuracy.csv", index=False)
stroke_df.to_csv("stroke_accuracy.csv", index=False)

char_df = pd.DataFrame({
    "Character_Index": range(1, 46),
    "Character": characters,
    "Stroke": stroke_groups,
    "Head_Accuracy": head_char_acc,
    "Hand_Accuracy": hand_char_acc
})
char_df.to_csv("character_accuracy.csv", index=False)

log("\n" + "=" * 60)
log("CSV文件已保存")
log("=" * 60)
log("participant_accuracy.csv")
log("stroke_accuracy.csv")
log("character_accuracy.csv")

# =========================================================
# 保存PDF文件列表
# =========================================================

log("\n" + "=" * 60)
log("PDF图片已保存")
log("=" * 60)
log("participant_accuracy.pdf")
log("stroke_complexity.pdf")
log("character_accuracy.pdf")
log("boxplot_head_vs_hand.pdf")
log("heatmap_head.pdf")
log("heatmap_hand.pdf")

# =========================================================
# 保存txt报告
# =========================================================

with open("statistical_report.txt", "w", encoding="utf-8") as f:
    for line in report_lines:
        f.write(str(line) + "\n")

log("\n" + "=" * 60)
log("统计报告已保存: statistical_report.txt")
log("=" * 60)
log("\n✅ 全部完成！")