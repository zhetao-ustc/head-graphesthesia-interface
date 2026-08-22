"""
直线避障实验：自动读取恢复的起止时间并绘制一页纵向 A4 PDF

版式：
    第1行：Round 1，BP1-BP10
    第2行：Round 2，BP1-BP10
    第3行：Round 3，BP1-BP10

每个小图：
    Helmet = 蓝色
    Cane   = 红色

说明：
1. 不再显示窗口，也不再要求手动输入起止时间。
2. 起止时间直接读取“Processed_data/Straight_path_fixed_intervals.xlsx”。
3. 参与者编号使用公开数据中的 BP1-BP10。
4. 所有小图统一使用相同的 X 轴范围和刻度，保证横向尺度可比。
5. 三行轨迹仅占纵向 A4 页面的上部，页面下部留给后续实验内容。
6. 生成PDF的同时，自动导出一个包含全部绘图数据的Excel。
"""

from pathlib import Path
import re

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator


# =============================================================================
# 1. 路径设置
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FOLDER = PROJECT_ROOT / "Raw_data" / "Straight_path"
BREAKPOINT_EXCEL = PROJECT_ROOT / "Processed_data" / "Straight_path_fixed_intervals.xlsx"
OUTPUT_PDF = Path(r"直线实验_3轮_每行10人.pdf")
OUTPUT_EXCEL = Path(r"直线实验_3轮_绘图数据.xlsx")


# =============================================================================
# 2. PDF版式参数
# =============================================================================

# 纵向 A4：8.27 × 11.69 inch
PAGE_SIZE = (8.27, 11.69)

# 三行轨迹在整张A4纸中的位置。
# 如果后续需要在同一页加入其他实验，可修改 TOP/BOTTOM。
PANEL_LEFT = 0.055
PANEL_RIGHT = 0.985
PANEL_TOP = 0.945
PANEL_BOTTOM = 0.555

# 子图之间的距离：10列需要尽量紧凑
WSPACE = 0.12
HSPACE = 0.18

# 轨迹线
HELMET_COLOR = "#1565C0"
CANE_COLOR = "#D32F2F"
HELMET_LINEWIDTH = 0.65
CANE_LINEWIDTH = 0.55

# 起点和终点标记
START_MARKER_SIZE = 7
END_MARKER_SIZE = 7

# 60组有效轨迹的实际全局范围：
# xmin = -1.370378296 m，xmax = 1.368165771 m
# 因此统一使用 -1.5～1.5 m，既覆盖全部轨迹，又只保留少量边距。
SHARED_X_LIMITS = (-1.5, 1.5)
SHARED_X_TICKS = (-1.5, 0.0, 1.5)

# Y轴留白
Y_MARGIN_RATIO = 0.025
Y_MARGIN_MIN_M = 0.06

# 是否让同一轮10个人使用相同的Y轴范围。
# True 更方便横向比较，也能保持所有轨迹高度一致。
SHARED_Y_LIMIT_PER_ROUND = True

# 是否显示起止点
SHOW_START_END_MARKERS = True


# =============================================================================
# 3. Matplotlib风格
# =============================================================================

plt.rcParams.update(
    {
        "font.family": "Arial",
        "font.size": 5.5,
        "axes.linewidth": 0.45,
        "xtick.major.width": 0.4,
        "ytick.major.width": 0.4,
        "xtick.major.size": 2.0,
        "ytick.major.size": 2.0,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.transparent": False,
    }
)


# =============================================================================
# 4. 文件名和编号处理
# =============================================================================

FILENAME_PATTERN = re.compile(
    r"(?P<date>\d{4})_"
    r"(?P<participant>BP\d+)_"
    r"zhixian_"
    r"No(?P<round>[123])_"
    r"(?P<condition>helmet|cane)_"
    r"\d+\.csv$",
    flags=re.IGNORECASE,
)


def raw_to_display_participant(raw_participant):
    """公开数据中的参与者编号已经统一为 BP1-BP10。"""
    return str(raw_participant)


