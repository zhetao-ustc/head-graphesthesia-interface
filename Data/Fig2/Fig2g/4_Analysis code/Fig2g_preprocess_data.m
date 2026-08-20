clear
clc
close all
format long g

%% =========================================================
%% Individual Processing Program
%% 功能：
%% 1. 手动截断有效数据
%% 2. 自动寻找反向点
%% 3. 固定：
%%      起始点 -> 0 mm
%%      跳变点 -> 3.2 mm
%%      结束点 -> 0 mm
%% 4. 前后半段等点数重采样
%% 5. 保存到 result 文件夹
%% =========================================================

%% ================== 读取数据 ==================
file_name = '0630TEST1-104-6400-640.txt';

data = importdata(file_name);

%% =========================================================
%% 提取文件名
%% =========================================================
[~,base_name,~] = fileparts(file_name);

%% =========================================================
%% 提取实验条件（100 101 102 103）
%% =========================================================
token = regexp(base_name,...
               'TEST\d+-(\d+)-6400-640',...
               'tokens');

condition_id = token{1}{1};

fprintf('Condition = %s\n',condition_id);

%% ================== 力数据 ==================
time_y  = data(:,1);

force_y = 10*(data(:,2)-data(1,2))/10000;

%% ================== 参数 ==================
single_disp = 3.2;

interp_num = 2001;   % 必须奇数

smooth_win = 21;

%% ================== 平滑 ==================
force_smooth = smoothdata(force_y,...
                          'sgolay',...
                          smooth_win);

%% =========================================================
%% 1. 显示原始数据
%% =========================================================
figure('Color','w','Position',[100 100 1400 700]);

plot(time_y,...
     force_smooth,...
     'LineWidth',1.5);

xlabel('Time');
ylabel('Force (N)');

title('Click START point and END point');

grid on
box on

set(gca,...
    'FontSize',14,...
    'LineWidth',1.2);

%% =========================================================
%% 2. 手动选择有效区间
%% =========================================================
[x_click,~] = ginput(2);

x_click = sort(x_click);

start_time = x_click(1);
end_time   = x_click(2);

%% ================== 找对应索引 ==================
[~,start_idx] = min(abs(time_y - start_time));
[~,end_idx]   = min(abs(time_y - end_time));

%% =========================================================
%% 3. 删除无效数据
%% =========================================================
time_valid  = time_y(start_idx:end_idx);

force_valid = force_y(start_idx:end_idx);

fprintf('\n');
fprintf('有效点数 = %d\n',length(time_valid));

%% ================== 平滑 ==================
force_smooth = smoothdata(force_valid,...
                          'sgolay',...
                          smooth_win);

%% ================== 导数 ==================
dt = mean(diff(time_valid));

dF = gradient(force_smooth,dt);

N = length(time_valid);

%% =========================================================
%% 4. 自动寻找反向点
%% =========================================================
search_start = round(N*0.35);
search_end   = round(N*0.65);

score = zeros(size(time_valid));

for i = search_start:search_end

    if i < 20 || i > N-20
        continue;
    end

    left_mean  = mean(dF(i-10:i-1));

    right_mean = mean(dF(i+1:i+10));

    slope_diff = abs(left_mean-right_mean);

    local_peak = abs(dF(i));

    score(i) = slope_diff + 0.3*local_peak;

end

[~,reverse_idx] = max(score);

fprintf('检测到反向点 index = %d\n',reverse_idx);

%% =========================================================
%% 5. 固定点数重采样
%% =========================================================
% 起始点 -> 0 mm
% 跳变点 -> 3.2 mm
% 结束点 -> 0 mm

mid_idx = (interp_num + 1)/2;

%% =========================================================
%% 前半段：
%% 起始点 -> 跳变点
%% =========================================================
forward_idx = round(...
    linspace(1,...
             reverse_idx,...
             mid_idx));

force_forward = force_valid(forward_idx)';

disp_forward = linspace(0,...
                        single_disp,...
                        mid_idx);

%% =========================================================
%% 后半段：
%% 跳变点 -> 结束点
%% =========================================================
backward_idx = round(...
    linspace(reverse_idx,...
             N,...
             mid_idx));

