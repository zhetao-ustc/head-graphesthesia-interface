clear
clc
close all
format long g

%% =========================================================
%% Fig. 2g - Group Averaging + Source Data Export
%%
%% Put this MATLAB script and all 15 *_processed.csv files
%% in the SAME folder.
%% =========================================================

%% ================== Folder ==================
scriptDir = fileparts(mfilename('fullpath'));

if isempty(scriptDir)
    scriptDir = pwd;
end

base_folder = scriptDir;

conditions = {'100','101','102','103','104'};
legend_labels = {'D = 10.0 mm','D = 10.1 mm','D = 10.2 mm', ...
                 'D = 10.3 mm','D = 10.4 mm'};

%% ================== Colors ==================
colors = [
    0.90, 0.70, 0.30;
    0.60, 0.85, 0.60;
    0.60, 0.75, 1.00;
    0.85, 0.25, 0.25;
    0.55, 0.35, 0.75
];

figure('Color','w','Position',[100 100 550 450]);
hold on

legend_handles = gobjects(length(conditions),1);
legend_names = cell(length(conditions),1);

x_ref_103 = [];
force_mean_103 = [];

%% ================== Source data containers ==================
source_disp = [];
source_mean = [];
source_std  = [];

%% =========================================================
%% Main loop
%% =========================================================
for c = 1:length(conditions)

    cond = conditions{c};

    % Read all processed CSV files for this condition
    files = dir(fullfile(base_folder, ...
        ['*-' cond '-*_processed.csv']));

    if isempty(files)
        error('No processed files found for condition %s in folder:\n%s', ...
              cond, base_folder);
    end

    force_all = [];
    x_ref = [];

    fprintf('\nCondition %s:\n', cond);

    %% ================== Read repeated measurements ==================
    for i = 1:length(files)

        filePath = fullfile(base_folder, files(i).name);
        data = readmatrix(filePath);

        disp_i  = data(:,1);
        force_i = data(:,2);

        fprintf('  %s\n', files(i).name);

        if isempty(x_ref)

            x_ref = disp_i;

        else

            % All processed curves should share the same displacement grid
            if length(disp_i) ~= length(x_ref) || ...
                    any(abs(disp_i - x_ref) > 1e-12)

                error('Displacement grid mismatch in file:\n%s', ...
                      files(i).name);

            end
        end

        force_all(:,end+1) = force_i;

    end

    %% ================== Mean and SD ==================
    force_mean = mean(force_all, 2);
    force_std  = std(force_all, 0, 2);

    fprintf('  Number of repeated curves = %d\n', size(force_all,2));

    %% ================== Save source data ==================
    if isempty(source_disp)

        source_disp = x_ref;
        source_mean = nan(length(x_ref), length(conditions));
        source_std  = nan(length(x_ref), length(conditions));

    else

        if length(x_ref) ~= length(source_disp) || ...
                any(abs(x_ref - source_disp) > 1e-12)

            error('Displacement grid differs between conditions.');

        end
    end

    source_mean(:,c) = force_mean;
    source_std(:,c)  = force_std;

    %% ================== Save D = 10.3 mm mean ==================
    if c == 4
        x_ref_103 = x_ref;
        force_mean_103 = force_mean;
    end

    %% ================== SD band ==================
    h_fill = fill( ...
        [x_ref; flipud(x_ref)], ...
        [force_mean-force_std; flipud(force_mean+force_std)], ...
        colors(c,:), ...
        'FaceAlpha',0.02, ...
        'EdgeColor','none');

    h_fill.HandleVisibility = 'off';

    %% ================== Mean curve ==================
    if c == 4
        line_style = '-';
        lw = 2;
    else
        line_style = '--';
        lw = 1.2;
    end

    h_line = plot( ...
        x_ref, ...
        force_mean, ...
        'LineWidth',lw, ...
        'Color',colors(c,:), ...
        'LineStyle',line_style, ...
        'DisplayName',legend_labels{c});

    legend_handles(c) = h_line;
    legend_names{c} = legend_labels{c};

