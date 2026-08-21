import mne
import matplotlib.pyplot as plt
import numpy as np
from mne.time_frequency import tfr_array_morlet
import os
from datetime import datetime
# ======= 设置保存路径（方法2：每个被试单独文件夹）=======
current_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(current_dir, "results_aerfa_delay")

# 创建总输出文件夹
if not os.path.exists(output_dir):
    os.makedirs(output_dir)
    print(f"已创建输出文件夹: {output_dir}")
# =====================================================
# ======= 文件路径配置 =======
DATA_ROOT = r"path/to/raw_EEG"

# 每次处理新的 EEG 记录时，只修改这一行
recording_id = "P1_session1"

file_path = os.path.join(
    DATA_ROOT,
    recording_id,
    "Untitled.vhdr"
)

# ======= 用户参数 =======
target_band_name = 'Alpha (8-13 Hz)'
bands = {
    'Delta (1-4 Hz)': (1, 4),
    'Theta (4-8 Hz)': (4, 8),
    'Alpha (8-13 Hz)': (8, 13),
    'Beta (13-30 Hz)': (13, 30),
    'Gamma (30-50 Hz)': (30, 50),
}

time_window_pre = (-0.5, 0)
time_window_post = (0.5, 1.0)

condition_A_id = 1
condition_B_id = 2
condition_A_label = 'jiya'
condition_B_label = 'fumo'

# ======= 导入数据 =======
raw = mne.io.read_raw_brainvision(file_path, preload=True)

# 使用匿名记录编号作为输出 ID
subject_id = recording_id
print(f"===== Processing: {subject_id} =====")

# ======= 创建被试专属子文件夹 =======
subject_dir = os.path.join(output_dir, subject_id)
if not os.path.exists(subject_dir):
    os.makedirs(subject_dir)
    print(f"已创建被试文件夹: {subject_dir}")
# =====================================================

raw.plot(start=0, duration=1, n_channels=32, block=True, title='原始数据')

# ===== 2. 裁剪数据 =====
raw_cropped = raw.copy().crop(tmin=20)  # 裁剪前多少秒
raw_cropped.plot(start=0, duration=1, n_channels=32, block=True, title='裁剪后数据')

# ===== 3. 设置电极位置 =====
raw_cropped.set_montage('standard_1020')
raw_cropped.plot_sensors(show_names=True)

# ===== 4. 插值坏导 =====
raw_cropped.load_data()
raw_cropped.interpolate_bads()

# ===== 5. 重参考 =====
raw_ref = raw_cropped.copy().load_data()
raw_ref.set_eeg_reference(ref_channels=['TP9', 'TP10'])

# 滤波
raw_filter = raw_ref.copy().filter(l_freq=0.5, h_freq=20).notch_filter(freqs=50)
raw_filter.notch_filter(freqs=50)  # 去市电
raw_filter.plot(start=0, duration=1, n_channels=32, block=True, title='滤波后数据')

# --- ICA伪迹去除 ---
ica = mne.preprocessing.ICA(n_components=20, random_state=97, max_iter=800)
ica.fit(raw_filter)
raw_filter.load_data()
ica.plot_components()
ica.plot_sources(raw_filter, block=True, title='请挑选出伪迹')
plt.show()
raw_recons = ica.apply(raw_filter)
raw_recons.plot(start=0, duration=1, n_channels=32, title='ICA后数据')
plt.show()

# ========== 在这里添加单位转换 ==========
print(f"\n转换前数据范围: {raw_recons._data.min():.6e} ~ {raw_recons._data.max():.6e}")
raw_recons._data *= 1e6  # 伏特 → 微伏
print(f"转换后数据范围: {raw_recons._data.min():.2f} ~ {raw_recons._data.max():.2f} μV")
# ======================================

# ======= 提取事件与Epoch =======
events, _ = mne.events_from_annotations(raw_recons)
event_dict = {'Stimulus/S  1': condition_A_id, 'Stimulus/S  2': condition_B_id}
epochs = mne.Epochs(raw_recons, events, event_id=event_dict, tmin=-2.8, tmax=2.8, preload=True)
epochs.plot(block=True)

# ========== 在这里添加诊断代码 ==========
print("\n=== Epochs时间轴诊断 ===")
print(f"tmin: {epochs.tmin}")
print(f"tmax: {epochs.tmax}")
print(f"times[0]: {epochs.times[0]:.4f}s")
print(f"times[-1]: {epochs.times[-1]:.4f}s")
print(f"总时间点数: {len(epochs.times)}")

# 检查是否有负时间
if epochs.times[0] >= 0:
    print("❌ 问题确认：epochs没有负时间！pre窗口无法取到数据！")
    print("   原因可能是events时间戳问题")
