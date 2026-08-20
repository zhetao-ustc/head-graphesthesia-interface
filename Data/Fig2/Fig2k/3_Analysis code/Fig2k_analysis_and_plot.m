clc;
clear;
close all;

%% ============================================================
%  Single-contact response: 10-cycle Hall main plot + one-cycle inset
%
%  Main figure:
%  - 10 cycles of Hall voltage only
%  - Target + Actual
%
%  Inset:
%  - Automatically selects one cycle whose mean delay is closest to 0.4 s
%  - Top: Hall voltage
%  - Bottom: Driving voltage
%  - Inset x-axis uses the SAME time reference as the main plot
%
%  Time reference:
%  - Main plot time = raw time - plot_t0
%  - Inset time     = raw time - plot_t0
%  - Therefore, the inset x-axis matches the selected cycle location
%    in the main plot.
%% ============================================================

%% ===================== User settings ========================

% MATLAB code and raw TXT are placed in the same folder
scriptDir = fileparts(mfilename('fullpath'));
if isempty(scriptDir)
    scriptDir = pwd;
end

rawFiles = dir(fullfile(scriptDir, 'Fig2k_raw_data_single_contact.txt'));

if isempty(rawFiles)
    error('No single_contact*.txt raw-data file was found in the script folder.');
elseif numel(rawFiles) > 1
    error('More than one single_contact*.txt file was found. Keep only the raw-data file used for Fig. 2k in this folder.');
end

fileName = rawFiles(1).name;
filePath = scriptDir;
txtFile = fullfile(filePath, fileName);

fprintf('Raw data file: %s\n', txtFile);

% ---------------- 主图绘制周期 ----------------
plotCycleStart = 4;
plotCycleEnd   = 13;

% ---------------- 子图选择目标延迟 ----------------
targetInsetDelay = 0.40;   % s

% ---------------- 电压显示 ----------------
stateVoltage = 3.3;
driveVoltage = 8.4;

% ---------------- 主图边界留白 ----------------
preMarginMain  = 0.45;
postMarginMain = 0.45;

% ---------------- 子图单周期留白 ----------------
preMarginInset  = 0.18;
postMarginInset = 0.18;

% ---------------- 线宽 ----------------
lwTargetMain = 0.75;
lwActualMain = 1.00;

lwTargetInset = 0.85;
lwActualInset = 1.00;
lwSMAInset    = 0.85;

% ---------------- 字体大小 ----------------
fontAxisMain  = 10;
fontLabelMain = 12;

fontAxisInset  = 8;
fontLabelInset = 9;
fontDelayInset = 8;

% ---------------- 图片大小 ----------------
figW = 18;      % cm
figH = 12.8;    % cm

% ---------------- 输出文件名前缀 ----------------
outPrefix = fullfile(filePath, erase(fileName, ".txt"));

%% ===================== Read file ============================

lines = readlines(txtFile);
lines = strip(lines);

contactPosition = readHeaderNumber(lines, "# contact_position", 5);

idxCmd  = find(lines == "[COMMAND_LOG]", 1);
idxSens = find(lines == "[SENSOR_LOG]", 1);

if isempty(idxCmd) || isempty(idxSens)
    error('Cannot find [COMMAND_LOG] or [SENSOR_LOG].');
end

%% ===================== Parse COMMAND_LOG ====================

cmdLines = lines(idxCmd+2 : idxSens-1);
cmdLines = cmdLines(strlength(cmdLines) > 0);

cmd_index = [];
t_send = [];
t_write_done = [];
cycle_id = [];
phase = strings(0,1);
row_id = [];
col_id = [];
position_id = [];
code = [];

for i = 1:numel(cmdLines)
    parts = split(cmdLines(i), sprintf('\t'));

    if numel(parts) < 10
        continue;
    end

    cmd_index(end+1,1)    = str2double(parts(1));
    t_send(end+1,1)       = str2double(parts(2));
    t_write_done(end+1,1) = str2double(parts(3));
    cycle_id(end+1,1)     = str2double(parts(5));
    phase(end+1,1)        = string(parts(6));
    row_id(end+1,1)       = str2double(parts(7));
    col_id(end+1,1)       = str2double(parts(8));
    position_id(end+1,1)  = str2double(parts(9));
    code(end+1,1)         = str2double(parts(10));
