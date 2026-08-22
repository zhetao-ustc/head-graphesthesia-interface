#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""盲人导航实验统一统计程序。

基于以下三个既有绘图程序的数据处理逻辑：
1. test_0523_zhuanti_paint11.py
2. test_0523_zhixian_paint4.py
3. test_0523_maze_paint3.py

程序读取三份汇总Excel，以参与者为统计单位计算组均值、样本标准差
以及双侧配对t检验，并将全部结果保存为一个TXT文件。

默认情况下，程序读取项目根目录 Source_data 中的三份Excel；
也可以使用 --data-dir 指定其他数据文件夹。
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from scipy import stats


TURN_FILE = "Fig4b_turning_source_data.xlsx"
STRAIGHT_FILE = "Fig4e_straight_path_source_data.xlsx"
MAZE_FILE = "Fig4h_maze_source_data.xlsx"


def participant_sort_key(participant: str) -> int:
    """按BP1、BP2……的数字部分排序。"""
    text = str(participant)
    digits = "".join(ch for ch in text if ch.isdigit())
    return int(digits) if digits else 10**9


def normalize_participants(df: pd.DataFrame) -> pd.DataFrame:
    """公开数据中的参与者编号已经统一为 BP1-BP10。"""
    return df.copy()


def sample_summary(values: Iterable[float]) -> tuple[float, float, int]:
    """返回均值、样本标准差(ddof=1)和样本量。"""
    arr = np.asarray(list(values), dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return np.nan, np.nan, 0
    sd = float(np.std(arr, ddof=1)) if arr.size > 1 else np.nan
    return float(np.mean(arr)), sd, int(arr.size)


def format_p(p_value: float) -> str:
    """以适合科研结果表的方式格式化P值。"""
    if not np.isfinite(p_value):
        return "nan"
    if p_value < 0.0001:
        return f"{p_value:.3e}"
    return f"{p_value:.4f}"


def paired_result(
    left: pd.Series,
    right: pd.Series,
) -> dict[str, float]:
    """删除不完整配对后进行双侧配对t检验。"""
    paired = pd.concat(
        [left.rename("left"), right.rename("right")], axis=1
    ).dropna()
    if len(paired) < 2:
        raise ValueError("完整配对少于2组，无法进行配对t检验。")
    test = stats.ttest_rel(paired["left"], paired["right"])
    left_mean, left_sd, _ = sample_summary(paired["left"])
    right_mean, right_sd, _ = sample_summary(paired["right"])
    differences = paired["left"] - paired["right"]
    diff_mean, diff_sd, _ = sample_summary(differences)
    return {
        "n": len(paired),
        "left_mean": left_mean,
        "left_sd": left_sd,
        "right_mean": right_mean,
        "right_sd": right_sd,
        "diff_mean": diff_mean,
        "diff_sd": diff_sd,
        "t": float(test.statistic),
        "df": len(paired) - 1,
        "p": float(test.pvalue),
    }


def result_lines(
    name: str,
    left_label: str,
    right_label: str,
    result: dict[str, float],
    unit: str = "",
    digits: int = 3,
) -> list[str]:
    suffix = f" {unit}" if unit else ""
    return [
        f"{name}",
        f"  {left_label}: {result['left_mean']:.{digits}f} ± "
        f"{result['left_sd']:.{digits}f}{suffix}",
        f"  {right_label}: {result['right_mean']:.{digits}f} ± "
        f"{result['right_sd']:.{digits}f}{suffix}",
        f"  {left_label} - {right_label}: {result['diff_mean']:.{digits}f} ± "
        f"{result['diff_sd']:.{digits}f}{suffix}",
        f"  Paired two-sided t-test: t({result['df']}) = {result['t']:.3f}, "
        f"P = {format_p(result['p'])}, n = {result['n']}",
    ]


def analyze_turning(path: Path) -> list[str]:
    """分析转体实验：每人先对7个方向取平均，再进行组水平统计。"""
    df = normalize_participants(pd.read_excel(path))
    required = {
        "participant", "nav_method", "direction", "abs_error", "avg_speed",
        "duration",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"转体文件缺少字段: {sorted(missing)}")

    methods = set(df["nav_method"].dropna().astype(str))
    if not {"helmet", "voice"}.issubset(methods):
        raise ValueError("转体文件必须同时包含 helmet 和 voice。")

    # 每名参与者在每种条件下对7个方向取平均。
    subject_means = (
        df.groupby(["participant", "nav_method"], as_index=False)[
            ["abs_error", "avg_speed", "duration"]
        ]
        .mean()
    )
    wide = subject_means.pivot(index="participant", columns="nav_method")
    participants = sorted(wide.index, key=participant_sort_key)
    wide = wide.loc[participants]

    error = paired_result(wide["abs_error"]["helmet"], wide["abs_error"]["voice"])
    speed = paired_result(wide["avg_speed"]["helmet"], wide["avg_speed"]["voice"])
    duration = paired_result(wide["duration"]["helmet"], wide["duration"]["voice"])

    lines = [
        "=" * 78,
        "1. 转体实验：头部界面 vs 语音提示",
        "=" * 78,
        f"输入文件: {path}",
        f"原始汇总记录数: {len(df)}",
        f"参与者数: {len(participants)}",
        "统计单位: 每名参与者在7个目标方向上的平均值",
        "误差表示: mean ± sample SD across participants",
        "",
    ]
    lines += result_lines("平均绝对误差", "Helmet", "Voice", error, "deg", 2)
    lines.append("")
    lines += result_lines("平均角速度", "Helmet", "Voice", speed, "deg/s", 2)
    lines.append("")
    lines += result_lines("转体持续时间", "Helmet", "Voice", duration, "s", 2)

    # 各方向描述性统计，与原转体绘图程序一致。
    direction_order = ["后", "右下", "右", "右上", "左上", "左", "左下"]
    lines += ["", "各目标方向的绝对误差（描述性统计）:"]
    for direction in direction_order:
        sub = df[df["direction"] == direction]
        h_mean, h_sd, h_n = sample_summary(
            sub[sub["nav_method"] == "helmet"]["abs_error"]
        )
        v_mean, v_sd, v_n = sample_summary(
            sub[sub["nav_method"] == "voice"]["abs_error"]
        )
        lines.append(
            f"  {direction}: Helmet {h_mean:.2f} ± {h_sd:.2f} deg (n={h_n}); "
            f"Voice {v_mean:.2f} ± {v_sd:.2f} deg (n={v_n})"
        )
    return lines


def analyze_straight(path: Path) -> list[str]:
    """分析直线避障：每人3轮取平均，碰撞次数按原程序求3轮总和。"""
    df = normalize_participants(pd.read_excel(path))
    required = {
        "participant", "nav_method", "round", "avg_speed", "total_distance",
        "straightness", "collision_count", "total_time",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"直线避障文件缺少字段: {sorted(missing)}")

    rows = []
    for (participant, method), sub in df.groupby(["participant", "nav_method"]):
        rows.append(
            {
                "participant": participant,
                "nav_method": method,
                "avg_speed": sub["avg_speed"].mean(),
                "total_distance": sub["total_distance"].mean(),
                "straightness": sub["straightness"].mean(),
                "collision_count_3round_sum": sub["collision_count"].sum(),
                "collision_count_per_round": sub["collision_count"].mean(),
                "total_time": sub["total_time"].mean(),
                "round_count": sub["round"].nunique(),
            }
        )
    subject_summary = pd.DataFrame(rows)
    wide = subject_summary.pivot(index="participant", columns="nav_method")
    participants = sorted(wide.index, key=participant_sort_key)
    wide = wide.loc[participants]

    metric_specs = [
        ("平均行走速度", "avg_speed", "m/s", 3),
        ("平均路径长度", "total_distance", "m", 2),
        ("直线度", "straightness", "ratio", 3),
        ("3轮累计碰撞次数", "collision_count_3round_sum", "count", 2),
        ("每轮平均碰撞次数", "collision_count_per_round", "count/round", 2),
        ("平均完成时间", "total_time", "s", 2),
    ]

    lines = [
        "",
        "=" * 78,
        "2. 直线避障实验：头部界面 vs 盲杖",
        "=" * 78,
        f"输入文件: {path}",
        f"逐轮汇总记录数: {len(df)}",
        f"参与者数: {len(participants)}",
        "统计单位: 每名参与者；速度、路径、直线度和时间对3轮取平均，",
        "          碰撞次数同时报告3轮总和及每轮平均值。",
        "误差表示: mean ± sample SD across participants",
        "",
    ]
    for i, (label, metric, unit, digits) in enumerate(metric_specs):
        result = paired_result(wide[metric]["helmet"], wide[metric]["cane"])
        lines += result_lines(label, "Helmet", "Cane", result, unit, digits)
        if i < len(metric_specs) - 1:
            lines.append("")
    return lines


def analyze_maze(path: Path) -> list[str]:
    """分析迷宫实验：沿用原程序，只分析round=1。"""
    df = normalize_participants(pd.read_excel(path))
    required = {
        "participant", "nav_method", "round", "avg_speed_xy",
        "total_distance_xy", "Collusion count", "total_time", "straightness",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"迷宫文件缺少字段: {sorted(missing)}")

    df = df[df["round"] == 1].copy()
    duplicate_counts = df.groupby(["participant", "nav_method"]).size()
    if (duplicate_counts > 1).any():
        duplicated = duplicate_counts[duplicate_counts > 1]
        raise ValueError(f"迷宫round=1存在重复参与者-条件记录:\n{duplicated}")

    wide = df.pivot(
        index="participant",
        columns="nav_method",
        values=[
            "avg_speed_xy", "total_distance_xy", "Collusion count",
            "total_time", "straightness",
        ],
    )
    participants = sorted(wide.index, key=participant_sort_key)
    wide = wide.loc[participants]

    metric_specs = [
        ("XY平面平均速度", "avg_speed_xy", "m/s", 3),
        ("XY平面路径长度", "total_distance_xy", "m", 2),
        ("碰撞次数", "Collusion count", "count", 2),
        ("完成时间", "total_time", "s", 2),
        ("直线度", "straightness", "ratio", 3),
    ]

    lines = [
        "",
        "=" * 78,
        "3. 迷宫实验：头部界面 vs 盲杖",
        "=" * 78,
        f"输入文件: {path}",
        f"round=1记录数: {len(df)}",
        f"参与者数: {len(participants)}",
        "统计单位: 每名参与者在round=1中的结果",
        "误差表示: mean ± sample SD across participants",
        "",
    ]
    for i, (label, metric, unit, digits) in enumerate(metric_specs):
        result = paired_result(wide[metric]["helmet"], wide[metric]["cane"])
        lines += result_lines(label, "Helmet", "Cane", result, unit, digits)
        if i < len(metric_specs) - 1:
            lines.append("")
    return lines


def default_data_dir(script_dir: Path) -> Path:
    return script_dir.parent / "Source_data"


def parse_args() -> argparse.Namespace:
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="计算转体、直线避障和迷宫实验的均值、标准差及配对t检验。"
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=default_data_dir(script_dir),
        help="三份Excel所在目录（默认使用项目根目录Source_data）。",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=script_dir / "navigation_statistics_results.txt",
        help="输出TXT文件路径。",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_dir = args.data_dir.resolve()
    output_path = args.output.resolve()

    turn_path = data_dir / TURN_FILE
    straight_path = data_dir / STRAIGHT_FILE
    maze_path = data_dir / MAZE_FILE
    for path in [turn_path, straight_path, maze_path]:
        if not path.exists():
            raise FileNotFoundError(f"找不到输入文件: {path}")

    lines = [
        "盲人导航实验统一统计结果",
        "统计方法：以参与者为统计单位，报告组均值 ± 样本标准差，",
        "          条件间比较采用双侧配对t检验。",
        "",
    ]
    lines += analyze_turning(turn_path)
    lines += analyze_straight(straight_path)
    lines += analyze_maze(maze_path)
    lines += [
        "",
        "=" * 78,
        "说明",
        "=" * 78,
        "1. 参与者编号使用公开数据中的BP1-BP10。",
        "2. 所有±数值均为参与者之间的样本标准差（ddof=1）。",
        "3. 直线避障的碰撞次数在原程序中为每名参与者3轮之和；",
        "   本程序同时报告3轮总和及每轮平均值。",
        "4. 迷宫分析沿用原程序，只使用round=1。",
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"统计完成，结果已保存至: {output_path}")


if __name__ == "__main__":
    main()