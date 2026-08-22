"""
迷宫实验自动绘图程序

运行后自动输出：
1. 迷宫实验_2行5人.pdf
2. 迷宫实验_绘图数据.xlsx

版式：
    第1行：BP1-BP5
    第2行：BP6-BP10

每个小图：
    Helmet = 蓝色轨迹
    Cane   = 红色轨迹
    圆圈   = 起点，彩色轮廓、内部无填充
    方块   = 终点，彩色轮廓、内部无填充

数据处理：
    直接读取“Processed_data/Maze_fixed_intervals.xlsx”中的固定起止时间，
    不显示窗口，不询问，不需要再次手动确定起止点。

坐标范围：
    20组有效轨迹的实际范围为：
        X: -2.074719 ~ 1.671207 m
        Y: -3.306072 ~ 2.743085 m

    为保持所有小图的X/Y比例一致，同时减少无意义空白：
        X轴统一为 -2.5 ~ 2.0 m
        Y轴统一为 -3.5 ~ 3.0 m
"""

from pathlib import Path
import re

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D


# =============================================================================
# 1. 路径
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FOLDER = PROJECT_ROOT / "Raw_data" / "Maze"
BREAKPOINT_EXCEL = PROJECT_ROOT / "Processed_data" / "Maze_fixed_intervals.xlsx"

OUTPUT_PDF = Path(r"迷宫实验_2行5人.pdf")
OUTPUT_EXCEL = Path(r"迷宫实验_绘图数据.xlsx")


# =============================================================================
# 2. A4页面与绘图区域
# =============================================================================

# 纵向A4
PAGE_SIZE = (8.27, 11.69)

# 2×5迷宫图只占A4页面上部，下面留给其他实验。
PANEL_LEFT = 0.075
PANEL_RIGHT = 0.975
PANEL_TOP = 0.925
PANEL_BOTTOM = 0.570

WSPACE = 0.16
HSPACE = 0.16


# =============================================================================
# 3. 坐标轴、颜色和标记
# =============================================================================

# 每个小图使用完全一致的X轴范围和Y轴范围。
SHARED_X_LIMITS = (-2.5, 2.0)
SHARED_Y_LIMITS = (-3.5, 3.0)
SHARED_X_TICKS = (-2.0, 0.0, 2.0)
SHARED_Y_TICKS = (-3.0, 0.0, 3.0)

HELMET_COLOR = "#1565C0"
CANE_COLOR = "#D32F2F"

HELMET_LINEWIDTH = 0.75
CANE_LINEWIDTH = 0.65

START_MARKER_SIZE = 10
END_MARKER_SIZE = 10


plt.rcParams.update(
    {
        "font.family": "Arial",
        "font.size": 6,
        "axes.linewidth": 0.45,
        "xtick.major.width": 0.4,
        "ytick.major.width": 0.4,
        "xtick.major.size": 2.2,
        "ytick.major.size": 2.2,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.transparent": False,
    }
)


# =============================================================================
# 4. 文件名解析与公开参与者编号
# =============================================================================

FILENAME_PATTERN = re.compile(
    r"(?P<date>\d{4})_"
    r"(?P<participant>BP\d+)_"
    r"maze_"
    r"No(?P<round>\d+)_"
    r"(?P<condition>helmet|cane)_"
    r"\d+\.csv$",
    flags=re.IGNORECASE,
)


def raw_to_final_participant(raw_participant):
    """公开数据中的参与者编号已经统一为 BP1-BP10。"""
    return str(raw_participant)


def participant_number(participant):
    return int(str(participant).replace("BP", ""))


def parse_csv_filename(filename):
    match = FILENAME_PATTERN.search(Path(filename).name)
    if match is None:
        raise ValueError(f"无法解析CSV文件名：{filename}")

    info = match.groupdict()
    info["round"] = int(info["round"])
    info["condition"] = info["condition"].lower()
    info["final_participant"] = raw_to_final_participant(
        info["participant"]
    )
    return info


# =============================================================================
# 5. 读取恢复的起止时间
# =============================================================================

def load_breakpoints(excel_path):
    excel_path = Path(excel_path)
    if not excel_path.exists():
        raise FileNotFoundError(
            f"找不到起止时间Excel：{excel_path.resolve()}"
        )

    try:
        table = pd.read_excel(
            excel_path,
            sheet_name="All Breakpoints",
            header=3,
        )
    except ValueError:
        table = pd.read_excel(
            excel_path,
            sheet_name=0,
            header=3,
        )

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

    table = table.dropna(
        subset=["Raw CSV filename"]
    ).copy()

    result = {}
    for _, row in table.iterrows():
        filename = Path(
            str(row["Raw CSV filename"])
        ).name
        result[filename] = {
            "start_time": float(row["Start time (s)"]),
            "end_time": float(row["End time (s)"]),
        }

    return result