end

cmd = table(cmd_index, t_send, t_write_done, cycle_id, phase, ...
            row_id, col_id, position_id, code);

if isempty(cmd)
    error('COMMAND_LOG was not parsed correctly.');
end

%% ===================== Parse SENSOR_LOG =====================

sensorLines = lines(idxSens+2 : end);
sensorLines = sensorLines(strlength(sensorLines) > 0);

sensor_index = [];
t_sensor = [];
byte_count = [];
feedback_state = [];

for i = 1:numel(sensorLines)
    parts = split(sensorLines(i), sprintf('\t'));

    if numel(parts) < 6
        continue;
    end

    nums = sscanf(char(parts(6)), '%f');

    if numel(nums) < contactPosition
        continue;
    end

    sensor_index(end+1,1)   = str2double(parts(1));
    t_sensor(end+1,1)       = str2double(parts(2));
    byte_count(end+1,1)     = str2double(parts(5));
    feedback_state(end+1,1) = nums(contactPosition);
end

sensor = table(sensor_index, t_sensor, byte_count, feedback_state);

% 只保留 0/1 状态
sensor = sensor(ismember(sensor.feedback_state, [0 1]), :);

if isempty(sensor)
    error('SENSOR_LOG was not parsed correctly.');
end

%% ===================== Check selected cycles =================

allCycles = unique(cmd.cycle_id);

if ~ismember(plotCycleStart, allCycles) || ~ismember(plotCycleEnd, allCycles)
    error('Selected cycle range [%d, %d] is not available in the file.', ...
          plotCycleStart, plotCycleEnd);
end

if plotCycleEnd < plotCycleStart
    error('plotCycleEnd must be >= plotCycleStart.');
end

useCycles = (plotCycleStart:plotCycleEnd).';

requiredPhases = ["cycle_activate","stop_after_activate","cycle_reset","stop_after_reset"];

for c = useCycles(:).'
    ph = unique(cmd.phase(cmd.cycle_id == c));
    if ~all(ismember(requiredPhases, ph))
        error('Cycle %d is not complete.', c);
    end
end

%% ===================== Delay analysis =======================

delayRows = [];

for c = useCycles(:).'

    idxAct       = find(cmd.cycle_id == c & cmd.phase == "cycle_activate", 1, 'first');
    idxStopAct   = find(cmd.cycle_id == c & cmd.phase == "stop_after_activate", 1, 'first');
    idxReset     = find(cmd.cycle_id == c & cmd.phase == "cycle_reset", 1, 'first');
    idxStopReset = find(cmd.cycle_id == c & cmd.phase == "stop_after_reset", 1, 'first');

    tAct       = cmd.t_send(idxAct);
    tStopAct   = cmd.t_send(idxStopAct);
    tReset     = cmd.t_send(idxReset);
    tStopReset = cmd.t_send(idxStopReset);

    % ---------- Activate delay ----------
    idxBeforeAct = find(sensor.t_sensor < tAct, 1, 'last');
    if isempty(idxBeforeAct)
        prevStateAct = NaN;
    else
        prevStateAct = sensor.feedback_state(idxBeforeAct);
    end

    idxActHit = find(sensor.t_sensor >= tAct & sensor.t_sensor < tReset & ...
                     sensor.feedback_state == 1, 1, 'first');

    if isempty(idxActHit) || (~isnan(prevStateAct) && prevStateAct == 1)
        delayAct = NaN;
        tActHit = NaN;
    else
        tActHit = sensor.t_sensor(idxActHit);
        delayAct = tActHit - tAct;
    end

    % ---------- Reset delay ----------
    idxNextAct = find(cmd.cycle_id == c+1 & cmd.phase == "cycle_activate", 1, 'first');
    if isempty(idxNextAct)
        tNextAct = inf;
    else
        tNextAct = cmd.t_send(idxNextAct);
    end

    idxBeforeRes = find(sensor.t_sensor < tReset, 1, 'last');
    if isempty(idxBeforeRes)
        prevStateRes = NaN;
    else
        prevStateRes = sensor.feedback_state(idxBeforeRes);
    end

    idxResHit = find(sensor.t_sensor >= tReset & sensor.t_sensor < tNextAct & ...
                     sensor.feedback_state == 0, 1, 'first');

    if isempty(idxResHit) || (~isnan(prevStateRes) && prevStateRes == 0)
        delayRes = NaN;
        tResHit = NaN;
    else
        tResHit = sensor.t_sensor(idxResHit);
        delayRes = tResHit - tReset;
    end

    cycleMean = mean([delayAct, delayRes], 'omitnan');

    delayRows = [delayRows; ...
        c, delayAct, delayRes, cycleMean, ...
        tAct, tActHit, tStopAct, ...
        tReset, tResHit, tStopReset]; %#ok<AGROW>
