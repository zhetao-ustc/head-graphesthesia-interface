clc;
clear;
close all;

%% ============================================================
%  Contact-area perception on the vertex scalp
%
%  Binary responses:
%  1) Contact mode:
%     0 = point contact, 1 = area contact
%
%  2) Comfort:
%     0 = uncomfortable, 1 = comfortable
%
%  3) Discrimination from previous stimulus:
%     0 = not distinguishable, 1 = distinguishable
%
%  Plot:
%  - Mean response proportion across participants
%  - Shaded area = SEM
%  - Two independent subplots
% ============================================================

%% -------------------- Raw data --------------------
areas = [1 3 5 7 9 15 25 50 100 150 200 250];   % mm^2
nArea = numel(areas);

% Uniform display x-axis
x = 1:nArea;

% P6, P7, P8, P1, P2, P4, P9, P10, P5, P3
% 0 = point contact, 1 = area contact
contact_mode = [
    0 0 0 1 1 1 1 1 1 1 1 1;
    0 0 0 0 0 0 0 0 1 1 1 1;
    0 0 0 0 0 1 1 1 1 1 1 1;
    0 0 0 0 1 0 1 1 1 1 1 1;
    0 0 0 0 0 0 1 1 1 1 1 1;
    0 0 0 1 1 1 1 1 1 1 1 1;
    0 0 0 1 1 1 1 1 1 1 1 1;
    0 0 0 0 0 0 1 1 1 1 1 1;
    0 0 0 0 0 0 0 1 1 1 1 1;
    0 0 0 0 1 1 1 1 1 1 1 1
];

% P1-P10
% 0 = uncomfortable, 1 = comfortable
comfort = [
    0 0 1 1 1 1 1 1 1 1 1 1;
    0 0 1 1 1 1 1 1 1 1 1 1;
    0 0 1 1 1 1 1 1 1 1 1 1;
    0 1 1 1 1 1 1 1 1 1 1 1;
    0 1 1 1 1 1 1 1 1 1 1 1;
    0 0 1 1 1 1 1 1 1 1 1 1;
    0 1 1 1 1 1 1 1 1 1 1 1;
    0 0 1 1 1 1 1 1 1 1 1 1;
    0 0 1 1 1 1 1 1 1 1 1 1;
    0 0 1 1 1 1 1 1 1 1 1 1
];

% P1-P10
% 0 = not distinguishable from previous stimulus
% 1 = distinguishable from previous stimulus
discrimination = [
    1 1 1 1 0 0 0 0 1 0 0 0;
    1 1 1 1 1 1 0 1 1 0 0 0;
    1 1 1 1 1 1 0 1 1 0 0 0;
    1 1 1 1 1 1 1 0 0 0 0 0;
    1 1 1 1 1 1 1 1 1 0 0 0;
    1 1 1 1 0 0 0 1 1 0 0 0;
    1 1 1 0 0 0 0 0 1 1 0 0;
    1 1 1 1 1 1 1 0 1 0 0 0;
    1 1 1 1 1 1 1 1 1 1 0 0;
    1 1 1 1 1 1 0 0 0 0 0 0
];

%% -------------------- Mean and SEM --------------------
[contact_mean, contact_sem] = mean_sem(contact_mode);
[comfort_mean, comfort_sem] = mean_sem(comfort);
[disc_mean, disc_sem]       = mean_sem(discrimination);

summaryTable = table(areas(:), ...
    contact_mean(:), contact_sem(:), ...
    comfort_mean(:), comfort_sem(:), ...
    disc_mean(:), disc_sem(:), ...
    'VariableNames', {'Area_mm2', ...
    'ContactMode_Mean', 'ContactMode_SEM', ...
    'Comfort_Mean', 'Comfort_SEM', ...
    'Discrimination_Mean', 'Discrimination_SEM'});

disp(summaryTable);

%% -------------------- Output folder --------------------
outDir = 'Fig2A_contact_area_two_subplots';
if ~exist(outDir, 'dir')
    mkdir(outDir);
end

writetable(summaryTable, fullfile(outDir, 'contact_area_summary.csv'));

%% -------------------- Figure settings --------------------
cRed    = [0.90 0.58 0.58];   % Contact mode
cYellow = [0.93 0.78 0.36];   % Comfort
cBlue   = [0.58 0.72 0.92];   % Discrimination

bandAlpha = 0.055;
lineWidth = 2.0;
markerSize = 6.2;

fig = figure('Color', 'w', 'Units', 'centimeters', ...
    'Position', [3 3 18 14]);

t = tiledlayout(fig, 2, 1, ...
    'TileSpacing', 'compact', ...
    'Padding', 'compact');

idx5   = find(areas == 5);
idx100 = find(areas == 100);

%% ============================================================
%  Subplot 1: contact mode + discrimination
% ============================================================
ax1 = nexttile(t, 1);
hold(ax1, 'on');

plot_band(ax1, x, contact_mean, contact_sem, cRed, bandAlpha);
plot_band(ax1, x, disc_mean,    disc_sem,    cBlue, bandAlpha);