else:
    print(f"✅ 有负时间，起始于: {epochs.times[0]:.4f}s")

# 检查pre窗口内的点数
pre_mask = (epochs.times >= -0.2) & (epochs.times <= 0)
print(f"Pre窗口(-0.2, 0)内数据点数: {pre_mask.sum()}")

post_mask = (epochs.times >= 0) & (epochs.times <= 0.5)
print(f"Post窗口(0, 0.5)内数据点数: {post_mask.sum()}")

# 如果pre窗口点数为0，显示实际的时间点
if pre_mask.sum() == 0:
    print(f"\n实际时间轴前10个点: {epochs.times[:10]}")
    print(f"实际时间轴后10个点: {epochs.times[-10:]}")

# ======= 获取频段范围 =======
if target_band_name not in bands:
    raise ValueError(f"频段 {target_band_name} 未定义，请在 bands 中添加。")
fmin, fmax = bands[target_band_name]

sfreq = epochs.info['sfreq']
print(f"采样率: {sfreq} Hz")  # 添加这一行
n_channels = len(epochs.ch_names)

def compute_band_power(epochs_cond, fmin, fmax, time_window, sfreq):
    times = epochs_cond.times
    time_mask = (times >= time_window[0]) & (times <= time_window[1])

    if time_mask.sum() == 0:
        print(f"警告：时间窗口 {time_window} 内无数据点")
        return np.zeros(len(epochs_cond.ch_names))

    n_epochs = len(epochs_cond)
    n_channels = len(epochs_cond.ch_names)
    data_cond = np.zeros((n_channels, n_epochs))

    for i in range(n_epochs):
        epoch_data = epochs_cond[i].get_data().squeeze()
        epoch_data_window = epoch_data[:, time_mask]

        for ch_idx in range(n_channels):
            signal = epoch_data_window[ch_idx, :]

            # 去除均值
            signal = signal - np.mean(signal)

            n = len(signal)
            if n == 0:
                continue

            fft_vals = np.fft.rfft(signal)
            # 注意：因为数据已经是μV，功率单位是μV²
            pww = (np.abs(fft_vals) ** 2) / n
            freqs = np.fft.rfftfreq(n, d=1 / sfreq)

            band_mask = (freqs >= fmin) & (freqs <= fmax)

            if np.any(band_mask):
                band_power = pww[band_mask].mean()
            else:
                band_power = 0

            data_cond[ch_idx, i] = band_power

    result = data_cond.mean(axis=1)
    return result

# ======= 分条件提取 =======
epochs_A = epochs['Stimulus/S  1']
epochs_B = epochs['Stimulus/S  2']

# ===== 修改3：分别计算刺激前后的功率 =====
# 条件A（挤压）
data_A_pre = compute_band_power(epochs_A, fmin, fmax, time_window_pre, sfreq)
data_A_post = compute_band_power(epochs_A, fmin, fmax, time_window_post, sfreq)

# 条件B（抚摸）
data_B_pre = compute_band_power(epochs_B, fmin, fmax, time_window_pre, sfreq)
data_B_post = compute_band_power(epochs_B, fmin, fmax, time_window_post, sfreq)

# 在计算完data_A_pre, data_A_post, data_B_pre, data_B_post之后添加

print("\n=== 功率数值分布分析 ===")

print(f"\n条件A Pre:")
print(f"  范围: {data_A_pre.min():.2f} ~ {data_A_pre.max():.2f} μV²")
print(f"  均值: {data_A_pre.mean():.2f} μV²")
print(f"  中位数: {np.median(data_A_pre):.2f} μV²")

print(f"\n条件A Post:")
print(f"  范围: {data_A_post.min():.2f} ~ {data_A_post.max():.2f} μV²")
print(f"  均值: {data_A_post.mean():.2f} μV²")

print(f"\n条件B Pre:")
print(f"  范围: {data_B_pre.min():.2f} ~ {data_B_pre.max():.2f} μV²")
print(f"  均值: {data_B_pre.mean():.2f} μV²")

print(f"\n条件B Post:")
print(f"  范围: {data_B_post.min():.2f} ~ {data_B_post.max():.2f} μV²")
print(f"  均值: {data_B_post.mean():.2f} μV²")

# 找出所有Pre中的最大值和Post中的最小值
all_pre = np.concatenate([data_A_pre, data_B_pre])
all_post = np.concatenate([data_A_post, data_B_post])

print(f"\n所有Pre的最大值: {all_pre.max():.2f}")
print(f"所有Post的最小值: {all_post.min():.2f}")