end

delayTable = array2table(delayRows, ...
    'VariableNames', {'Cycle', ...
                      'ActivateDelay_s', 'ResetDelay_s', 'CycleMeanDelay_s', ...
                      'ActivateCmdTime_s', 'ActivateHitTime_s', 'StopActTime_s', ...
                      'ResetCmdTime_s', 'ResetHitTime_s', 'StopResetTime_s'});

validAct = delayTable.ActivateDelay_s(~isnan(delayTable.ActivateDelay_s));
validRes = delayTable.ResetDelay_s(~isnan(delayTable.ResetDelay_s));
validAll = [validAct; validRes];
validCycleMean = delayTable.CycleMeanDelay_s(~isnan(delayTable.CycleMeanDelay_s));

meanAct = mean(validAct);
stdAct  = std(validAct);

meanRes = mean(validRes);
stdRes  = std(validRes);

meanAll = mean(validAll);
stdAll  = std(validAll);

meanCycle = mean(validCycleMean);
stdCycle  = std(validCycleMean);

%% ===================== Select inset cycle ====================
% 选择周期平均延迟最接近 0.4 s 的单周期

validInset = delayTable(~isnan(delayTable.CycleMeanDelay_s), :);

if isempty(validInset)
    error('No valid cycle can be used for inset.');
end

[~, idxBestInset] = min(abs(validInset.CycleMeanDelay_s - targetInsetDelay));
bestInsetRow = validInset(idxBestInset, :);
insetCycle = bestInsetRow.Cycle;

fprintf('\n===== Selected inset cycle =====\n');
fprintf('Inset cycle = %d\n', insetCycle);
fprintf('Activate delay = %.3f s\n', bestInsetRow.ActivateDelay_s);
fprintf('Reset delay    = %.3f s\n', bestInsetRow.ResetDelay_s);
fprintf('Cycle mean     = %.3f s\n', bestInsetRow.CycleMeanDelay_s);

%% ===================== Determine main plot window ============

idxStartCmd = find(cmd.cycle_id == plotCycleStart & cmd.phase == "cycle_activate", 1, 'first');
firstTargetTime = cmd.t_send(idxStartCmd);

plot_t0 = max(0, firstTargetTime - preMarginMain);

idxLastReset = find(cmd.cycle_id == plotCycleEnd & cmd.phase == "cycle_reset", 1, 'first');
lastResetTime = cmd.t_send(idxLastReset);

idxEndSensor = find(sensor.t_sensor >= lastResetTime & sensor.feedback_state == 0, ...
                    1, 'first');

if isempty(idxEndSensor)
    idxStopReset = find(cmd.cycle_id == plotCycleEnd & cmd.phase == "stop_after_reset", 1, 'first');
    plot_t1 = cmd.t_send(idxStopReset) + postMarginMain;
else
    plot_t1 = sensor.t_sensor(idxEndSensor) + postMarginMain;
end

plotDuration = plot_t1 - plot_t0;

%% ===================== Events for curves =====================

isActivate = cmd.phase == "cycle_activate";
isReset    = cmd.phase == "cycle_reset";

target_event_t = [cmd.t_send(isActivate); cmd.t_send(isReset)];
target_event_y = [ones(sum(isActivate),1); zeros(sum(isReset),1)];

