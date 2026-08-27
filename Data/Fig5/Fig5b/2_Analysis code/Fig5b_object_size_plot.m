clear; clc; close all;

fprintf('\n=== Figure 5b object-size plot from final data ===\n');

fontName = 'Arial';
fontSize = 10;
lineWidth = 2.2;
savePDFs = true;

scriptDir = fileparts(mfilename('fullpath'));
if isempty(scriptDir)
    scriptDir = pwd;
end

inputFile = fullfile(scriptDir, 'Fig5b_object_size_data.xlsx');
if ~exist(inputFile, 'file')
    error('Required data file was not found:\n%s', inputFile);
end

outDir = fullfile(scriptDir, 'Figure5B_FINAL_BY_DIAMETER_results');
if ~exist(outDir, 'dir')
    mkdir(outDir);
end

%% ---------------- Colors ----------------
cBlack = [0 0 0];
cRed   = [0.85 0.15 0.12];
cGray  = [0.55 0.55 0.55];

%% ---------------- Data configuration ----------------
diameters_mm = [24, 43, 60, 75];
sheetNames = {'D24', 'D43', 'D60', 'D75'};

stimulusTable = readtable(inputFile, 'Sheet', 'Stimulus_points');

%% ---------------- Generate figure ----------------
figShape = figure('Color','w','Position',[100 100 1250 700]);

for i = 1:numel(diameters_mm)

    dataTable = readtable(inputFile, 'Sheet', sheetNames{i});

    t = dataTable.Time_s;
    y = dataTable.JointAngle_deg;

    stimRow = stimulusTable(stimulusTable.D_mm == diameters_mm(i), :);
    if height(stimRow) ~= 1
        error('Expected exactly one stimulus row for D = %d mm.', diameters_mm(i));
    end

    heatStart = stimRow.StimulusTime_s;
    stimulusAngle = stimRow.StimulusAngle_deg;

    %% ---------------- Plot ----------------
    subplot(1,4,i);
    hold on; box on;

    % Final joint-angle curve.
    plot(t, y, ...
        'Color', cBlack, ...
        'LineWidth', lineWidth);

    % Grey dashed coordinate lines spanning the full plotting area.
    yline(stimulusAngle, '--', ...
        'Color', cGray, ...
        'LineWidth', 1.2);
    xline(heatStart, '--', ...
        'Color', cGray, ...
        'LineWidth', 1.2);

    % Red marker at the intersection of stimulus time and angle curve.
    plot(heatStart, stimulusAngle, 'o', ...
        'MarkerSize', 6, ...
        'MarkerFaceColor', cRed, ...
        'MarkerEdgeColor', cRed);

    title(sprintf('D = %d mm', diameters_mm(i)), ...
        'FontName', fontName, ...
        'FontSize', fontSize+1, ...
        'FontWeight', 'normal');

    xlabel('Time (s)', ...
        'FontName', fontName, ...
        'FontSize', fontSize);

    ylabel('Joint angle (°)', ...
        'FontName', fontName, ...
        'FontSize', fontSize);

    xlim([0 t(end)]);
    ylim([0 90]);
    xticks(0:1:floor(t(end) + 1e-9));
    yticks(0:20:80);

    % Retain the original physical X:Y length ratio.
    pbaspect([1 2 1]);

    set(gca, ...
        'FontName', fontName, ...
        'FontSize', fontSize, ...
        'LineWidth', 1);
end

%% ---------------- Save figure ----------------
exportgraphics(figShape, ...
    fullfile(outDir, 'Figure5B_FINAL_BY_DIAMETER.png'), ...
    'Resolution', 600);

if savePDFs
    set(figShape, 'PaperUnits', 'centimeters');
    set(figShape, 'PaperPositionMode', 'auto');
    set(figShape, 'InvertHardcopy', 'off');

    exportgraphics(figShape, ...
        fullfile(outDir, 'Figure5B_FINAL_BY_DIAMETER.pdf'), ...
        'ContentType', 'vector', ...
        'BackgroundColor', 'white');
end

fprintf('Finished. Figure written to:\n%s\n', outDir);
