clc;
clear;
close all;

%% ============================================================
%  Scalp compression thresholds for 1-5 mm^2 contactor areas
%
%  Input columns:
%    Column 1: participant (P1-P10)
%    Column 2: contactor area (mm^2)
%    Column 3: initial perception force (N)
%    Column 4: discomfort threshold (N)
%
%  Output:
%    1) Initial perception force
%    2) Discomfort threshold
%
%  Each panel shows the group mean line with mean +/- SD error bars.
%% ============================================================

% Keep the raw-data file, this script, and all generated outputs
% in the same folder.
scriptDir = fileparts(mfilename('fullpath'));
inputFile = fullfile(scriptDir, ...
    'EDFig2de_raw_data.xlsx');
outputDir = scriptDir;

%% ============================================================
%  Read and clean data
%% ============================================================

T = readtable(inputFile, 'VariableNamingRule', 'preserve');

participant = string(T{:, 1});
area        = double(T{:, 2});
initial     = double(T{:, 3});
discomfort  = double(T{:, 4});

validRows = ~ismissing(participant) & ...
            participant ~= "" & ...
            isfinite(area) & ...
            isfinite(initial) & ...
            isfinite(discomfort);

participant = participant(validRows);
area        = area(validRows);
initial     = initial(validRows);
discomfort  = discomfort(validRows);

areaLevels = (1:5)';
participantOrder = ["P7"; "P5"; "P8"; "P6"; "P11"; ...
                    "P1"; "P2"; "P10"; "P3"; "P12"];

nParticipants = numel(participantOrder);
nAreas = numel(areaLevels);

initialMat = nan(nParticipants, nAreas);
discomfortMat = nan(nParticipants, nAreas);

for i = 1:nParticipants
    for j = 1:nAreas
        idx = participant == participantOrder(i) & area == areaLevels(j);

        if sum(idx) ~= 1
            error('Expected one value for %s at %d mm^2, but found %d.', ...
                  participantOrder(i), areaLevels(j), sum(idx));
        end

        initialMat(i, j) = initial(idx);
        discomfortMat(i, j) = discomfort(idx);
    end
end

%% ============================================================
%  Group statistics across participants
%% ============================================================

initialMean = mean(initialMat, 1, 'omitnan');
initialSD   = std(initialMat, 0, 1, 'omitnan');

discomfortMean = mean(discomfortMat, 1, 'omitnan');
discomfortSD   = std(discomfortMat, 0, 1, 'omitnan');

summaryTable = table( ...
    areaLevels, ...
    repmat(nParticipants, nAreas, 1), ...
    initialMean', initialSD', ...
    discomfortMean', discomfortSD', ...
    'VariableNames', { ...
        'Area_mm2', 'N', ...
        'Initial_Mean_N', 'Initial_SD_N', ...
        'Discomfort_Mean_N', 'Discomfort_SD_N'});

writetable(summaryTable, ...
    fullfile(outputDir, 'EDFig2de_source_data.csv'));

disp(summaryTable);

%% ============================================================
%  Figure settings
%% ============================================================

initialColor    = [0.15, 0.45, 0.72];
discomfortColor = [0.84, 0.30, 0.20];

meanLineWidth = 1.8;
meanMarkerSize = 6;
errorLineWidth = 1.1;

fig = figure('Color', 'w', ...
             'Units', 'centimeters', ...
             'Position', [2, 2, 17, 8.5]);

tl = tiledlayout(fig, 1, 2, ...
                 'TileSpacing', 'compact', ...
                 'Padding', 'compact');

%% ============================================================
%  Panel a: Initial perception force
%% ============================================================

ax1 = nexttile(tl, 1);
hold(ax1, 'on');

plotMeanAndSD(ax1, areaLevels, initialMean, initialSD, ...
    initialColor, meanLineWidth, meanMarkerSize, errorLineWidth);

xlabel(ax1, 'Contactor area (mm^2)');
ylabel(ax1, 'Initial perception force (N)');
title(ax1, 'Initial perception');
xlim(ax1, [0.75, 5.25]);
ylim(ax1, [0, 0.125]);
xticks(ax1, 1:5);
yticks(ax1, 0:0.025:0.125);
box(ax1, 'on');

%% ============================================================
%  Panel b: Discomfort threshold
%% ============================================================

ax2 = nexttile(tl, 2);
hold(ax2, 'on');

plotMeanAndSD(ax2, areaLevels, discomfortMean, discomfortSD, ...
    discomfortColor, meanLineWidth, meanMarkerSize, errorLineWidth);

xlabel(ax2, 'Contactor area (mm^2)');
ylabel(ax2, 'Discomfort threshold (N)');
title(ax2, 'Discomfort threshold');
xlim(ax2, [0.75, 5.25]);
ylim(ax2, [0, 1.50]);
xticks(ax2, 1:5);
yticks(ax2, 0:0.30:1.50);
box(ax2, 'on');

%% ============================================================
%  Unified axes appearance
%% ============================================================

allAxes = [ax1, ax2];

for ax = allAxes
    set(ax, ...
        'FontName', 'Arial', ...
        'FontSize', 9, ...
        'LineWidth', 0.6, ...
        'TickDir', 'out', ...
        'TickLength', [0.018, 0.018], ...
        'XMinorTick', 'off', ...
        'YMinorTick', 'off');
    grid(ax, 'off');
end

%% ============================================================
%  Export the separated two-panel figure
%% ============================================================

separatePdfFile = fullfile(outputDir, ...
    'EDFig2de_scalp_area_thresholds.pdf');
separatePngFile = fullfile(outputDir, ...
    'EDFig2de_scalp_area_thresholds.png');

exportgraphics(fig, separatePdfFile, ...
    'ContentType', 'vector', ...
    'BackgroundColor', 'white');

exportgraphics(fig, separatePngFile, ...
    'Resolution', 600, ...
    'BackgroundColor', 'white');

fprintf('\nSaved files:\n');
fprintf('%s\n', separatePdfFile);
fprintf('%s\n', separatePngFile);
fprintf('%s\n', fullfile(outputDir, 'EDFig2de_source_data.csv'));

%% ============================================================
%  Local plotting function
%% ============================================================

function plotMeanAndSD(ax, x, meanValues, sdValues, meanColor, ...
    meanLineWidth, meanMarkerSize, errorLineWidth)

    % Plot group mean and sample SD only.
    errorbar(ax, x, meanValues', sdValues', '-o', ...
        'Color', meanColor, ...
        'MarkerFaceColor', meanColor, ...
        'MarkerEdgeColor', 'white', ...
        'LineWidth', meanLineWidth, ...
        'MarkerSize', meanMarkerSize, ...
        'CapSize', 6);
end