def participant_number(display_participant):
    return int(str(display_participant).replace("BP", ""))


def parse_csv_filename(filename):
    match = FILENAME_PATTERN.search(Path(filename).name)
    if match is None:
        raise ValueError(f"无法解析CSV文件名：{filename}")

    info = match.groupdict()
    info["round"] = int(info["round"])
    info["condition"] = info["condition"].lower()
    info["display_participant"] = raw_to_display_participant(info["participant"])
    return info


# =============================================================================
# 5. 读取恢复的起止时间
# =============================================================================

def load_breakpoints(excel_path):
    """
    返回：
        breakpoints[CSV文件名] = {
            "start_time": ...,
            "end_time": ...,
            ...
        }
    """
    excel_path = Path(excel_path)
    if not excel_path.exists():
        raise FileNotFoundError(f"找不到起止时间Excel：{excel_path.resolve()}")

    # 优先读取“全部起止点”；如果工作表名称变化，则读取第一个工作表。
    try:
        table = pd.read_excel(excel_path, sheet_name="全部起止点", header=3)
    except ValueError:
        table = pd.read_excel(excel_path, sheet_name=0, header=3)

    required_columns = {
        "Raw CSV filename",
        "Start time (s)",
        "End time (s)",
    }
    missing = required_columns - set(table.columns)
    if missing:
        raise ValueError(
            "起止时间Excel缺少必要列："
            + ", ".join(sorted(missing))
        )

    table = table.dropna(subset=["Raw CSV filename"]).copy()

    breakpoints = {}
    for _, row in table.iterrows():
        filename = Path(str(row["Raw CSV filename"])).name
        breakpoints[filename] = {
            "start_time": float(row["Start time (s)"]),
            "end_time": float(row["End time (s)"]),
            "display_participant": str(row.get("Display ID", "")),
            "raw_participant": str(row.get("Raw ID", "")),
            "round": int(row.get("Round", 0)),
            "condition": str(row.get("Condition", "")).lower(),
        }

    return breakpoints


# =============================================================================
# 6. 读取并截取单个CSV
# =============================================================================

def read_and_interpolate_csv(csv_path):
    """
    严格沿用原处理程序的数据读取方式：
    - skiprows=6
    - 从第一个完整帧开始
    - 对后续缺失值进行线性插值和前后填充
    """
    data = pd.read_csv(csv_path, skiprows=6)
    data.columns = [str(column).strip() for column in data.columns]

    data_columns = [
        column for column in data.columns
        if column not in ["Frame", "Time"]
    ]

    all_valid_mask = data[data_columns].notna().all(axis=1)
    if not all_valid_mask.any():
        raise ValueError(f"CSV中没有完整数据帧：{csv_path.name}")

    first_valid_index = all_valid_mask.idxmax()
    data = data.loc[first_valid_index:].reset_index(drop=True)

    data[data_columns] = data[data_columns].interpolate(
        method="linear",
        limit_direction="forward",
    )
    data[data_columns] = data[data_columns].ffill().bfill()

    return data


def crop_trajectory(csv_path, start_time, end_time):
    data = read_and_interpolate_csv(csv_path)

    time = pd.to_numeric(data["Time"], errors="coerce").to_numpy(float)

    if "X.1" in data.columns:
        x_column, y_column = "X.1", "Y.1"
    elif "X.2" in data.columns:
        x_column, y_column = "X.2", "Y.2"
    else:
        raise KeyError(f"{csv_path.name} 中找不到位置列 X.1/Y.1 或 X.2/Y.2")

    x = pd.to_numeric(data[x_column], errors="coerce").to_numpy(float) / 1000.0
    y = pd.to_numeric(data[y_column], errors="coerce").to_numpy(float) / 1000.0

    start_index = int(np.argmin(np.abs(time - start_time)))
    end_index = int(np.argmin(np.abs(time - end_time))) + 1

    start_index = max(0, min(start_index, len(time) - 1))
    end_index = max(start_index + 1, min(end_index, len(time)))

    return {
        "time": time[start_index:end_index],
        "x": x[start_index:end_index],
        "y": y[start_index:end_index],
        "start_index": start_index,
        "end_index_exclusive": end_index,
        "actual_start_time": float(time[start_index]),
        "actual_end_time": float(time[end_index - 1]),
    }