[target_event_t, order] = sort(target_event_t);
target_event_y = target_event_y(order);

sensor_t_all = sensor.t_sensor;
sensor_y_all = sensor.feedback_state;

changeMask = [true; diff(sensor_y_all) ~= 0];
sensor_event_t = sensor_t_all(changeMask);
sensor_event_y = sensor_y_all(changeMask);

%% ===================== Main Hall curves ======================

idxBeforeTarget = find(target_event_t < plot_t0, 1, 'last');

if isempty(idxBeforeTarget)
    targetInitialMain = 0;
else
    targetInitialMain = target_event_y(idxBeforeTarget);
end

[target_x_main, target_y_main] = makeStepCurve(target_event_t, target_event_y, ...
                                               plot_t0, plot_t1, targetInitialMain);

target_x_main = target_x_main - plot_t0;
target_y_main = target_y_main * stateVoltage;

idxBeforeActual = find(sensor_t_all < plot_t0, 1, 'last');

if isempty(idxBeforeActual)
    idxAfterActual = find(sensor_t_all >= plot_t0, 1, 'first');
    if isempty(idxAfterActual)
        actualInitialMain = 0;
    else
        actualInitialMain = sensor_y_all(idxAfterActual);
    end
else
    actualInitialMain = sensor_y_all(idxBeforeActual);
end

[actual_x_main, actual_y_main] = makeStepCurve(sensor_event_t, sensor_event_y, ...
                                               plot_t0, plot_t1, actualInitialMain);

actual_x_main = actual_x_main - plot_t0;
actual_y_main = actual_y_main * stateVoltage;

%% ===================== Inset single-cycle window =============
% 注意：子图的 X 轴仍然使用主图时间轴 raw time - plot_t0

tActInset       = bestInsetRow.ActivateCmdTime_s;
tActHitInset    = bestInsetRow.ActivateHitTime_s;
tStopActInset   = bestInsetRow.StopActTime_s;
tResetInset     = bestInsetRow.ResetCmdTime_s;
tResHitInset    = bestInsetRow.ResetHitTime_s;
tStopResetInset = bestInsetRow.StopResetTime_s;

inset_t0 = max(plot_t0, tActInset - preMarginInset);

if isnan(tResHitInset)
    inset_t1 = tStopResetInset + postMarginInset;
else
    inset_t1 = max(tResHitInset, tStopResetInset) + postMarginInset;
end

% 子图在主图坐标中的 X 范围
insetX0 = inset_t0 - plot_t0;
insetX1 = inset_t1 - plot_t0;

%% ===================== Inset Hall curves =====================

idxBeforeTargetInset = find(target_event_t < inset_t0, 1, 'last');

if isempty(idxBeforeTargetInset)
    targetInitialInset = 0;
else
    targetInitialInset = target_event_y(idxBeforeTargetInset);
end

[target_x_inset, target_y_inset] = makeStepCurve(target_event_t, target_event_y, ...
                                                 inset_t0, inset_t1, targetInitialInset);

target_x_inset = target_x_inset - plot_t0;
target_y_inset = target_y_inset * stateVoltage;

idxBeforeActualInset = find(sensor_t_all < inset_t0, 1, 'last');

if isempty(idxBeforeActualInset)
    idxAfterActualInset = find(sensor_t_all >= inset_t0, 1, 'first');
    if isempty(idxAfterActualInset)
        actualInitialInset = 0;
    else
        actualInitialInset = sensor_y_all(idxAfterActualInset);
    end
else
    actualInitialInset = sensor_y_all(idxBeforeActualInset);
end

[actual_x_inset, actual_y_inset] = makeStepCurve(sensor_event_t, sensor_event_y, ...
                                                 inset_t0, inset_t1, actualInitialInset);

actual_x_inset = actual_x_inset - plot_t0;
actual_y_inset = actual_y_inset * stateVoltage;

%% ===================== Inset driving curves ==================

sma2_event_t_inset = [tActInset; tStopActInset];
sma2_event_y_inset = [1; 0];

sma1_event_t_inset = [tResetInset; tStopResetInset];
sma1_event_y_inset = [1; 0];

