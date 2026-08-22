clear;
clc;
close all;

%% ============================================================
%  Plot mode
%  'rate'  : response proportion (%), recommended for paper
%  'count' : raw count, consistent with previous single-point plot
%% ============================================================
plotMode = 'count';   % choose 'rate' or 'count'

%% ============================================================
%  Common settings
%% ============================================================
nRep = 5;   % each character/digit was tested 5 times

%% ============================================================
%  Part 1: Letter Recognition Confusion Matrix
%% ============================================================
letters = cellstr(char('A':'Z')');
N_letter = 26;

CM_letter_count = eye(N_letter) * nRep;
idxLetter = @(c) double(c) - double('A') + 1;

%% Participant records
P1_letter = {
'Q -> O'
'K -> Not Recognized'
'Y -> T'
};

P2_letter = {
'X -> Y'
'A -> H'
};

P3_letter = {
'I -> Z'
};

P4_letter = {
'T -> Y'
'U -> V'
};

P5_letter = {
'H -> N'
};

%% Participant 1
CM_letter_count(idxLetter('Q'),idxLetter('Q')) = CM_letter_count(idxLetter('Q'),idxLetter('Q')) - 1;
CM_letter_count(idxLetter('Q'),idxLetter('O')) = CM_letter_count(idxLetter('Q'),idxLetter('O')) + 1;

CM_letter_count(idxLetter('K'),idxLetter('K')) = CM_letter_count(idxLetter('K'),idxLetter('K')) - 1;
% K -> Not Recognized is not shown in the 26 x 26 matrix

CM_letter_count(idxLetter('Y'),idxLetter('Y')) = CM_letter_count(idxLetter('Y'),idxLetter('Y')) - 1;
CM_letter_count(idxLetter('Y'),idxLetter('T')) = CM_letter_count(idxLetter('Y'),idxLetter('T')) + 1;

%% Participant 2
CM_letter_count(idxLetter('X'),idxLetter('X')) = CM_letter_count(idxLetter('X'),idxLetter('X')) - 1;
CM_letter_count(idxLetter('X'),idxLetter('Y')) = CM_letter_count(idxLetter('X'),idxLetter('Y')) + 1;

CM_letter_count(idxLetter('A'),idxLetter('A')) = CM_letter_count(idxLetter('A'),idxLetter('A')) - 1;
CM_letter_count(idxLetter('A'),idxLetter('H')) = CM_letter_count(idxLetter('A'),idxLetter('H')) + 1;

%% Participant 3
CM_letter_count(idxLetter('I'),idxLetter('I')) = CM_letter_count(idxLetter('I'),idxLetter('I')) - 1;
CM_letter_count(idxLetter('I'),idxLetter('Z')) = CM_letter_count(idxLetter('I'),idxLetter('Z')) + 1;

%% Participant 4
CM_letter_count(idxLetter('T'),idxLetter('T')) = CM_letter_count(idxLetter('T'),idxLetter('T')) - 1;
CM_letter_count(idxLetter('T'),idxLetter('Y')) = CM_letter_count(idxLetter('T'),idxLetter('Y')) + 1;

CM_letter_count(idxLetter('U'),idxLetter('U')) = CM_letter_count(idxLetter('U'),idxLetter('U')) - 1;
CM_letter_count(idxLetter('U'),idxLetter('V')) = CM_letter_count(idxLetter('U'),idxLetter('V')) + 1;

%% Participant 5
CM_letter_count(idxLetter('H'),idxLetter('H')) = CM_letter_count(idxLetter('H'),idxLetter('H')) - 1;
CM_letter_count(idxLetter('H'),idxLetter('N')) = CM_letter_count(idxLetter('H'),idxLetter('N')) + 1;

%% Accuracy
letter_correct = sum(diag(CM_letter_count));
letter_total = N_letter * nRep;
letter_accuracy = letter_correct / letter_total * 100;

fprintf('Letter Accuracy = %.2f%%\n', letter_accuracy);

%% Export TXT
fid = fopen('Letter_Recognition_Results.txt','w');

fprintf(fid,'Letter Recognition Results\n');
fprintf(fid,'==========================\n\n');
fprintf(fid,'Overall Accuracy = %.2f%%\n\n', letter_accuracy);

participants_letter = {P1_letter, P2_letter, P3_letter, P4_letter, P5_letter};

for p = 1:length(participants_letter)

    fprintf(fid,'Participant %d\n',p);
    fprintf(fid,'---------------------\n');

    for i = 1:length(participants_letter{p})
        fprintf(fid,'%s\n', participants_letter{p}{i});
    end

    fprintf(fid,'\n');
end

fclose(fid);

%% Plot letter confusion matrix
plotConfusionMatrixCompact( ...
    CM_letter_count, ...
    nRep, ...
    plotMode, ...
    {'A','Z'}, ...
    'Ground Truth (A–Z)', ...
    'Recognized (A–Z)', ...
    sprintf('Letter Recognition (%.2f%%)', letter_accuracy), ...
    [200 150 520 450] ...
);


%% ============================================================
%  Part 2: Digit Recognition Confusion Matrix
%% ============================================================
digitsLabel = cellstr(char('0':'9')');
N_digit = 10;

CM_digit_count = eye(N_digit) * nRep;
idxDigit = @(c) double(c) - double('0') + 1;

%% Participant records
P1_digit = {
'9 -> 5'
'4 -> 6'
};

P2_digit = {
'8 -> 2'
'7 -> 1'
};

P3_digit = {
'2 -> 7'
};

P4_digit = {
'9 -> 5'
};

P5_digit = {
'5 -> 4'
};

%% Participant 1
CM_digit_count(idxDigit('9'),idxDigit('9')) = CM_digit_count(idxDigit('9'),idxDigit('9')) - 1;
CM_digit_count(idxDigit('9'),idxDigit('5')) = CM_digit_count(idxDigit('9'),idxDigit('5')) + 1;

CM_digit_count(idxDigit('4'),idxDigit('4')) = CM_digit_count(idxDigit('4'),idxDigit('4')) - 1;
CM_digit_count(idxDigit('4'),idxDigit('6')) = CM_digit_count(idxDigit('4'),idxDigit('6')) + 1;

%% Participant 2
CM_digit_count(idxDigit('8'),idxDigit('8')) = CM_digit_count(idxDigit('8'),idxDigit('8')) - 1;
CM_digit_count(idxDigit('8'),idxDigit('2')) = CM_digit_count(idxDigit('8'),idxDigit('2')) + 1;

CM_digit_count(idxDigit('7'),idxDigit('7')) = CM_digit_count(idxDigit('7'),idxDigit('7')) - 1;
CM_digit_count(idxDigit('7'),idxDigit('1')) = CM_digit_count(idxDigit('7'),idxDigit('1')) + 1;

%% Participant 3
CM_digit_count(idxDigit('2'),idxDigit('2')) = CM_digit_count(idxDigit('2'),idxDigit('2')) - 1;
CM_digit_count(idxDigit('2'),idxDigit('7')) = CM_digit_count(idxDigit('2'),idxDigit('7')) + 1;

%% Participant 4
CM_digit_count(idxDigit('9'),idxDigit('9')) = CM_digit_count(idxDigit('9'),idxDigit('9')) - 1;
CM_digit_count(idxDigit('9'),idxDigit('5')) = CM_digit_count(idxDigit('9'),idxDigit('5')) + 1;

%% Participant 5
CM_digit_count(idxDigit('5'),idxDigit('5')) = CM_digit_count(idxDigit('5'),idxDigit('5')) - 1;
CM_digit_count(idxDigit('5'),idxDigit('4')) = CM_digit_count(idxDigit('5'),idxDigit('4')) + 1;

%% Accuracy
digit_correct = sum(diag(CM_digit_count));
digit_total = N_digit * nRep;
digit_accuracy = digit_correct / digit_total * 100;

fprintf('Digit Accuracy = %.2f%%\n', digit_accuracy);

%% Export TXT
fid = fopen('Digit_Recognition_Results.txt','w');

fprintf(fid,'Digit Recognition Results\n');
fprintf(fid,'==========================\n\n');
fprintf(fid,'Overall Accuracy = %.2f%%\n\n', digit_accuracy);

participants_digit = {P1_digit, P2_digit, P3_digit, P4_digit, P5_digit};

for p = 1:length(participants_digit)

    fprintf(fid,'Participant %d\n',p);
    fprintf(fid,'---------------------\n');

    for i = 1:length(participants_digit{p})
        fprintf(fid,'%s\n', participants_digit{p}{i});
    end

    fprintf(fid,'\n');
end

fclose(fid);

%% Plot digit confusion matrix
plotConfusionMatrixCompact( ...
    CM_digit_count, ...
    nRep, ...
    plotMode, ...
    {'0','9'}, ...
    'Ground Truth (0–9)', ...
    'Recognized (0–9)', ...
    sprintf('Digit Recognition (%.2f%%)', digit_accuracy), ...
    [760 150 520 450] ...
);


%% ============================================================
%  Local function
%% ============================================================
function plotConfusionMatrixCompact(CM_count, nRep, plotMode, edgeLabels, yLabelText, xLabelText, titleText, figPos)

    figure('Color','w','Position',figPos);

    switch lower(plotMode)
        case 'rate'
            CM_plot = CM_count / nRep * 100;
            colorRange = [0 100];
            colorbarText = 'Response proportion (%)';

        case 'count'
            CM_plot = CM_count;
            colorRange = [0 nRep];
            colorbarText = 'Count';

        otherwise
            error('plotMode must be either ''rate'' or ''count''.');
    end

    imagesc(CM_plot);
    axis square;

    %% Deep blue colormap (no yellow)
    blueMap = [
    0.95 0.97 1.00
    0.85 0.90 1.00
    0.70 0.82 0.99
    0.52 0.70 0.94
    0.30 0.50 0.85
    0.12 0.30 0.65
    0.03 0.12 0.40];

    blueMap = interp1(linspace(0,1,size(blueMap,1)), ...
                      blueMap, ...
                      linspace(0,1,256));

    colormap(blueMap);

    caxis(colorRange);

    cb = colorbar;
    cb.Label.String = colorbarText;

    if strcmpi(plotMode,'count')
        cb.Ticks = 0:nRep;        % 0,1,2,3,4,5
    elseif strcmpi(plotMode,'rate')
        cb.Ticks = 0:20:100;      % 0,20,40,60,80,100
    end

    %% Only show boundary labels
    N = size(CM_count,1);

    xticks([1 N]);
    yticks([1 N]);

    xticklabels(edgeLabels);
    yticklabels(edgeLabels);

    xlabel(xLabelText);
    ylabel(yLabelText);

    title(titleText, ...
        'FontSize',12, ...
        'FontWeight','bold');

    set(gca,'FontSize',10,'LineWidth',1);

    %% Grid
    hold on

    for k = 0.5:1:N+0.5

        plot([0.5 N+0.5],[k k], ...
            'Color',[0.15 0.15 0.15], ...
            'LineWidth',0.3);

        plot([k k],[0.5 N+0.5], ...
            'Color',[0.15 0.15 0.15], ...
            'LineWidth',0.3);

    end

    hold off
    box on

end