# =============================================================================
# 7. 加载全部60组轨迹
# =============================================================================

def load_all_trajectories(csv_folder, breakpoint_excel):
    csv_folder = Path(csv_folder)
    if not csv_folder.exists():
        raise FileNotFoundError(f"找不到CSV文件夹：{csv_folder.resolve()}")

    breakpoints = load_breakpoints(breakpoint_excel)
    trajectories = {}

    csv_files = sorted(csv_folder.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"CSV文件夹中没有CSV：{csv_folder.resolve()}")

    for csv_path in csv_files:
        filename = csv_path.name
        if filename not in breakpoints:
            print(f"警告：Excel中没有 {filename} 的起止时间，跳过。")
            continue

        info = parse_csv_filename(filename)
        point = breakpoints[filename]

        trajectory = crop_trajectory(
            csv_path,
            point["start_time"],
            point["end_time"],
        )
        trajectory.update(info)
        trajectory["filename"] = filename

        key = (
            info["display_participant"],
            info["round"],
            info["condition"],
        )
        trajectories[key] = trajectory

    return trajectories


# =============================================================================
# 8. 坐标范围
# =============================================================================

def finite_values(*arrays):
    valid_arrays = []
    for array in arrays:
        if array is None:
            continue
        array = np.asarray(array, dtype=float)
        valid_arrays.append(array[np.isfinite(array)])

    if not valid_arrays:
        return np.array([], dtype=float)

    return np.concatenate(valid_arrays)


def padded_limits(values, ratio, minimum_margin):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]

    if values.size == 0:
        return (-1.0, 1.0)

    value_min = float(np.min(values))
    value_max = float(np.max(values))
    span = value_max - value_min
    margin = max(span * ratio, minimum_margin)

    if span < 1e-9:
        value_min -= minimum_margin
        value_max += minimum_margin
        margin = 0.0

    return value_min - margin, value_max + margin


def round_y_limits(trajectories, round_number, participant_order):
    values = []
    for participant in participant_order:
        for condition in ["helmet", "cane"]:
            item = trajectories.get((participant, round_number, condition))
            if item is not None:
                values.append(item["y"])

    return padded_limits(
        finite_values(*values),
        Y_MARGIN_RATIO,
        Y_MARGIN_MIN_M,
    )


# =============================================================================
# 9. 绘制单个小图
# =============================================================================

def draw_trajectory(ax, trajectory, color, linewidth):
    x = trajectory["x"]
    y = trajectory["y"]

    ax.plot(
        x,
        y,
        color=color,
        linewidth=linewidth,
        solid_capstyle="round",
        solid_joinstyle="round",
        zorder=2,
    )

    if SHOW_START_END_MARKERS and len(x) > 0:
        ax.scatter(
            x[0], y[0],
            s=START_MARKER_SIZE,
            marker="o",
            facecolor="white",
            edgecolor=color,
            linewidth=0.45,
            zorder=4,
        )
        ax.scatter(
            x[-1], y[-1],
            s=END_MARKER_SIZE,
            marker="s",
            facecolor="white",
            edgecolor=color,
            linewidth=0.45,
            zorder=4,
        )


