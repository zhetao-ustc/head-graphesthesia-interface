clear; clc; close all;

fprintf('\n=== Fig. 5d temperature plots from final data ===\n');

scriptDir = fileparts(mfilename('fullpath'));
if isempty(scriptDir)
    scriptDir = pwd;
end

inputFile = fullfile(scriptDir, 'Fig5d_temperature_data.xlsx');
if ~exist(inputFile, 'file')
    error('Required data file was not found:\n%s', inputFile);
end

outDir = fullfile(scriptDir, 'Fig5d_temperature_results');
if ~exist(outDir, 'dir')
    mkdir(outDir);
end

%% ---------------- Read final data directly ----------------
hotData  = readtable(inputFile, 'Sheet', 'Hot_water');
coolData = readtable(inputFile, 'Sheet', 'Cool_water');
events   = readtable(inputFile, 'Sheet', 'Feedback_events');

t_hot = hotData.Time_s;
T_hot = hotData.Temperature_C;

t_cool = coolData.Time_s;
T_cool = coolData.Temperature_C;

hotEvent = events(strcmp(events.Condition, 'Hot water'), :);
coolEvent = events(strcmp(events.Condition, 'Cool water'), :);

if height(hotEvent) ~= 1 || height(coolEvent) ~= 1
    error('Feedback_events must contain exactly one Hot water row and one Cool water row.');
end

hotTime = hotEvent.Feedback_time_s;
hotTemp = hotEvent.Temperature_C;

coolTime = coolEvent.Feedback_time_s;
coolTemp = coolEvent.Temperature_C;

%% ---------------- Figure settings ----------------
xShowMax = 10;
ylimHot = [20 70];
ylimCool = [10, ceil(max(T_cool) / 5) * 5];

%% ============================================================
%  Figure 1: Hot water
%% ============================================================
figHot = figure('Color', 'w', 'Position', [200, 200, 820, 460]);

plot(t_hot, T_hot, 'LineWidth', 1.8);
hold on;

xline(hotTime, ':', 'LineWidth', 1.2);
scatter(hotTime, hotTemp, 90, 'filled');

text(hotTime, hotTemp + 0.8, ...
    sprintf('%.2f s, %.2f °C', hotTime, hotTemp), ...
    'FontSize', 11, ...
    'HorizontalAlignment', 'center');

xlabel('Measurement time (s)');
ylabel('Temperature (°C)');
title('Hot water');

xlim([0 xShowMax]);
ylim(ylimHot);

box on;
set(gca, 'LineWidth', 0.8, 'FontSize', 12);

legend('Temperature', ...
       'Feedback time', ...
       'Measured temperature', ...
       'Location', 'best');

saveas(figHot, fullfile(outDir, 'hot_water_temperature.png'));
print(figHot, fullfile(outDir, 'hot_water_temperature.pdf'), ...
    '-dpdf', '-painters', '-bestfit');

%% ============================================================
%  Figure 2: Cool water
%% ============================================================
figCool = figure('Color', 'w', 'Position', [230, 230, 820, 460]);

plot(t_cool, T_cool, 'LineWidth', 1.8);
hold on;

xline(coolTime, ':', 'LineWidth', 1.2);
scatter(coolTime, coolTemp, 90, 'filled');

text(coolTime, coolTemp - 1.0, ...
    sprintf('%.2f s, %.2f °C', coolTime, coolTemp), ...
    'FontSize', 11, ...
    'HorizontalAlignment', 'center');

xlabel('Measurement time (s)');
ylabel('Temperature (°C)');
title('Cool water');

xlim([0 xShowMax]);
ylim(ylimCool);

box on;
set(gca, 'LineWidth', 0.8, 'FontSize', 12);

legend('Temperature', ...
       'Feedback time', ...
       'Measured temperature', ...
       'Location', 'best');

saveas(figCool, fullfile(outDir, 'cool_water_temperature.png'));
print(figCool, fullfile(outDir, 'cool_water_temperature.pdf'), ...
    '-dpdf', '-painters', '-bestfit');

%% ============================================================
%  Figure 3: Vertical subplots
%% ============================================================
figBoth = figure('Color', 'w', 'Position', [260, 100, 820, 680]);

tiledlayout(2, 1, ...
    'TileSpacing', 'compact', ...
    'Padding', 'compact');

% Hot subplot
ax1 = nexttile;

plot(t_hot, T_hot, 'LineWidth', 1.8);
hold on;

xline(hotTime, ':', 'LineWidth', 1.2);
scatter(hotTime, hotTemp, 80, 'filled');

text(hotTime, hotTemp + 0.8, ...
    sprintf('%.2f s, %.2f °C', hotTime, hotTemp), ...
    'FontSize', 10, ...
    'HorizontalAlignment', 'center');

xlabel('Measurement time (s)');
ylabel('Temperature (°C)');
title('Hot water');

xlim([0 xShowMax]);
ylim(ylimHot);

box on;
set(gca, 'LineWidth', 0.8, 'FontSize', 12);

% Cool subplot
ax2 = nexttile;

plot(t_cool, T_cool, 'LineWidth', 1.8);
hold on;

xline(coolTime, ':', 'LineWidth', 1.2);
scatter(coolTime, coolTemp, 80, 'filled');

text(coolTime, coolTemp - 1.0, ...
    sprintf('%.2f s, %.2f °C', coolTime, coolTemp), ...
    'FontSize', 10, ...
    'HorizontalAlignment', 'center');

xlabel('Measurement time (s)');
ylabel('Temperature (°C)');
title('Cool water');

xlim([0 xShowMax]);
ylim(ylimCool);

box on;
set(gca, 'LineWidth', 0.8, 'FontSize', 12);

linkaxes([ax1, ax2], 'x');
xlim([0 xShowMax]);

saveas(figBoth, fullfile(outDir, 'temperature_vertical.png'));
print(figBoth, fullfile(outDir, 'temperature_vertical.pdf'), ...
    '-dpdf', '-painters', '-bestfit');

fprintf('Hot water: %.2f s, %.2f °C, encoded digit %d\n', ...
    hotTime, hotTemp, hotEvent.Encoded_digit);

fprintf('Cool water: %.2f s, %.2f °C, encoded digit %d\n', ...
    coolTime, coolTemp, coolEvent.Encoded_digit);

fprintf('\nFinished. Plots written to:\n%s\n', outDir);