force_backward = force_valid(backward_idx)';

disp_backward = linspace(single_disp,...
                         0,...
                         mid_idx);

%% =========================================================
%% 合并（去掉重复跳变点）
%% =========================================================
disp_final = [disp_forward ...
              disp_backward(2:end)];

force_final = [force_forward ...
               force_backward(2:end)];

%% =========================================================
%% 新的跳变点索引
%% =========================================================
reverse_idx_new = mid_idx;

%% =========================================================
%% 6. 绘制最终回滞曲线
%% =========================================================
figure('Color','w');

plot(disp_final,...
     force_final,...
     'LineWidth',2);

hold on

plot(disp_final(reverse_idx_new),...
     force_final(reverse_idx_new),...
     'ro',...
     'MarkerSize',10,...
     'LineWidth',2);

xlabel('Displacement (mm)');
ylabel('Force (N)');

title(base_name);

grid on
box on

set(gca,...
    'FontSize',14,...
    'LineWidth',1.2);

xlim([-0.1 3.3]);

%% =========================================================
%% 7. 创建 result 文件夹
%% =========================================================
if ~exist('result','dir')

    mkdir('result');

end

%% =========================================================
%% 8. 保存数据
%% =========================================================

% 强制列向量
processed_data = [disp_final(:) force_final(:)];

save_name = fullfile(...
    'result',...
    [base_name '_processed.csv']);

writematrix(processed_data,...
            save_name);

fprintf('\n');
fprintf('Saved:\n');
fprintf('%s\n',save_name);

%% =========================================================
%% 9. 提取关键参数（改进：人工辅助 + 局部搜索）
%% =========================================================

% ================== 分段 ==================
force_forward_part  = force_final(1:reverse_idx_new);
force_backward_part = force_final(reverse_idx_new:end);

disp_forward_part   = disp_final(1:reverse_idx_new);
disp_backward_part  = disp_final(reverse_idx_new:end);

%% =========================================================
%% 1. 前半段最小值（保持不变）
%% =========================================================
[forward_min_force, idx1] = min(force_forward_part);
forward_min_disp = disp_forward_part(idx1);

%% =========================================================
%% 2. 用户点击：后半段“最小值附近”
%% =========================================================
figure;
plot(disp_backward_part, force_backward_part,'LineWidth',1.5);
grid on
title('Click near BACKWARD minimum (for refinement)');
xlabel('Disp'); ylabel('Force');

[x_click,~] = ginput(1);

% 找最近点
[~,center_idx] = min(abs(disp_backward_part - x_click));

%% =========================================================
%% 3. 局部窗口内精确找最小值
%% =========================================================
window = 30;   % 可调（越大越平滑）

i1 = max(1, center_idx - window);
i2 = min(length(force_backward_part), center_idx + window);

local_force = force_backward_part(i1:i2);
local_disp  = disp_backward_part(i1:i2);

[backward_min_force, idx2_local] = min(local_force);

idx2 = i1 + idx2_local - 1;
backward_min_disp = local_disp(idx2_local);

%% =========================================================
%% 4. 后半段最大值（仍在后半段）
%% =========================================================
[backward_max_force, idx3] = max(force_backward_part);
backward_max_disp = disp_backward_part(idx3);

%% =========================================================
%% 输出
%% =========================================================
fprintf('\n========== Key Parameters ==========\n');

fprintf('Forward Min Force  = %.6f N\n', forward_min_force);
fprintf('Backward Min Force = %.6f N\n', backward_min_force);
fprintf('Backward Max Force = %.6f N\n', backward_max_force);

%% =========================================================
%% 保存
%% =========================================================
key_parameters = [
    forward_min_disp    forward_min_force
    backward_min_disp   backward_min_force
    backward_max_disp   backward_max_force
];

parameter_name = fullfile(...
    'result',...
    [base_name '_key_parameters.txt']);

writematrix(key_parameters,...
            parameter_name,...
            'Delimiter','tab');

fprintf('\nKey parameters saved:\n%s\n', parameter_name);