def style_small_axis(ax, display_participant, round_number, column_index):
    ax.set_title(display_participant, fontsize=6.2, pad=1.2)

    ax.set_xticks(SHARED_X_TICKS)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.tick_params(axis="both", labelsize=4.4, pad=1.0)

    # 每一行只有最左侧小图显示X、Y轴刻度数字。
    # 其余小图保留刻度线，但隐藏刻度数字。
    show_tick_labels = column_index == 0
    ax.tick_params(
        axis="x",
        labelbottom=show_tick_labels,
    )
    ax.tick_params(
        axis="y",
        labelleft=show_tick_labels,
    )

    ax.grid(
        True,
        color="#BDBDBD",
        linewidth=0.25,
        alpha=0.42,
    )

    for spine in ax.spines.values():
        spine.set_linewidth(0.4)
        spine.set_color("#555555")

    # 每行只有第一个小图显示Y轴标题，其余仍保留刻度，便于读数。
    if column_index == 0:
        ax.set_ylabel(
            f"Round {round_number}\nY (m)",
            fontsize=5.2,
            labelpad=2.0,
        )

    # 只有最下面一行显示X轴标题，减少三行之间的占用。
    if round_number == 3:
        ax.set_xlabel("X (m)", fontsize=5.0, labelpad=1.0)


# =============================================================================
# 10. 生成单页PDF：三轮，每轮一行10人
# =============================================================================

def create_pdf(trajectories, output_pdf):
    participant_order = [f"BP{i}" for i in range(1, 11)]
    round_order = [1, 2, 3]

    figure = plt.figure(figsize=PAGE_SIZE, facecolor="white")
    grid = figure.add_gridspec(
        nrows=3,
        ncols=10,
        left=PANEL_LEFT,
        right=PANEL_RIGHT,
        top=PANEL_TOP,
        bottom=PANEL_BOTTOM,
        wspace=WSPACE,
        hspace=HSPACE,
    )

    for row_index, round_number in enumerate(round_order):
        shared_y_limits = None
        if SHARED_Y_LIMIT_PER_ROUND:
            shared_y_limits = round_y_limits(
                trajectories,
                round_number,
                participant_order,
            )

        for column_index, participant in enumerate(participant_order):
            ax = figure.add_subplot(grid[row_index, column_index])

            helmet = trajectories.get((participant, round_number, "helmet"))
            cane = trajectories.get((participant, round_number, "cane"))

            if helmet is not None:
                draw_trajectory(
                    ax,
                    helmet,
                    HELMET_COLOR,
                    HELMET_LINEWIDTH,
                )

            if cane is not None:
                draw_trajectory(
                    ax,
                    cane,
                    CANE_COLOR,
                    CANE_LINEWIDTH,
                )

            if helmet is None and cane is None:
                ax.text(
                    0.5, 0.5, "No data",
                    transform=ax.transAxes,
                    ha="center",
                    va="center",
                    fontsize=5,
                    color="#777777",
                )

            # 所有30个小图使用同一X轴范围，保证横向尺度完全一致。
            ax.set_xlim(SHARED_X_LIMITS)

            if shared_y_limits is not None:
                ax.set_ylim(shared_y_limits)
            else:
                y_values = finite_values(
                    helmet["y"] if helmet is not None else None,
                    cane["y"] if cane is not None else None,
                )
                ax.set_ylim(
                    padded_limits(
                        y_values,
                        Y_MARGIN_RATIO,
                        Y_MARGIN_MIN_M,
                    )
                )

            style_small_axis(
                ax,
                participant,
                round_number,
                column_index,
            )

    legend_handles = [
        Line2D(
            [0], [0],
            color=HELMET_COLOR,
            linewidth=1.1,
            label="Helmet",
        ),
        Line2D(
            [0], [0],
            color=CANE_COLOR,
            linewidth=1.1,
            label="Cane",
        ),
        Line2D(
            [0], [0],
            color="#555555",
            marker="o",
            markerfacecolor="white",
            markersize=3.2,
            linewidth=0,
            label="Start",
        ),
        Line2D(
            [0], [0],
            color="#555555",
            marker="s",
            markerfacecolor="white",
            markersize=3.0,
            linewidth=0,
            label="End",
        ),
    ]

    figure.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.52, 0.982),
        ncol=4,
        frameon=False,
        fontsize=6.2,
        handlelength=1.8,
        columnspacing=1.4,
    )

    figure.text(
        0.055,
        0.973,
        "Straight-line obstacle avoidance",
        ha="left",
        va="center",
        fontsize=8,
        fontweight="bold",
    )

    output_pdf = Path(output_pdf)
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    with PdfPages(output_pdf) as pdf:
        pdf.savefig(
            figure,
            facecolor="white",
            edgecolor="none",
        )

    plt.close(figure)
    print(f"PDF已保存：{output_pdf.resolve()}")