[sma1_x_inset, sma1_y_inset] = makeStepCurve(sma1_event_t_inset, sma1_event_y_inset, ...
                                             inset_t0, inset_t1, 0);

[sma2_x_inset, sma2_y_inset] = makeStepCurve(sma2_event_t_inset, sma2_event_y_inset, ...
                                             inset_t0, inset_t1, 0);

sma1_x_inset = sma1_x_inset - plot_t0;
sma2_x_inset = sma2_x_inset - plot_t0;

sma1_y_inset = sma1_y_inset * driveVoltage;
sma2_y_inset = sma2_y_inset * driveVoltage;

%% ===================== Export source data ====================
% Export the actual time-series coordinates used to draw Fig. 2k.
%
% Long-table format:
%   Dataset : Main or Inset_Cycle5
%   Trace   : Target, Actual, SMA1, or SMA2
%   Time_s  : plotted time coordinate, rounded to 0.01 s
%   Value   : State 1/2 for Hall traces, or 0/8.4 V for SMA traces
%   Unit    : State or V
%
% IMPORTANT:
% Only the exported source-data time values are rounded.
% All calculations and plotting retain the original full-precision time.

% Convert binary Hall voltage traces to the final paper labels State 1/State 2
main_target_state  = round(target_y_main / stateVoltage + 1);
main_actual_state  = round(actual_y_main / stateVoltage + 1);
inset_target_state = round(target_y_inset / stateVoltage + 1);
inset_actual_state = round(actual_y_inset / stateVoltage + 1);

% -------- Main Target --------
n = numel(target_x_main);
T_main_target = table( ...
    repmat({'Main'}, n, 1), ...
    repmat({'Target'}, n, 1), ...
    round(target_x_main(:), 2), ...
    main_target_state(:), ...
    repmat({'State'}, n, 1), ...
    'VariableNames', {'Dataset','Trace','Time_s','Value','Unit'});

% -------- Main Actual --------
n = numel(actual_x_main);
T_main_actual = table( ...
    repmat({'Main'}, n, 1), ...
    repmat({'Actual'}, n, 1), ...
    round(actual_x_main(:), 2), ...
    main_actual_state(:), ...
    repmat({'State'}, n, 1), ...
    'VariableNames', {'Dataset','Trace','Time_s','Value','Unit'});

% -------- Inset Target (Cycle 5) --------
n = numel(target_x_inset);
T_inset_target = table( ...
    repmat({'Inset_Cycle5'}, n, 1), ...
    repmat({'Target'}, n, 1), ...
    round(target_x_inset(:), 2), ...
    inset_target_state(:), ...
    repmat({'State'}, n, 1), ...
    'VariableNames', {'Dataset','Trace','Time_s','Value','Unit'});

% -------- Inset Actual (Cycle 5) --------
n = numel(actual_x_inset);
T_inset_actual = table( ...
    repmat({'Inset_Cycle5'}, n, 1), ...
    repmat({'Actual'}, n, 1), ...
    round(actual_x_inset(:), 2), ...
    inset_actual_state(:), ...
    repmat({'State'}, n, 1), ...
    'VariableNames', {'Dataset','Trace','Time_s','Value','Unit'});

% -------- Inset SMA1 driving voltage --------
n = numel(sma1_x_inset);
T_inset_sma1 = table( ...
    repmat({'Inset_Cycle5'}, n, 1), ...
    repmat({'SMA1'}, n, 1), ...
    round(sma1_x_inset(:), 2), ...
    sma1_y_inset(:), ...
    repmat({'V'}, n, 1), ...
    'VariableNames', {'Dataset','Trace','Time_s','Value','Unit'});

% -------- Inset SMA2 driving voltage --------
n = numel(sma2_x_inset);
T_inset_sma2 = table( ...
    repmat({'Inset_Cycle5'}, n, 1), ...
    repmat({'SMA2'}, n, 1), ...
    round(sma2_x_inset(:), 2), ...
    sma2_y_inset(:), ...
    repmat({'V'}, n, 1), ...
    'VariableNames', {'Dataset','Trace','Time_s','Value','Unit'});