# =============================================================================
# 6. 读取、插值并按固定时间截取CSV
# =============================================================================

def read_and_interpolate_csv(csv_path):
    data = pd.read_csv(
        csv_path,
        skiprows=6,
    )
    data.columns = [
        str(column).strip()
        for column in data.columns
    ]

    data_columns = [
        column
        for column in data.columns
        if column not in ["Frame", "Time"]
    ]

    complete_mask = data[
        data_columns
    ].notna().all(axis=1)

    if not complete_mask.any():
        raise ValueError(
            f"CSV中没有完整数据帧：{csv_path.name}"
        )

    first_valid_index = complete_mask.idxmax()
    data = data.loc[
        first_valid_index:
    ].reset_index(drop=True)

    data[data_columns] = data[
        data_columns
    ].interpolate(
        method="linear",
        limit_direction="forward",
    )
    data[data_columns] = (
        data[data_columns]
        .ffill()
        .bfill()
    )

    return data


def crop_trajectory(
    csv_path,
    start_time,
    end_time,
):
    data = read_and_interpolate_csv(
        csv_path
    )

    time = pd.to_numeric(
        data["Time"],
        errors="coerce",
    ).to_numpy(float)

    if "X.1" in data.columns:
        x_column = "X.1"
        y_column = "Y.1"
    elif "X.2" in data.columns:
        x_column = "X.2"
        y_column = "Y.2"
    else:
        raise KeyError(
            f"{csv_path.name} 中找不到位置列"
        )

    x = pd.to_numeric(
        data[x_column],
        errors="coerce",
    ).to_numpy(float) / 1000.0

    y = pd.to_numeric(
        data[y_column],
        errors="coerce",
    ).to_numpy(float) / 1000.0

    start_index = int(
        np.argmin(
            np.abs(time - start_time)
        )
    )
    end_index = int(
        np.argmin(
            np.abs(time - end_time)
        )
    ) + 1

    start_index = max(
        0,
        min(start_index, len(time) - 1),
    )
    end_index = max(
        start_index + 1,
        min(end_index, len(time)),
    )

    return {
        "time": time[
            start_index:end_index
        ],
        "x": x[
            start_index:end_index
        ],
        "y": y[
            start_index:end_index
        ],
        "start_index": start_index,
        "end_index_exclusive": end_index,
        "actual_start_time": float(
            time[start_index]
        ),
        "actual_end_time": float(
            time[end_index - 1]
        ),
    }


# =============================================================================
# 7. 加载20组轨迹
# =============================================================================

def load_all_trajectories(
    csv_folder,
    breakpoint_excel,
):
    csv_folder = Path(csv_folder)
    if not csv_folder.exists():
        raise FileNotFoundError(
            f"找不到CSV文件夹："
            f"{csv_folder.resolve()}"
        )

    breakpoints = load_breakpoints(
        breakpoint_excel
    )
    trajectories = {}

    csv_files = sorted(
        csv_folder.glob("*.csv")
    )
    if not csv_files:
        raise FileNotFoundError(
            f"CSV文件夹中没有CSV："
            f"{csv_folder.resolve()}"
        )

    for csv_path in csv_files:
        filename = csv_path.name
        if filename not in breakpoints:
            print(
                f"警告：Excel中没有 "
                f"{filename} 的起止时间，跳过。"
            )
            continue

        info = parse_csv_filename(
            filename
        )
        point = breakpoints[filename]

        trajectory = crop_trajectory(
            csv_path,
            point["start_time"],
            point["end_time"],
        )
        trajectory.update(info)
        trajectory["filename"] = filename

        key = (
            info["final_participant"],
            info["condition"],
        )
        trajectories[key] = trajectory

    return trajectories


# =============================================================================
# 8. 绘图
# =============================================================================

def draw_one_trajectory(
    ax,
    trajectory,
    color,
    linewidth,
):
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

    if len(x) == 0:
        return

    # 起点：对应轨迹颜色的空心圆
    ax.scatter(
        x[0],
        y[0],
        s=START_MARKER_SIZE,
        marker="o",
        facecolor="white",
        edgecolor=color,
        linewidth=0.55,
        zorder=4,
    )

    # 终点：对应轨迹颜色的空心方块
    ax.scatter(
        x[-1],
        y[-1],
        s=END_MARKER_SIZE,
        marker="s",
        facecolor="white",
        edgecolor=color,
        linewidth=0.55,
        zorder=4,
    )


