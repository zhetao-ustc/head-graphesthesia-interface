import numpy as np
import matplotlib.pyplot as plt
import mne
import os
from datetime import datetime

# ======= 文件路径配置 =======
DATA_ROOT = r"path/to/raw_EEG"

recording_id = "P1_session1"

file_path = os.path.join(
    DATA_ROOT,
    recording_id,
    "Untitled.vhdr"
)

subject_id = recording_id

# 设置保存根目录
save_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "result_P300_delay_all")
os.makedirs(save_root, exist_ok=True)

# ===== 1. 导入数据 =====
raw = mne.io.read_raw_brainvision(file_path, preload=True)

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

# ===== 6. 滤波 =====
raw_filter = raw_ref.copy()
raw_filter.filter(l_freq=0.1, h_freq=15)  # 更高的低频截止，去掉慢漂移
raw_filter.notch_filter(freqs=50)  # 去市电
raw_filter.plot(start=0, duration=1, n_channels=32, block=True, title='滤波后数据')

# ===== 7. ICA 去伪迹 =====
ica = mne.preprocessing.ICA(n_components=20, random_state=97, max_iter=800, method='fastica')
ica.fit(raw_filter)
ica.plot_components()  # 挑选坏成分
ica.plot_sources(raw_filter, block=True, title='请挑选出伪迹')

raw_recons = ica.apply(raw_filter.copy())
raw_recons.plot(start=0, duration=1, n_channels=32, title='ICA后数据')

# ===== 8. 提取 Epochs（改进版）=====
print("\n" + "=" * 60)
print("提取Epochs中...")
print("=" * 60)

events, event_id_from_annot = mne.events_from_annotations(raw_recons)
print(f"提取到事件总数: {len(events)}")
print(f"事件类型: {event_id_from_annot}")

event_dict = {
    'Stimulus/S  1': event_id_from_annot['Stimulus/S  1'],
    'Stimulus/S  2': event_id_from_annot['Stimulus/S  2'],
}

# ============================================================
# 重要：不移动事件时间。
# 这里的 0 s 保留为“刺激指令/开始加热”的时间，而不是机械刺激完全形成的时间。
# SMA 触觉刺激存在机械建立过程，因此把估计的有效触觉形成时间单独标出来，
# 后续 P3-like 分析窗口在这个时间基础上向后推。
# ============================================================
stim_delay = 0.0  # 不用于校正事件，仅用于打印说明；不要直接改成 0.3 去移动 event
sfreq = raw_recons.info['sfreq']

# 不移动 marker，保证 baseline 仍然是刺激指令前的干净基线
events_corrected = events.copy()

# ===== SMA 触觉形成时间与分析窗口 =====
sma_delay = 0.30  # 估计 SMA 有效触觉刺激形成时间，单位：s，可根据实测改成 0.2/0.3/0.4

early_win = (sma_delay, sma_delay + 0.25)          # 0.30–0.55 s：早期触觉相关正波
p3like_win = (sma_delay + 0.30, sma_delay + 0.60)  # 0.60–0.90 s：P3-like / delayed P300 候选窗口

print(f"SMA估计有效触觉形成时间: {sma_delay:.2f} s")
print(f"Early positive window: {early_win[0]:.2f}-{early_win[1]:.2f} s")
print(f"P3-like window: {p3like_win[0]:.2f}-{p3like_win[1]:.2f} s")


epochs = mne.Epochs(
    raw_recons, events_corrected, event_id=event_dict,
    tmin=-0.5, tmax=2,  # 延长到2s，覆盖SMA延迟后的P3-like窗口
    baseline=(-0.5, -0.05),  # 避开0点附近可能的触发/电气瞬态
    preload=True,
    reject_by_annotation=True,  # 自动剔除标记的坏段
    verbose=True
)
print(f"\n初始试次数：S1={len(epochs['Stimulus/S  1'])}, S2={len(epochs['Stimulus/S  2'])}")


# ===== 9. 剔除极值试次 =====
print("\n正在剔除极值试次...")
reject_criteria = dict(eeg=150e-6)  # ⭐ 如果试次太少，改为 200e-6
epochs.drop_bad(reject=reject_criteria)

print(f"剔除后试次数：S1={len(epochs['Stimulus/S  1'])}, S2={len(epochs['Stimulus/S  2'])}")

# ===== 10. 计算平均ERP=====
print("\n计算平均ERP...")
evoked1 = epochs['Stimulus/S  1'].average()
evoked2 = epochs['Stimulus/S  2'].average()
print(f"✓ 已计算evoked1和evoked2")