% Combine all plotted traces into one long-format source-data table
sourceData = [ ...
    T_main_target; ...
    T_main_actual; ...
    T_inset_target; ...
    T_inset_actual; ...
    T_inset_sma1; ...
    T_inset_sma2];

% Save Source Data in the same folder as the MATLAB code and raw TXT
sourceCsv = fullfile(scriptDir, 'Fig2k_source_data.csv');
writetable(sourceData, sourceCsv);

fprintf('\nSource data saved:\n%s\n', sourceCsv);

%% ===================== Print summary ========================

fprintf('\n===== Delay summary for selected 10 cycles =====\n');
fprintf('Plot cycles: %d-%d\n', plotCycleStart, plotCycleEnd);
fprintf('Activate delay: %.3f ± %.3f s (n = %d)\n', meanAct, stdAct, numel(validAct));
fprintf('Reset delay:    %.3f ± %.3f s (n = %d)\n', meanRes, stdRes, numel(validRes));
fprintf('Overall delay:  %.3f ± %.3f s (n = %d)\n', meanAll, stdAll, numel(validAll));
fprintf('Cycle mean:     %.3f ± %.3f s (n = %d cycles)\n', meanCycle, stdCycle, numel(validCycleMean));

fprintf('\n===== Delay table =====\n');
disp(delayTable);

%% ===================== Figure layout ========================

fig = figure('Color', 'w', 'Units', 'centimeters', ...
             'Position', [2, 2, figW, figH]);

% 手动布局
mainPos     = [0.08, 0.14, 0.56, 0.76];
insetTopPos = [0.72, 0.57, 0.24, 0.27];
insetBotPos = [0.72, 0.20, 0.24, 0.27];

%% ===================== Main plot: Hall only ==================

axMain = axes('Position', mainPos);
hold(axMain, 'on');

plot(axMain, target_x_main, target_y_main, '--', ...
    'Color', [0.00, 0.55, 0.85], ...
    'LineWidth', lwTargetMain);

plot(axMain, actual_x_main, actual_y_main, '-', ...
    'Color', [0.90, 0.00, 0.00], ...
    'LineWidth', lwActualMain);

ylabel(axMain, {'Hall', 'Voltage (V)'}, ...
    'FontSize', fontLabelMain, ...
    'FontName', 'Arial');

xlabel(axMain, 'Time (s)', ...
    'FontSize', fontLabelMain, ...
    'FontName', 'Arial');

ylim(axMain, [-0.25, stateVoltage + 0.25]);
xlim(axMain, [0, plotDuration]);

yticks(axMain, [0, stateVoltage]);
yticklabels(axMain, {'0', sprintf('%.1f', stateVoltage)});

if plotDuration <= 12
    xtMain = 0:1:ceil(plotDuration);
elseif plotDuration <= 30
    xtMain = 0:2:ceil(plotDuration);
else
    xtMain = 0:5:ceil(plotDuration);
end

xtMain = xtMain(xtMain <= plotDuration);
xticks(axMain, xtMain);

set(axMain, ...
    'FontSize', fontAxisMain, ...
    'FontName', 'Arial', ...
    'LineWidth', 1.0, ...
    'Box', 'on', ...
    'TickDir', 'out', ...
    'TickLength', [0.018 0.018]);

% 直接标注曲线，不用 legend
text(axMain, 0.03*plotDuration, stateVoltage*0.96, 'Target', ...
    'Color', [0.00, 0.55, 0.85], ...
    'FontSize', 10, ...
    'FontName', 'Arial');

text(axMain, 0.03*plotDuration, stateVoltage*0.82, 'Actual', ...
    'Color', [0.90, 0.00, 0.00], ...
    'FontSize', 10, ...
    'FontName', 'Arial');

%% ===================== Black box on main plot ================

box_x0 = insetX0;
box_x1 = insetX1;
box_w  = box_x1 - box_x0;

rectangle(axMain, ...
    'Position', [box_x0, -0.05, box_w, stateVoltage + 0.10], ...
    'EdgeColor', 'k', ...
    'LineWidth', 1.0, ...
    'LineStyle', '-');

