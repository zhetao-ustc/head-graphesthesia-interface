clear; clc; close all;

fprintf('\n=== Fig. 5c grasp-force plots from final data ===\n');

scriptDir = fileparts(mfilename('fullpath'));
if isempty(scriptDir)
    scriptDir = pwd;
end

inputFile = fullfile(scriptDir, 'Fig5c_grasp_force_data.xlsx');
if ~exist(inputFile, 'file')
    error('Required data file was not found:\n%s', inputFile);
end

outDir = fullfile(scriptDir, 'Fig5c_grasp_force_results');
if ~exist(outDir, 'dir')
    mkdir(outDir);
end

%% ---------------- Plot configuration ----------------
% Order follows Fig. 5c in the manuscript.
sheetNames = {'Potato_chip', 'Cake', 'Boiled_egg'};
plotTitles = {'Potato chip', 'Cake', 'Boiled egg'};
outputNames = {'Potato_chip', 'Cake', 'Boiled_egg'};

% Only the potato-chip plot had an explicitly fixed y-axis in the
% original final plotting code. Cake and boiled egg use automatic limits.
fixedYLim = {
    [0 1], ...
    [], ...
    []
};

% Read the final marker values directly from the workbook.
markers = readtable(inputFile, 'Sheet', 'Markers');

%% ---------------- Generate the three final plots ----------------
for i = 1:numel(sheetNames)

    % Directly read the final curve used for plotting.
    data = readtable(inputFile, 'Sheet', sheetNames{i});
    segmentTime_s = data.Segment_time_s;
    segmentForce_N = data.Force_N;

    % Directly read the final stimulus and peak coordinates.
    markerRow = markers(strcmp(markers.Object, sheetNames{i}), :);
    if height(markerRow) ~= 1
        error('Expected exactly one marker row for %s.', sheetNames{i});
    end

    heatingStartTime_s = markerRow.Heating_start_time_s;
    heatingForce_N = markerRow.Heating_force_N;
    peakTime_s = markerRow.Peak_time_s;
    peakForce_N = markerRow.Peak_force_N;

    %% ---------------- Final plot ----------------
    figFinal = figure('Color', 'w', 'Position', [100 100 800 800]);
    hold on;
    box on;

    % Force curve
    plot(segmentTime_s, segmentForce_N, 'k-', 'LineWidth', 2.2);

    % Heating start point: red
    plot(heatingStartTime_s, heatingForce_N, 'ro', ...
        'MarkerFaceColor', 'r', ...
        'MarkerSize', 7);

    % Heating start vertical dashed line
    xline(heatingStartTime_s, 'r--', 'LineWidth', 1.5);

    % Heating force horizontal dashed line
    plot([0 2.5], [heatingForce_N heatingForce_N], 'r--', ...
        'LineWidth', 1.2);

    % Maximum force point: green
    plot(peakTime_s, peakForce_N, 'go', ...
        'MarkerFaceColor', 'g', ...
        'MarkerSize', 7);

    xlabel('Time (s)');
    ylabel('Force (N)');
    title(plotTitles{i}, 'Interpreter', 'none');

    legend({'Force curve', 'Heating start', 'Heating start line', ...
            'Heating force level', 'Maximum force'}, ...
            'Location', 'best');

    xlim([0 2.5]);

    if ~isempty(fixedYLim{i})
        ylim(fixedYLim{i});
    end

    axis square;
    set(gca, 'LineWidth', 0.8, 'FontSize', 11);

    %% ---------------- Save final plot ----------------
    % PNG
    saveas(figFinal, ...
        fullfile(outDir, [outputNames{i}, '_final_plot.png']));

    % Vector PDF
    print(figFinal, ...
        fullfile(outDir, [outputNames{i}, '_final_plot.pdf']), ...
        '-dpdf', '-painters', '-bestfit');

    fprintf('%s: heating %.2f s / %.1f N; peak %.2f s / %.1f N\n', ...
        plotTitles{i}, heatingStartTime_s, heatingForce_N, ...
        peakTime_s, peakForce_N);
end

fprintf('\nFinished. Plots written to:\n%s\n', outDir);