def style_axis(
    ax,
    participant,
    column_index,
):
    ax.set_title(
        participant,
        fontsize=7,
        pad=1.5,
    )

    ax.set_xlim(SHARED_X_LIMITS)
    ax.set_ylim(SHARED_Y_LIMITS)
    ax.set_xticks(SHARED_X_TICKS)
    ax.set_yticks(SHARED_Y_TICKS)

    # 保证X和Y每1 m在页面上的长度相同。
    ax.set_aspect(
        "equal",
        adjustable="box",
    )

    ax.tick_params(
        axis="both",
        labelsize=5,
        pad=1.2,
    )

    # 每一行最左侧小图显示刻度数字；
    # 其余小图保留刻度线但隐藏数字。
    show_numbers = column_index == 0
    ax.tick_params(
        axis="x",
        labelbottom=show_numbers,
    )
    ax.tick_params(
        axis="y",
        labelleft=show_numbers,
    )

    ax.grid(
        True,
        color="#BDBDBD",
        linewidth=0.28,
        alpha=0.42,
    )

    for spine in ax.spines.values():
        spine.set_linewidth(0.42)
        spine.set_color("#555555")

    if column_index == 0:
        ax.set_xlabel(
            "X (m)",
            fontsize=5.5,
            labelpad=1.2,
        )
        ax.set_ylabel(
            "Y (m)",
            fontsize=5.5,
            labelpad=1.5,
        )


def create_pdf(
    trajectories,
    output_pdf,
):
    participants = [
        f"BP{i}" for i in range(1, 11)
    ]

    figure = plt.figure(
        figsize=PAGE_SIZE,
        facecolor="white",
    )

    grid = figure.add_gridspec(
        nrows=2,
        ncols=5,
        left=PANEL_LEFT,
        right=PANEL_RIGHT,
        top=PANEL_TOP,
        bottom=PANEL_BOTTOM,
        wspace=WSPACE,
        hspace=HSPACE,
    )

    for index, participant in enumerate(
        participants
    ):
        row_index = index // 5
        column_index = index % 5
        ax = figure.add_subplot(
            grid[row_index, column_index]
        )

        helmet = trajectories.get(
            (participant, "helmet")
        )
        cane = trajectories.get(
            (participant, "cane")
        )

        if helmet is not None:
            draw_one_trajectory(
                ax,
                helmet,
                HELMET_COLOR,
                HELMET_LINEWIDTH,
            )

        if cane is not None:
            draw_one_trajectory(
                ax,
                cane,
                CANE_COLOR,
                CANE_LINEWIDTH,
            )

        if helmet is None and cane is None:
            ax.text(
                0.5,
                0.5,
                "No data",
                transform=ax.transAxes,
                ha="center",
                va="center",
                fontsize=6,
                color="#777777",
            )

        style_axis(
            ax,
            participant,
            column_index,
        )

    legend_handles = [
        Line2D(
            [0], [0],
            color=HELMET_COLOR,
            linewidth=1.2,
            label="Helmet",
        ),
        Line2D(
            [0], [0],
            color=CANE_COLOR,
            linewidth=1.2,
            label="Cane",
        ),
        Line2D(
            [0], [0],
            color="#555555",
            marker="o",
            markerfacecolor="white",
            markersize=3.4,
            linewidth=0,
            label="Start",
        ),
        Line2D(
            [0], [0],
            color="#555555",
            marker="s",
            markerfacecolor="white",
            markersize=3.2,
            linewidth=0,
            label="End",
        ),
    ]

    figure.text(
        PANEL_LEFT,
        0.965,
        "Maze navigation",
        ha="left",
        va="center",
        fontsize=8.5,
        fontweight="bold",
    )

    figure.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.57, 0.977),
        ncol=4,
        frameon=False,
        fontsize=6.5,
        handlelength=1.8,
        columnspacing=1.5,
    )

    output_pdf = Path(output_pdf)
    output_pdf.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with PdfPages(output_pdf) as pdf:
        pdf.savefig(
            figure,
            facecolor="white",
            edgecolor="none",
        )

    plt.close(figure)
    print(
        f"PDF已保存："
        f"{output_pdf.resolve()}"
    )


# =============================================================================
# 9. 导出用于绘图的全部数据
# =============================================================================