if all_post.min() > all_pre.max():
    print("\n⚠️ 问题确认：Post的最小值 > Pre的最大值！")
    print("   这意味着Pre和Post的数值范围完全不重叠")
    print("   全局色标下，Pre全是蓝色，Post全是红色")
else:
    print("\nPre和Post的数值范围有重叠")
# ======= 电极位置 =======
montage = raw_cropped.get_montage()
positions_dict = montage.get_positions()
pos = []
for ch_name in epochs.ch_names:
    if ch_name in positions_dict.get('ch_pos', {}):
        x, y, _ = positions_dict['ch_pos'][ch_name]
        pos.append([x, y])
    else:
        pos.append([0, 0])
pos = np.array(pos)

# ===== 修改4：绘制2x2的脑地形图对比（使用百分位数固定色标）=====
fig, axes = plt.subplots(2, 2, figsize=(14, 12))
fig.subplots_adjust(wspace=0.3, hspace=0.4)

# 数据矩阵：行为条件（A/B），列为时间窗口（前/后）
datasets = [
    [data_A_pre, data_A_post],
    [data_B_pre, data_B_post]
]
condition_labels = [condition_A_label, condition_B_label]
time_labels = [
    f'Pre-stimulus\n({time_window_pre[0]}-{time_window_pre[1]}s)',
    f'Post-stimulus\n({time_window_post[0]}-{time_window_post[1]}s)'
]

# ===== 修改这里：使用百分位数作为固定色标范围 =====
all_data = np.concatenate([
    data_A_pre, data_A_post, data_B_pre, data_B_post
])
vmin_fixed = np.percentile(all_data, 5)    # 第5百分位数
vmax_fixed = np.percentile(all_data, 95)   # 第95百分位数

print(f"固定色标范围: {vmin_fixed:.1f} ~ {vmax_fixed:.1f} μV²")

for row_idx, (condition_label, row_data) in enumerate(zip(condition_labels, datasets)):
    for col_idx, (time_label, dat) in enumerate(zip(time_labels, row_data)):
        ax = axes[row_idx, col_idx]

        im, _ = mne.viz.plot_topomap(
            dat, pos, axes=ax, cmap='RdBu_r',
            sensors=True, contours=6,
            vlim=(vmin_fixed, vmax_fixed), show=False  # 改为 vmin_fixed, vmax_fixed
        )

        ax.set_title(
            f'{condition_label}\n{time_label}',
            fontsize=12, fontweight='bold'
        )

        # 只在右侧列添加colorbar
        if col_idx == 1:
            cbar = fig.colorbar(
                im, ax=ax, orientation='vertical',
                fraction=0.046, pad=0.04
            )
            cbar.set_label(f'{target_band_name}\nPower (μV²)', fontsize=10)

plt.suptitle(
    f'{target_band_name} Power: Pre vs Post Stimulus Comparison\n(Colormap: {vmin_fixed:.0f}-{vmax_fixed:.0f} μV²)',
    fontsize=14, fontweight='bold', y=0.995
)

# ========== 添加保存图片的代码 ==========
topo_fig_file = os.path.join(subject_dir , f"topo_comparison.png")
plt.savefig(topo_fig_file, dpi=300, bbox_inches='tight')
print(f"  已保存地形图: {topo_fig_file}")
# ======================================

plt.show()

# ===== 修改5：计算功率变化（可选） =====
# 计算Post-Pre的差异（可用于查看刺激诱发的反应）
diff_A = data_A_post - data_A_pre
diff_B = data_B_post - data_B_pre

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.subplots_adjust(wspace=0.3)

vmin_diff = min(diff_A.min(), diff_B.min())
vmax_diff = max(diff_A.max(), diff_B.max())
vmax_abs = max(abs(vmin_diff), abs(vmax_diff))

datasets_diff = [diff_A, diff_B]
titles_diff = [f'{condition_A_label} (Post - Pre)', f'{condition_B_label} (Post - Pre)']

for ax, title, dat in zip(axes, titles_diff, datasets_diff):
    im, _ = mne.viz.plot_topomap(
        dat, pos, axes=ax, cmap='RdBu_r',
        sensors=True, contours=6,
        vlim=(-vmax_abs, vmax_abs), show=False
    )
    ax.set_title(f'{title}\n{target_band_name}', fontsize=12, fontweight='bold')
    cbar = fig.colorbar(im, ax=ax, orientation='vertical', fraction=0.046, pad=0.04)
    cbar.set_label(f'Power Change\n(μV²)', fontsize=10)