%% ===================== Inset top: Hall =======================

axInsetTop = axes('Position', insetTopPos);
hold(axInsetTop, 'on');

plot(axInsetTop, target_x_inset, target_y_inset, '--', ...
    'Color', [0.00, 0.55, 0.85], ...
    'LineWidth', lwTargetInset);

plot(axInsetTop, actual_x_inset, actual_y_inset, '-', ...
    'Color', [0.90, 0.00, 0.00], ...
    'LineWidth', lwActualInset);

ylabel(axInsetTop, {'Hall', 'Voltage (V)'}, ...
    'FontSize', fontLabelInset, ...
    'FontName', 'Arial');

ylim(axInsetTop, [-0.25, stateVoltage + 0.25]);
xlim(axInsetTop, [insetX0, insetX1]);

yticks(axInsetTop, [0, stateVoltage]);
yticklabels(axInsetTop, {'0', sprintf('%.1f', stateVoltage)});

title(axInsetTop, sprintf('Cycle %d', insetCycle), ...
    'FontSize', 9, ...
    'FontWeight', 'normal', ...
    'FontName', 'Arial');

set(axInsetTop, ...
    'FontSize', fontAxisInset, ...
    'FontName', 'Arial', ...
    'LineWidth', 0.9, ...
    'Box', 'on', ...
    'TickDir', 'out', ...
    'TickLength', [0.018 0.018], ...
    'XTickLabel', []);

%% ===================== Delay annotation ======================

% Activate delay
if ~isnan(tActHitInset)
    xa0 = tActInset - plot_t0;
    xa1 = tActHitInset - plot_t0;
    ya = stateVoltage * 0.88;

    plot(axInsetTop, [xa0, xa1], [ya, ya], 'k-', 'LineWidth', 0.8);
    plot(axInsetTop, [xa0, xa0], [ya-0.10, ya+0.10], 'k-', 'LineWidth', 0.8);
    plot(axInsetTop, [xa1, xa1], [ya-0.10, ya+0.10], 'k-', 'LineWidth', 0.8);

    text(axInsetTop, mean([xa0, xa1]), ya + 0.14, ...
        sprintf('%.2f s', bestInsetRow.ActivateDelay_s), ...
        'HorizontalAlignment', 'center', ...
        'FontSize', fontDelayInset, ...
        'FontName', 'Arial');
end

% Reset delay
if ~isnan(tResHitInset)
    xr0 = tResetInset - plot_t0;
    xr1 = tResHitInset - plot_t0;
    yr = stateVoltage * 0.18;

    plot(axInsetTop, [xr0, xr1], [yr, yr], 'k-', 'LineWidth', 0.8);
    plot(axInsetTop, [xr0, xr0], [yr-0.10, yr+0.10], 'k-', 'LineWidth', 0.8);
    plot(axInsetTop, [xr1, xr1], [yr-0.10, yr+0.10], 'k-', 'LineWidth', 0.8);

    text(axInsetTop, mean([xr0, xr1]), yr + 0.16, ...
        sprintf('%.2f s', bestInsetRow.ResetDelay_s), ...
        'HorizontalAlignment', 'center', ...
        'FontSize', fontDelayInset, ...
        'FontName', 'Arial');
end

%% ===================== Inset bottom: Driving =================

axInsetBot = axes('Position', insetBotPos);
hold(axInsetBot, 'on');

plot(axInsetBot, sma1_x_inset, sma1_y_inset, '-', ...
    'Color', [0.50, 0.45, 0.75], ...
    'LineWidth', lwSMAInset);

plot(axInsetBot, sma2_x_inset, sma2_y_inset, '-', ...
    'Color', [0.95, 0.60, 0.45], ...
    'LineWidth', lwSMAInset);

ylabel(axInsetBot, {'Driving', 'Voltage (V)'}, ...
    'FontSize', fontLabelInset, ...
    'FontName', 'Arial');

xlabel(axInsetBot, 'Time (s)', ...
    'FontSize', fontLabelInset, ...
    'FontName', 'Arial');