h1 = plot(ax1, x, contact_mean, '-o', ...
    'Color', cRed, ...
    'MarkerFaceColor', 'w', ...
    'MarkerEdgeColor', cRed, ...
    'LineWidth', lineWidth, ...
    'MarkerSize', markerSize);

h2 = plot(ax1, x, disc_mean, '-^', ...
    'Color', cBlue, ...
    'MarkerFaceColor', 'w', ...
    'MarkerEdgeColor', cBlue, ...
    'LineWidth', lineWidth, ...
    'MarkerSize', markerSize);

xline(ax1, x(idx5), '--', ...
    'Color', [0.45 0.45 0.45], ...
    'LineWidth', 0.9);

xline(ax1, x(idx100), '--', ...
    'Color', [0.45 0.45 0.45], ...
    'LineWidth', 0.9);

yline(ax1, 0.5, ':', ...
    'Color', [0.55 0.55 0.55], ...
    'LineWidth', 0.9);


xlim(ax1, [0.6 nArea + 0.4]);
ylim(ax1, [-0.03 1.10]);

set(ax1, ...
    'XTick', x, ...
    'XTickLabel', compose('%g', areas), ...
    'YTick', 0:0.2:1.0, ...
    'TickDir', 'out', ...
    'LineWidth', 0.9, ...
    'FontName', 'Arial', ...
    'FontSize', 10.5, ...
    'Box', 'on');



ylabel(ax1, 'Response proportion', ...
    'FontName', 'Arial', ...
    'FontSize', 11);


leg1 = legend(ax1, [h1 h2], ...
    {'Contact mode (0 = point, 1 = area)', ...
     'Discrimination (0 = not different, 1 = different)'}, ...
    'Location', 'southwest', ...
    'Box', 'on');

leg1.FontName = 'Arial';
leg1.FontSize = 8.6;
leg1.EdgeColor = [0 0 0];
leg1.LineWidth = 0.9;
leg1.Color = [1 1 1];

%% ============================================================
%  Subplot 2: comfort
% ============================================================
ax2 = nexttile(t, 2);
hold(ax2, 'on');

plot_band(ax2, x, comfort_mean, comfort_sem, cYellow, bandAlpha);

h3 = plot(ax2, x, comfort_mean, '-s', ...
    'Color', cYellow, ...
    'MarkerFaceColor', 'w', ...
    'MarkerEdgeColor', cYellow, ...
    'LineWidth', lineWidth, ...
    'MarkerSize', markerSize);

xline(ax2, x(idx5), '--', ...
    'Color', [0.45 0.45 0.45], ...
    'LineWidth', 0.9);

xline(ax2, x(idx100), '--', ...
    'Color', [0.45 0.45 0.45], ...
    'LineWidth', 0.9);

yline(ax2, 0.5, ':', ...
    'Color', [0.55 0.55 0.55], ...
    'LineWidth', 0.9);

xlim(ax2, [0.6 nArea + 0.4]);
ylim(ax2, [-0.03 1.10]);

set(ax2, ...
    'XTick', x, ...
    'XTickLabel', compose('%g', areas), ...
    'YTick', 0:0.2:1.0, ...
    'TickDir', 'out', ...
    'LineWidth', 0.9, ...
    'FontName', 'Arial', ...
    'FontSize', 10.5, ...
    'Box', 'on');

xlabel(ax2, 'Contact area (mm^2)', ...
    'FontName', 'Arial', ...
    'FontSize', 11);

ylabel(ax2, 'Comfort', ...
    'FontName', 'Arial', ...
    'FontSize', 11);

leg2 = legend(ax2, h3, ...
    {'Comfort (0 = uncomfortable, 1 = comfortable)'}, ...
    'Location', 'southwest', ...
    'Box', 'on');

leg2.FontName = 'Arial';
leg2.FontSize = 8.6;
leg2.EdgeColor = [0 0 0];
leg2.LineWidth = 0.9;
leg2.Color = [1 1 1];

%% -------------------- Export --------------------
print(fig, fullfile(outDir, 'contact_area_two_subplots.pdf'), ...
    '-dpdf', '-painters', '-bestfit');

print(fig, fullfile(outDir, 'contact_area_two_subplots.svg'), ...
    '-dsvg', '-painters');

print(fig, fullfile(outDir, 'contact_area_two_subplots.png'), ...
    '-dpng', '-r600');

%% ============================================================
%  Local functions
% ============================================================
function [mu, sem] = mean_sem(X)
    mu = nan(1, size(X, 2));
    sem = nan(1, size(X, 2));

    for i = 1:size(X, 2)
        xi = X(:, i);
        xi = xi(~isnan(xi));

        mu(i) = mean(xi);

        if numel(xi) > 1
            sem(i) = std(xi, 0) / sqrt(numel(xi));
        else
            sem(i) = NaN;
        end
    end
end

function plot_band(ax, x, mu, sem, color, alphaVal)
    upper = mu + sem;
    lower = mu - sem;

    upper(upper > 1) = 1;
    lower(lower < 0) = 0;

    xx = [x, fliplr(x)];
    yy = [upper, fliplr(lower)];

    patch(ax, xx, yy, color, ...
        'FaceAlpha', alphaVal, ...
        'EdgeColor', 'none', ...
        'HandleVisibility', 'off');
end