# 查看所有电极名称
print("\n=== 全部电极名称 ===")
for i, ch in enumerate(evoked1.ch_names):
    print(f"{i+1:2d}. {ch}")
print(f"\n共 {len(evoked1.ch_names)} 个电极")



# ===== 10.5 保存单被试 Pz / Cz / ROI 的ERP数据（用于跨被试平均）=====
# ⭐ 每次换被试，只改这里两个变量
SUBJECT_ID = subject_id
SAVE_DIR = save_root
os.makedirs(SAVE_DIR, exist_ok=True)

#target_channels = ['Pz', 'Cz', 'CPz', 'P3', 'P4', 'CP3', 'CP4']
target_channels = ['Pz', 'Cz']

# 找到目标通道索引（如果缺失会警告）
ch_names = evoked1.ch_names
picks_target = []
picks_names  = []
for ch in target_channels:
    if ch in ch_names:
        picks_target.append(ch_names.index(ch))
        picks_names.append(ch)
    else:
        print(f"⚠️ 通道 {ch} 不存在，跳过")

# 提取数据（单位：V；画图时再 *1e6 转 µV）
times = evoked1.times  # 两个条件时间轴一致
s1_data = evoked1.data[picks_target, :]   # shape: (n_ch, n_times)
s2_data = evoked2.data[picks_target, :]

# 同时保存每个 epoch 的数据，后面可做跨被试统计（可选但推荐）
s1_epochs_data = epochs['Stimulus/S  1'].get_data()[:, picks_target, :]  # (n_trials, n_ch, n_times)
s2_epochs_data = epochs['Stimulus/S  2'].get_data()[:, picks_target, :]

# --- 1) 保存为 npz，轻量、易读 ---
npz_path = os.path.join(SAVE_DIR, f'{SUBJECT_ID}_PzCz.npz')
np.savez(
    npz_path,
    subject_id=SUBJECT_ID,
    ch_names=np.array(picks_names),
    sfreq=evoked1.info['sfreq'],
    times=times,
    s1_evoked=s1_data,          # (n_ch, n_times) 平均后的ERP
    s2_evoked=s2_data,
    s1_epochs=s1_epochs_data,   # (n_trials, n_ch, n_times) 单试次
    s2_epochs=s2_epochs_data,
    n_trials_s1=s1_epochs_data.shape[0],
    n_trials_s2=s2_epochs_data.shape[0],
)
print(f"✓ 已保存 npz: {npz_path}")


# ===== 11. 自动布局绘制所有通道 EP =====
def plot_all_channels(evoked_list, labels, colors, title):
    """绘制所有通道的ERP对比"""
    channels = evoked_list[0].info['ch_names']
    n_channels = len(channels)
    n_cols = 4
    n_rows = int(np.ceil(n_channels / n_cols))
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(n_cols * 3, n_rows * 2.5))
    axes = axes.flatten()  # ⭐ 改进：处理1D和2D情况

    for ch_idx, ch_name in enumerate(channels):
        ax = axes[ch_idx]
        for evoked, label, color in zip(evoked_list, labels, colors):
            ax.plot(evoked.times, evoked.data[ch_idx] * 1e6, label=label, color=color, linewidth=1.5)

        ax.axhline(0, color='black', linestyle='--', linewidth=0.8, alpha=0.5)
        ax.axvline(0, color='red', linestyle='--', linewidth=0.8, alpha=0.3)
        ax.set_title(ch_name, fontsize=9, fontweight='bold')
        ax.tick_params(labelsize=7)
        ax.grid(True, alpha=0.3)
        ax.set_ylabel('µV', fontsize=7)
        ax.set_xlabel('Time (s)', fontsize=7)

    # 删除多余的子图
    for ch_idx in range(n_channels, len(axes)):
        fig.delaxes(axes[ch_idx])

    fig.suptitle(title, fontsize=14, fontweight='bold')
    fig.legend(labels, loc='upper right', fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.96])

    save_path_all = os.path.join(SAVE_DIR, f'{SUBJECT_ID}_all_channels_ERP.png')
    fig.savefig(save_path_all, dpi=300, bbox_inches='tight')
    print(f"✓ 已保存多通道ERP图: {save_path_all}")

    plt.show()

print("\n绘制所有通道ERP...")
plot_all_channels([evoked1, evoked2], ['S1 scalp compression', 'S2 hair compression'], ['b', 'r'], 'ERP: All Channels')