# =============================================================================
# 11. 导出用于绘图的全部数据
# =============================================================================

def export_plot_data_to_excel(trajectories, output_excel):
    """
    将最终PDF实际使用的全部有效数据导出到一个Excel。

    工作表：
        README       数据说明
        Breakpoints  60组轨迹的起止时间和索引
        Round1_Data  第1轮全部绘图点
        Round2_Data  第2轮全部绘图点
        Round3_Data  第3轮全部绘图点

    每个数据点均保留：
        最终参与者编号、轮次、条件、原始CSV文件名、
        轨迹内序号、处理后数据索引、时间、X、Y、点类型。

    注意：
        Excel中的参与者编号使用公开编号BP1-BP10；
        原始CSV文件名也使用相同的BP编号。
    """
    output_excel = Path(output_excel)
    output_excel.parent.mkdir(parents=True, exist_ok=True)

    participant_order = [f"BP{i}" for i in range(1, 11)]
    condition_order = ["helmet", "cane"]

    breakpoint_rows = []
    round_tables = {1: [], 2: [], 3: []}

    for round_number in [1, 2, 3]:
        for display_participant in participant_order:
            for condition in condition_order:
                item = trajectories.get(
                    (display_participant, round_number, condition)
                )
                if item is None:
                    continue

                number_of_points = len(item["time"])
                condition_label = (
                    "Helmet" if condition == "helmet" else "Cane"
                )

                breakpoint_rows.append(
                    {
                        "participant": display_participant,
                        "round": round_number,
                        "condition": condition_label,
                        "raw_csv_filename": item["filename"],
                        "start_time_s": item["actual_start_time"],
                        "end_time_s": item["actual_end_time"],
                        "duration_s": (
                            item["actual_end_time"]
                            - item["actual_start_time"]
                        ),
                        "start_index_0based": item["start_index"],
                        "end_index_exclusive": item[
                            "end_index_exclusive"
                        ],
                        "data_points": number_of_points,
                    }
                )

                sample_number = np.arange(
                    1,
                    number_of_points + 1,
                    dtype=int,
                )
                processed_index = np.arange(
                    item["start_index"],
                    item["end_index_exclusive"],
                    dtype=int,
                )

                point_role = np.full(
                    number_of_points,
                    "Trajectory",
                    dtype=object,
                )
                if number_of_points > 0:
                    point_role[0] = "Start"
                    point_role[-1] = "End"

                round_tables[round_number].append(
                    pd.DataFrame(
                        {
                            "participant": display_participant,
                            "round": round_number,
                            "condition": condition_label,
                            "raw_csv_filename": item["filename"],
                            "sample_in_trial": sample_number,
                            "processed_index_0based": processed_index,
                            "time_s": item["time"],
                            "x_m": item["x"],
                            "y_m": item["y"],
                            "point_role": point_role,
                        }
                    )
                )

    breakpoint_table = pd.DataFrame(breakpoint_rows)
    round_data = {
        round_number: pd.concat(
            tables,
            ignore_index=True,
        )
        for round_number, tables in round_tables.items()
    }

    total_points = sum(len(table) for table in round_data.values())

    readme_table = pd.DataFrame(
        {
            "Item": [
                "Dataset",
                "Purpose",
                "PDF layout",
                "Participants",
                "Conditions",
                "Rounds",
                "Number of trajectories",
                "Total plotted data points",
                "Round 1 data points",
                "Round 2 data points",
                "Round 3 data points",
                "Position units",
                "Time units",
                "Participant relabeling",
                "Start/End definition",
                "X-axis range in PDF",
            ],
            "Description": [
                "Straight-line obstacle avoidance plotted data",
                (
                    "All effective trajectory samples actually used "
                    "to generate the PDF figure"
                ),
                "3 rows x 10 columns; one row per round",
                "BP1-BP10 in the final figure",
                "Helmet and Cane",
                "Round 1, Round 2 and Round 3",
                len(breakpoint_table),
                total_points,
                len(round_data[1]),
                len(round_data[2]),
                len(round_data[3]),
                "metres (m)",
                "seconds (s), original motion-capture time axis",
                (
                    "Participant IDs and source CSV filenames use "
                    "the public BP1-BP10 labels"
                ),
                (
                    "Start and End are the first and last samples "
                    "of the recovered effective interval"
                ),
                "-1.5 to 1.5 m for every subplot",
            ],
        }
    )

    with pd.ExcelWriter(
        output_excel,
        engine="openpyxl",
    ) as writer:
        readme_table.to_excel(
            writer,
            sheet_name="README",
            index=False,
        )
        breakpoint_table.to_excel(
            writer,
            sheet_name="Breakpoints",
            index=False,
        )

        for round_number in [1, 2, 3]:
            round_data[round_number].to_excel(
                writer,
                sheet_name=f"Round{round_number}_Data",
                index=False,
            )

        # 简单格式设置，不改变任何数值。
        workbook = writer.book
        for worksheet in workbook.worksheets:
            worksheet.freeze_panes = "A2"
            worksheet.auto_filter.ref = worksheet.dimensions

            for cell in worksheet[1]:
                cell.font = cell.font.copy(
                    bold=True,
                    color="FFFFFF",
                )
                cell.fill = cell.fill.copy(
                    fill_type="solid",
                    fgColor="4472C4",
                )
                cell.alignment = cell.alignment.copy(
                    horizontal="center",
                    vertical="center",
                )

        # README列宽
        workbook["README"].column_dimensions["A"].width = 30
        workbook["README"].column_dimensions["B"].width = 75

        # Breakpoints列宽
        breakpoint_sheet = workbook["Breakpoints"]
        for column in ["A", "B", "C"]:
            breakpoint_sheet.column_dimensions[column].width = 13
        breakpoint_sheet.column_dimensions["D"].width = 42
        for column in ["E", "F", "G", "H", "I", "J"]:
            breakpoint_sheet.column_dimensions[column].width = 20

        # 三轮数据表列宽和数字格式
        for round_number in [1, 2, 3]:
            worksheet = workbook[f"Round{round_number}_Data"]
            widths = {
                "A": 12,
                "B": 9,
                "C": 12,
                "D": 42,
                "E": 17,
                "F": 23,
                "G": 15,
                "H": 15,
                "I": 15,
                "J": 14,
            }
            for column, width in widths.items():
                worksheet.column_dimensions[column].width = width

            for row in worksheet.iter_rows(
                min_row=2,
                min_col=7,
                max_col=9,
            ):
                row[0].number_format = "0.000000"
                row[1].number_format = "0.000000"
                row[2].number_format = "0.000000"

    print(f"绘图数据Excel已保存：{output_excel.resolve()}")
    print(
        f"Excel包含 {len(breakpoint_table)} 条轨迹，"
        f"共 {total_points} 个绘图数据点。"
    )


# =============================================================================
# 12. 主程序
# =============================================================================

def main():
    trajectories = load_all_trajectories(
        CSV_FOLDER,
        BREAKPOINT_EXCEL,
    )

    expected_keys = {
        (f"BP{i}", round_number, condition)
        for i in range(1, 11)
        for round_number in [1, 2, 3]
        for condition in ["helmet", "cane"]
    }
    missing_keys = sorted(
        expected_keys - set(trajectories),
        key=lambda item: (
            participant_number(item[0]),
            item[1],
            item[2],
        ),
    )

    if missing_keys:
        print("\n警告：以下实验缺少数据：")
        for key in missing_keys:
            print(f"  {key}")
    else:
        print("60组实验数据及起止时间均已成功读取。")

    create_pdf(
        trajectories,
        OUTPUT_PDF,
    )

    export_plot_data_to_excel(
        trajectories,
        OUTPUT_EXCEL,
    )


if __name__ == "__main__":
    main()