end

%% =========================================================
%% Export Fig. 2g source data
%% =========================================================
source_table = table( ...
    source_disp, ...
    source_mean(:,1), source_std(:,1), ...
    source_mean(:,2), source_std(:,2), ...
    source_mean(:,3), source_std(:,3), ...
    source_mean(:,4), source_std(:,4), ...
    source_mean(:,5), source_std(:,5), ...
    'VariableNames',{ ...
    'w_mm', ...
    'D_10_0_mm_mean_force_N','D_10_0_mm_SD_force_N', ...
    'D_10_1_mm_mean_force_N','D_10_1_mm_SD_force_N', ...
    'D_10_2_mm_mean_force_N','D_10_2_mm_SD_force_N', ...
    'D_10_3_mm_mean_force_N','D_10_3_mm_SD_force_N', ...
    'D_10_4_mm_mean_force_N','D_10_4_mm_SD_force_N'});

source_file = fullfile(scriptDir, 'Fig2g_source_data.csv');
writetable(source_table, source_file);

fprintf('\nSource data saved to:\n%s\n', source_file);

%% =========================================================
%% Plot settings
%% =========================================================
xlabel('Displacement (mm)');
ylabel('Force (N)');
title('Bistable Hysteresis - Group Averaged');

xlim([-0.1 3.5]);

grid off
box on

set(gca, ...
    'FontSize',13, ...
    'LineWidth',1.2, ...
    'TickDir','out');

yl = ylim;
yticks(floor(yl(1)):1:ceil(yl(2)));

%% ================== 0 and 3.2 mm reference lines ==================
yl = ylim;
plot([3.2 3.2], yl, '--k', ...
    'LineWidth',1, ...
    'HandleVisibility','off');

plot([0 0], yl, '--k', ...
    'LineWidth',1, ...
    'HandleVisibility','off');

%% ================== Legend ==================
legend(legend_handles, legend_names, ...
       'Location','best', ...
       'AutoUpdate','off');

%% =========================================================
%% D = 10.3 mm unloading minimum
%% =========================================================
title('Click near MIN point on UNLOADING branch (D = 10.3 mm)');

[x_click, ~] = ginput(1);

% Maximum force marks the start of unloading branch
[~, reverse_idx] = max(force_mean_103);

x_unload = x_ref_103(reverse_idx:end);
f_unload = force_mean_103(reverse_idx:end);

% Point nearest user's click
[~, idx_click] = min(abs(x_unload - x_click));

% Local minimum search
window = 30;

idx_start = max(1, idx_click - window);
idx_end   = min(length(f_unload), idx_click + window);

[~, local_min_idx] = min(f_unload(idx_start:idx_end));

min_idx = reverse_idx + idx_start + local_min_idx - 2;

force_min = force_mean_103(min_idx);

plot(x_ref_103(min_idx), force_min, ...
    'kp', ...
    'MarkerSize',12, ...
    'MarkerFaceColor','k', ...
    'HandleVisibility','off');

text(x_ref_103(min_idx) + 0.02, force_min, ...
    sprintf('%.2f N', force_min), ...
    'FontSize',11, ...
    'Color','k');

fprintf('\nD = 10.3 mm unloading minimum:\n');
fprintf('w = %.4f mm\n', x_ref_103(min_idx));
fprintf('Force = %.4f N\n', force_min);

title('Bistable Hysteresis - Group Averaged');

%% =========================================================
%% Save SVG
%% =========================================================
set(gcf,'Renderer','painters');
set(gcf,'PaperPositionMode','auto');

svg_name = fullfile(scriptDir, 'Fig2g_group_averaged.svg');

try
    print(gcf, svg_name, '-dsvg');
catch
    saveas(gcf, svg_name);
end

fprintf('\nDONE.\n');
fprintf('Figure saved to:\n%s\n', svg_name);