ylim(axInsetBot, [-0.5, driveVoltage + 0.6]);
xlim(axInsetBot, [insetX0, insetX1]);

yticks(axInsetBot, [0, driveVoltage]);
yticklabels(axInsetBot, {'0', sprintf('%.1f', driveVoltage)});

set(axInsetBot, ...
    'FontSize', fontAxisInset, ...
    'FontName', 'Arial', ...
    'LineWidth', 0.9, ...
    'Box', 'on', ...
    'TickDir', 'out', ...
    'TickLength', [0.018 0.018]);

%% 子图上下共用同一套 X 轴刻度
% 建议 0.2 s；如果你想更密，就改成 0.1
insetTickStep = 0.2;   % s

xtStart = ceil(insetX0 / insetTickStep) * insetTickStep;
xtEnd   = floor(insetX1 / insetTickStep) * insetTickStep;

xtInset = xtStart:insetTickStep:xtEnd;
xtInset = round(xtInset, 1);

xticks(axInsetTop, xtInset);
xticks(axInsetBot, xtInset);

% 上面子图不显示数字，但刻度线位置保留
set(axInsetTop, 'XTick', xtInset, 'XTickLabel', []);

% 下面子图显示一位小数
set(axInsetBot, 'XTick', xtInset);
xticklabels(axInsetBot, compose('%.1f', xtInset));

linkaxes([axInsetTop, axInsetBot], 'x');

% 直接标注 SMA1 / SMA2
text(axInsetBot, insetX0 + 0.04*(insetX1-insetX0), driveVoltage*0.92, 'SMA1', ...
    'Color', [0.50, 0.45, 0.75], ...
    'FontSize', 8, ...
    'FontName', 'Arial');

text(axInsetBot, insetX0 + 0.04*(insetX1-insetX0), driveVoltage*0.78, 'SMA2', ...
    'Color', [0.95, 0.60, 0.45], ...
    'FontSize', 8, ...
    'FontName', 'Arial');

%% ===================== Connector line ========================

[xA, yA] = data2norm(axMain, box_x1, stateVoltage*0.88);
xB = insetTopPos(1);
yB = insetTopPos(2) + insetTopPos(4)*0.75;

annotation(fig, 'line', [xA, xB], [yA, yB], ...
    'Color', 'k', ...
    'LineWidth', 0.8);

%% ===================== Save ================================

pngName = sprintf('%s_main10_with_inset_cycle%d.png', outPrefix, insetCycle);
pdfName = sprintf('%s_main10_with_inset_cycle%d.pdf', outPrefix, insetCycle);

exportgraphics(fig, pngName, 'Resolution', 600);
exportgraphics(fig, pdfName, 'ContentType', 'vector');

fprintf('\nSaved:\n%s\n%s\n', pngName, pdfName);

%% ============================================================
% Local functions
%% ============================================================

function val = readHeaderNumber(lines, key, defaultVal)

    val = defaultVal;

    idx = find(startsWith(lines, key), 1);
    if isempty(idx)
        return;
    end

    nums = regexp(char(lines(idx)), '[-+]?\d*\.?\d+', 'match');
    if ~isempty(nums)
        val = str2double(nums{end});
    end
end

function [x, y] = makeStepCurve(event_t, event_y, tStart, tEnd, initialY)

    x = tStart;
    y = initialY;
    currentY = initialY;

    for k = 1:numel(event_t)

        tk = event_t(k);
        yk = event_y(k);

        if tk < tStart
            currentY = yk;
            continue;
        end

        if tk > tEnd
            break;
        end

        x = [x; tk; tk]; %#ok<AGROW>
        y = [y; currentY; yk]; %#ok<AGROW>

        currentY = yk;
    end

    x = [x; tEnd];
    y = [y; currentY];
end

function [xn, yn] = data2norm(ax, x, y)

    axPos = get(ax, 'Position');
    xl = get(ax, 'XLim');
    yl = get(ax, 'YLim');

    xn = axPos(1) + (x - xl(1)) / (xl(2) - xl(1)) * axPos(3);
    yn = axPos(2) + (y - yl(1)) / (yl(2) - yl(1)) * axPos(4);
end