def export_plot_data_to_excel(
    trajectories,
    output_excel,
):
    """
    Excel中的参与者编号统一为BP1-BP10。
    原始CSV文件名使用相同的公开BP编号。
    """
    participants = [
        f"BP{i}" for i in range(1, 11)
    ]
    conditions = [
        "helmet",
        "cane",
    ]

    breakpoint_rows = []
    point_tables = []

    for participant in participants:
        for condition in conditions:
            item = trajectories.get(
                (participant, condition)
            )
            if item is None:
                continue

            condition_label = (
                "Helmet"
                if condition == "helmet"
                else "Cane"
            )
            number_of_points = len(
                item["time"]
            )

            breakpoint_rows.append(
                {
                    "participant": participant,
                    "condition": condition_label,
                    "raw_csv_filename": item[
                        "filename"
                    ],
                    "start_time_s": item[
                        "actual_start_time"
                    ],
                    "end_time_s": item[
                        "actual_end_time"
                    ],
                    "duration_s": (
                        item["actual_end_time"]
                        - item["actual_start_time"]
                    ),
                    "start_index_0based": item[
                        "start_index"
                    ],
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

            point_tables.append(
                pd.DataFrame(
                    {
                        "participant": participant,
                        "condition": condition_label,
                        "raw_csv_filename": item[
                            "filename"
                        ],
                        "sample_in_trial": sample_number,
                        "processed_index_0based": (
                            processed_index
                        ),
                        "time_s": item["time"],
                        "x_m": item["x"],
                        "y_m": item["y"],
                        "point_role": point_role,
                    }
                )
            )

    breakpoint_table = pd.DataFrame(
        breakpoint_rows
    )
    plot_data = pd.concat(
        point_tables,
        ignore_index=True,
    )

    readme_table = pd.DataFrame(
        {
            "Item": [
                "Dataset",
                "Purpose",
                "Layout",
                "Participants",
                "Conditions",
                "Number of trajectories",
                "Total plotted data points",
                "Position units",
                "Time units",
                "Participant relabeling",
                "X-axis range",
                "Y-axis range",
            ],
            "Description": [
                "Maze navigation plotted data",
                (
                    "All effective trajectory "
                    "samples used to create the PDF"
                ),
                "2 rows x 5 columns",
                "BP1-BP10",
                "Helmet and Cane",
                len(breakpoint_table),
                len(plot_data),
                "metres (m)",
                (
                    "seconds (s), original "
                    "motion-capture time axis"
                ),
                (
                    "Participant IDs and source CSV filenames use "
                    "the public BP1-BP10 labels"
                ),
                "-2.5 to 2.0 m",
                "-3.5 to 3.0 m",
            ],
        }
    )

    output_excel = Path(
        output_excel
    )
    output_excel.parent.mkdir(
        parents=True,
        exist_ok=True,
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
        plot_data.to_excel(
            writer,
            sheet_name="Plot_Data",
            index=False,
        )

        workbook = writer.book
        for worksheet in workbook.worksheets:
            worksheet.freeze_panes = "A2"
            worksheet.auto_filter.ref = (
                worksheet.dimensions
            )

            for cell in worksheet[1]:
                cell.font = cell.font.copy(
                    bold=True,
                    color="FFFFFF",
                )
                cell.fill = cell.fill.copy(
                    fill_type="solid",
                    fgColor="4472C4",
                )
                cell.alignment = (
                    cell.alignment.copy(
                        horizontal="center",
                        vertical="center",
                    )
                )

        workbook[
            "README"
        ].column_dimensions["A"].width = 30
        workbook[
            "README"
        ].column_dimensions["B"].width = 75

        breakpoint_sheet = workbook[
            "Breakpoints"
        ]
        breakpoint_widths = {
            "A": 13,
            "B": 12,
            "C": 42,
            "D": 16,
            "E": 16,
            "F": 16,
            "G": 22,
            "H": 22,
            "I": 14,
        }
        for column, width in (
            breakpoint_widths.items()
        ):
            breakpoint_sheet.column_dimensions[
                column
            ].width = width

        plot_sheet = workbook[
            "Plot_Data"
        ]
        plot_widths = {
            "A": 13,
            "B": 12,
            "C": 42,
            "D": 17,
            "E": 24,
            "F": 15,
            "G": 15,
            "H": 15,
            "I": 14,
        }
        for column, width in (
            plot_widths.items()
        ):
            plot_sheet.column_dimensions[
                column
            ].width = width

        for row in plot_sheet.iter_rows(
            min_row=2,
            min_col=6,
            max_col=8,
        ):
            for cell in row:
                cell.number_format = "0.000000"

    print(
        f"绘图数据Excel已保存："
        f"{output_excel.resolve()}"
    )
    print(
        f"Excel包含"
        f"{len(breakpoint_table)}条轨迹，"
        f"共{len(plot_data)}个绘图点。"
    )


# =============================================================================
# 10. 主程序
# =============================================================================

def main():
    trajectories = load_all_trajectories(
        CSV_FOLDER,
        BREAKPOINT_EXCEL,
    )

    expected_keys = {
        (
            f"BP{i}",
            condition,
        )
        for i in range(1, 11)
        for condition in [
            "helmet",
            "cane",
        ]
    }

    missing_keys = sorted(
        expected_keys - set(trajectories),
        key=lambda item: (
            participant_number(item[0]),
            item[1],
        ),
    )

    if missing_keys:
        print(
            "警告：以下实验缺少数据："
        )
        for key in missing_keys:
            print(f"  {key}")
    else:
        print(
            "20组迷宫数据及固定起止时间"
            "均已成功读取。"
        )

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