plt.suptitle(
    f'{target_band_name} Power Change (Post-stimulus minus Pre-stimulus)',
    fontsize=14, fontweight='bold'
)
# ========== 添加保存图片的代码 ==========
diff_fig_file = os.path.join(subject_dir , f"diff_topomap.png")
plt.savefig(diff_fig_file, dpi=300, bbox_inches='tight')
print(f"  已保存差异地形图: {diff_fig_file}")
# ======================================
plt.show()


# ======= 时间序列计算（小波） =======
def compute_band_power_timecourse(epochs_cond, fmin, fmax):
    """
    计算频段的时间过程曲线
    """
    data = epochs_cond.get_data()
    sfreq = epochs_cond.info['sfreq']
    freqs = np.linspace(fmin, fmax, num=8)
    n_cycles = freqs / 1.0

    power = tfr_array_morlet(
        data, sfreq=sfreq, freqs=freqs, n_cycles=n_cycles,
        output='power', decim=1, n_jobs=1
    )

    power_mean_freq = power.mean(axis=2)
    power_mean_epochs = power_mean_freq.mean(axis=0)
    power_mean_channels = power_mean_epochs.mean(axis=0)
    power_mean_channels_log = np.log10(power_mean_channels + 1e-12)

    return power_mean_channels_log


# ===== 修改6：计算刺激前后的时间序列 =====
alpha_tc_A = compute_band_power_timecourse(epochs_A, fmin, fmax)
alpha_tc_B = compute_band_power_timecourse(epochs_B, fmin, fmax)

times_ms = epochs.times * 1000

# ======= 绘制时间序列曲线 =======
fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(times_ms, alpha_tc_A, 'g-', linewidth=2.5, label=f'{condition_A_label}')
ax.plot(times_ms, alpha_tc_B, 'b-', linewidth=2.5, label=f'{condition_B_label}')

# 高亮刺激前后的时间窗口
ax.axvspan(time_window_pre[0] * 1000, time_window_pre[1] * 1000,
           color='red', alpha=0.2, label='Pre-stimulus window')
ax.axvspan(time_window_post[0] * 1000, time_window_post[1] * 1000,
           color='blue', alpha=0.2, label='Post-stimulus window')

# 在0ms处绘制刺激线
ax.axvline(x=0, color='black', linestyle='--', linewidth=2, alpha=0.7, label='Stimulus onset')

ax.set_xlabel('Time [ms]', fontsize=12, fontweight='bold')
ax.set_ylabel(f'{target_band_name} Power (log10)', fontsize=12, fontweight='bold')
ax.set_title(f'{target_band_name} Power Time Course: Pre vs Post Stimulus',
             fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=11)
ax.grid(True, alpha=0.3)
plt.tight_layout()

# ========== 添加保存图片的代码 ==========
timecourse_fig_file = os.path.join(subject_dir , f"timecourse.png")
plt.savefig(timecourse_fig_file, dpi=300, bbox_inches='tight')
print(f"  已保存时程曲线图: {timecourse_fig_file}")
# ======================================
plt.show()

# ============================================================
# 保存模块：保存所有结果
# ============================================================

# 使用开头已定义的 output_dir
subject_save_dir = os.path.join(output_dir, subject_id)

if not os.path.exists(subject_save_dir):
    os.makedirs(subject_save_dir)
    print(f"\n已创建文件夹: {subject_save_dir}")

print("\n正在保存结果...")

# 1. 保存差异地形图数据 (.npy)
diff_A_file = os.path.join(subject_save_dir, f"diff_{condition_A_label}.npy")
diff_B_file = os.path.join(subject_save_dir, f"diff_{condition_B_label}.npy")
np.save(diff_A_file, diff_A)
np.save(diff_B_file, diff_B)
print(f"  已保存: {diff_A_file}")
print(f"  已保存: {diff_B_file}")

# 2. 保存时程曲线数据 (.npy)
timecourse_A_file = os.path.join(subject_save_dir, f"timecourse_{condition_A_label}.npy")
timecourse_B_file = os.path.join(subject_save_dir, f"timecourse_{condition_B_label}.npy")
np.save(timecourse_A_file, alpha_tc_A)
np.save(timecourse_B_file, alpha_tc_B)
print(f"  已保存: {timecourse_A_file}")
print(f"  已保存: {timecourse_B_file}")

# 3. 保存电极位置（公共文件，只保存一次）
pos_file = os.path.join(output_dir, "electrode_positions.npy")
if not os.path.exists(pos_file):
    np.save(pos_file, pos)
    print(f"  已保存电极位置: {pos_file}")

# 4. 保存时间轴（公共文件，只保存一次）
times_file = os.path.join(output_dir, "time_axis_ms.npy")
if not os.path.exists(times_file):
    np.save(times_file, times_ms)
    print(f"  已保存时间轴: {times_file}")

