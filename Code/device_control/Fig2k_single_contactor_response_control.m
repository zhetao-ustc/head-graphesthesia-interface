classdef Fig2k_single_contactor_response_control < matlab.apps.AppBase
    % SingleContactResponseApp
    % 独立单触点响应测�? App：一个串口同时负责发送触点指令和接收传感器数据�??
    % 当前默认触点：第1排第5列�?�指令格式沿用原头盔程序�?42字节帧，首字节CC，末字节FE，触点字�?=1/2/3�?

    properties (Access = public)
        UIFigure matlab.ui.Figure

        % Panels
        SerialPanel matlab.ui.container.Panel
        ParamPanel matlab.ui.container.Panel
        SendPanel matlab.ui.container.Panel
        ReceivePanel matlab.ui.container.Panel
        LogPanel matlab.ui.container.Panel

        % Serial UI
        PortDropDown matlab.ui.control.DropDown
        RefreshPortButton matlab.ui.control.Button
        BaudRateDropDown matlab.ui.control.DropDown
        StopBitsDropDown matlab.ui.control.DropDown
        ParityDropDown matlab.ui.control.DropDown
        TimeoutField matlab.ui.control.NumericEditField
        ReceiveModeDropDown matlab.ui.control.DropDown
        TerminatorDropDown matlab.ui.control.DropDown
        FrameLengthField matlab.ui.control.NumericEditField
        OpenSerialButton matlab.ui.control.Button
        SerialLamp matlab.ui.control.Lamp
        SerialStatusLabel matlab.ui.control.Label

        % Params UI
        RowField matlab.ui.control.NumericEditField
        ColField matlab.ui.control.NumericEditField
        ActivateTimeField matlab.ui.control.NumericEditField
        ResetTimeField matlab.ui.control.NumericEditField
        WaitAfterActivateField matlab.ui.control.NumericEditField
        WaitAfterResetField matlab.ui.control.NumericEditField
        CycleField matlab.ui.control.NumericEditField
        TimerPeriodField matlab.ui.control.NumericEditField
        SaveDirField matlab.ui.control.EditField
        ChooseSaveDirButton matlab.ui.control.Button
        FilePrefixField matlab.ui.control.EditField

        % Send UI
        StartTestButton matlab.ui.control.Button
        StopTestButton matlab.ui.control.Button
        ActivateOnceButton matlab.ui.control.Button
        ResetOnceButton matlab.ui.control.Button
        StopAllButton matlab.ui.control.Button
        ManualHexField matlab.ui.control.EditField
        ManualHexSendButton matlab.ui.control.Button
        ClearSendLogButton matlab.ui.control.Button
        SaveLogButton matlab.ui.control.Button

        % Receive UI
        ReceiveTextArea matlab.ui.control.TextArea
        ClearReceiveButton matlab.ui.control.Button
        CommandTextArea matlab.ui.control.TextArea

        % Log UI
        StatusLabel matlab.ui.control.Label
        LastFileLabel matlab.ui.control.Label
    end

    properties (Access = private)
        SerialObj = []
        TestTimer = []
        IsRunning logical = false

        T0 = []
        Phase double = 0
        PhaseStartTime double = 0
        CurrentCycle double = 0
        TotalCycles double = 0

        CommandLog cell = cell(0, 11)
        SensorLog cell = cell(0, 7)
        CommandIndex double = 0
        SensorIndex double = 0
        ReceiveBuffer uint8 = uint8([])
        LastSavedFile char = ''
        MaxDisplayLines double = 300
    end

    methods (Access = private)

        function createComponents(app)
            app.UIFigure = uifigure('Visible', 'off');
            app.UIFigure.Name = '单触点响应测�? - 42字节HEX单串口版';
            app.UIFigure.Position = [100 100 1160 720];
            app.UIFigure.CloseRequestFcn = @(src,event) closeApp(app);

            main = uigridlayout(app.UIFigure, [4 2]);
            main.RowHeight = {115, 205, '1x', 34};
            main.ColumnWidth = {430, '1x'};
            main.Padding = [10 10 10 10];
            main.RowSpacing = 8;
            main.ColumnSpacing = 8;

            %% 串口设置
            app.SerialPanel = uipanel(main);
            app.SerialPanel.Title = '串口设置（单串口：发送指�? + 接收传感器）';
            app.SerialPanel.FontWeight = 'bold';
            app.SerialPanel.Layout.Row = 1;
            app.SerialPanel.Layout.Column = [1 2];

            sg = uigridlayout(app.SerialPanel, [2 12]);
            sg.RowHeight = {30, 30};
            sg.ColumnWidth = {55, 120, 65, 85, 65, 70, 55, 70, 70, 105, 75, '1x'};
            sg.Padding = [8 8 8 8];

            uilabel(sg, 'Text', '端口', 'HorizontalAlignment', 'right');
            app.PortDropDown = uidropdown(sg);
            app.RefreshPortButton = uibutton(sg, 'push', 'Text', '刷新', 'ButtonPushedFcn', @(btn,event) refreshPorts(app));
            uilabel(sg, 'Text', '波特�?', 'HorizontalAlignment', 'right');
            app.BaudRateDropDown = uidropdown(sg, 'Items', {'9600','19200','38400','57600','115200','230400','460800','921600'}, 'Value', '115200');
            uilabel(sg, 'Text', '停止�?', 'HorizontalAlignment', 'right');
            app.StopBitsDropDown = uidropdown(sg, 'Items', {'1','1.5','2'}, 'Value', '1');
            uilabel(sg, 'Text', '校验', 'HorizontalAlignment', 'right');
            app.ParityDropDown = uidropdown(sg, 'Items', {'none','even','odd'}, 'Value', 'none');
            uilabel(sg, 'Text', '超时(s)', 'HorizontalAlignment', 'right');
            app.TimeoutField = uieditfield(sg, 'numeric', 'Value', 0.1);
            app.OpenSerialButton = uibutton(sg, 'push', 'Text', '打开串口', 'FontWeight', 'bold', 'ButtonPushedFcn', @(btn,event) toggleSerial(app));

            uilabel(sg, 'Text', '接收模式', 'HorizontalAlignment', 'right');
            app.ReceiveModeDropDown = uidropdown(sg, 'Items', {'42字节HEX�?(0D0A结尾)', '固定字节�?', '任意字节'}, 'Value', '42字节HEX�?(0D0A结尾)', 'ValueChangedFcn', @(dd,event) receiveModeChanged(app));
            uilabel(sg, 'Text', '换行�?', 'HorizontalAlignment', 'right');
            app.TerminatorDropDown = uidropdown(sg, 'Items', {'CR/LF','LF','CR'}, 'Value', 'CR/LF', 'ValueChangedFcn', @(dd,event) reconfigureCallback(app));
            uilabel(sg, 'Text', '帧长', 'HorizontalAlignment', 'right');
            app.FrameLengthField = uieditfield(sg, 'numeric', 'Value', 42);
            app.FrameLengthField.ValueDisplayFormat = '%.0f';
            app.FrameLengthField.ValueChangedFcn = @(fld,event) reconfigureCallback(app);
            app.SerialLamp = uilamp(sg, 'Color', [0.8 0 0]);
            app.SerialStatusLabel = uilabel(sg, 'Text', '串口未打�?');
            app.SerialStatusLabel.Layout.Column = [8 12];

            %% 参数设置
            app.ParamPanel = uipanel(main);
            app.ParamPanel.Title = '测试参数';
            app.ParamPanel.FontWeight = 'bold';
            app.ParamPanel.Layout.Row = 2;
            app.ParamPanel.Layout.Column = 1;

            pg = uigridlayout(app.ParamPanel, [7 4]);
            pg.RowHeight = {27,27,27,27,27,27,27};
            pg.ColumnWidth = {100, 80, 105, '1x'};
            pg.Padding = [8 8 8 8];

            uilabel(pg, 'Text', '触点�?', 'HorizontalAlignment', 'right');
            app.RowField = uieditfield(pg, 'numeric', 'Value', 1);
            app.RowField.ValueDisplayFormat = '%.0f';
            uilabel(pg, 'Text', '触点�?', 'HorizontalAlignment', 'right');
            app.ColField = uieditfield(pg, 'numeric', 'Value', 5);
            app.ColField.ValueDisplayFormat = '%.0f';

            uilabel(pg, 'Text', '�?活加�?(s)', 'HorizontalAlignment', 'right');
            app.ActivateTimeField = uieditfield(pg, 'numeric', 'Value', 0.4);
            uilabel(pg, 'Text', '复位加热(s)', 'HorizontalAlignment', 'right');
            app.ResetTimeField = uieditfield(pg, 'numeric', 'Value', 0.4);

            uilabel(pg, 'Text', '�?活后等待(s)', 'HorizontalAlignment', 'right');
            app.WaitAfterActivateField = uieditfield(pg, 'numeric', 'Value', 4.6);
            uilabel(pg, 'Text', '复位后等�?(s)', 'HorizontalAlignment', 'right');
            app.WaitAfterResetField = uieditfield(pg, 'numeric', 'Value', 4.6);

            uilabel(pg, 'Text', '循环次数', 'HorizontalAlignment', 'right');
            app.CycleField = uieditfield(pg, 'numeric', 'Value', 10);
            app.CycleField.ValueDisplayFormat = '%.0f';
            uilabel(pg, 'Text', '定时器周�?(s)', 'HorizontalAlignment', 'right');
            app.TimerPeriodField = uieditfield(pg, 'numeric', 'Value', 0.01);

            uilabel(pg, 'Text', '文件前缀', 'HorizontalAlignment', 'right');
            app.FilePrefixField = uieditfield(pg, 'text', 'Value', 'single_contact_R1C5');
            app.FilePrefixField.Layout.Column = [2 4];

            uilabel(pg, 'Text', '保存文件�?', 'HorizontalAlignment', 'right');
            app.SaveDirField = uieditfield(pg, 'text', 'Value', pwd);
            app.SaveDirField.Layout.Column = [2 3];
            app.ChooseSaveDirButton = uibutton(pg, 'push', 'Text', '选择', 'ButtonPushedFcn', @(btn,event) chooseSaveDir(app));

            note = uilabel(pg, 'Text', '指令码：3=�?�?/下压�?2=复位/上拉�?1=停止；默认第1排第5列�??', 'FontColor', [0.25 0.25 0.25]);
            note.Layout.Column = [1 4];

            %% 发�?�界�?
            app.SendPanel = uipanel(main);
            app.SendPanel.Title = '发�?�控�?';
            app.SendPanel.FontWeight = 'bold';
            app.SendPanel.Layout.Row = 2;
            app.SendPanel.Layout.Column = 2;

            sendg = uigridlayout(app.SendPanel, [5 6]);
            sendg.RowHeight = {38, 38, 30, '1x', 28};
            sendg.ColumnWidth = {110, 110, 110, 110, 110, '1x'};
            sendg.Padding = [8 8 8 8];

            app.StartTestButton = uibutton(sendg, 'push', 'Text', '�?始循环测�?', 'FontWeight', 'bold', 'FontSize', 14, 'ButtonPushedFcn', @(btn,event) startTest(app));
            app.StartTestButton.Layout.Column = [1 2];
            app.StopTestButton = uibutton(sendg, 'push', 'Text', '停止并保�?', 'FontWeight', 'bold', 'FontSize', 14, 'ButtonPushedFcn', @(btn,event) stopTest(app, true, '用户停止'));
            app.StopTestButton.Layout.Column = [3 4];
            app.SaveLogButton = uibutton(sendg, 'push', 'Text', '保存当前日志', 'ButtonPushedFcn', @(btn,event) saveCurrentLog(app));
            app.SaveLogButton.Layout.Column = [5 6];

            app.ActivateOnceButton = uibutton(sendg, 'push', 'Text', '单次�?�?', 'ButtonPushedFcn', @(btn,event) sendManualContactCommand(app, 'activate'));
            app.ResetOnceButton = uibutton(sendg, 'push', 'Text', '单次复位', 'ButtonPushedFcn', @(btn,event) sendManualContactCommand(app, 'reset'));
            app.StopAllButton = uibutton(sendg, 'push', 'Text', '全部停止', 'FontWeight', 'bold', 'ButtonPushedFcn', @(btn,event) sendManualContactCommand(app, 'stop_all'));
            app.ClearSendLogButton = uibutton(sendg, 'push', 'Text', '清空发�?�记�?', 'ButtonPushedFcn', @(btn,event) clearCommandDisplay(app));
            emptyLabel = uilabel(sendg, 'Text', '');
            emptyLabel.Layout.Column = [5 6];

            uilabel(sendg, 'Text', '手动HEX', 'HorizontalAlignment', 'right');
            app.ManualHexField = uieditfield(sendg, 'text');
            app.ManualHexField.Layout.Column = [2 5];
            app.ManualHexField.Value = 'CC 01 01 01 01 03 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 01 FE';
            app.ManualHexSendButton = uibutton(sendg, 'push', 'Text', '发�?�HEX', 'ButtonPushedFcn', @(btn,event) sendManualHex(app));

            app.CommandTextArea = uitextarea(sendg, 'Editable', 'off');
            app.CommandTextArea.Layout.Row = 4;
            app.CommandTextArea.Layout.Column = [1 6];
            app.CommandTextArea.Value = {'发�?�指令帧会显示在这里（每次发送一行说�? + �?行HEX帧）'};

            small = uilabel(sendg, 'Text', '循环测试结束或手动停止后会自动保存txt；接收和发�?�都来自同一个串口时间基准�??', 'FontColor', [0.25 0.25 0.25]);
            small.Layout.Row = 5;
            small.Layout.Column = [1 6];

            %% 接收界面
            app.ReceivePanel = uipanel(main);
            app.ReceivePanel.Title = '接收界面 / 传感器数�?';
            app.ReceivePanel.FontWeight = 'bold';
            app.ReceivePanel.Layout.Row = 3;
            app.ReceivePanel.Layout.Column = [1 2];

            rg = uigridlayout(app.ReceivePanel, [2 1]);
            rg.RowHeight = {'1x', 34};
            rg.Padding = [8 8 8 8];

            app.ReceiveTextArea = uitextarea(rg, 'Editable', 'off');
            app.ReceiveTextArea.Value = {'接收数据会显示在这里'};

            bottom = uigridlayout(rg, [1 4]);
            bottom.ColumnWidth = {150, 150, '1x', 240};
            app.ClearReceiveButton = uibutton(bottom, 'push', 'Text', '清空接收', 'ButtonPushedFcn', @(btn,event) clearReceiveDisplay(app));
            uibutton(bottom, 'push', 'Text', '清空日志', 'ButtonPushedFcn', @(btn,event) clearAllLogs(app));
            app.LastFileLabel = uilabel(bottom, 'Text', '尚未保存文件');
            app.StatusLabel = uilabel(bottom, 'Text', '状�?�：等待打开串口', 'HorizontalAlignment', 'right');
            app.StatusLabel.FontSize = 12;

            %% 底部状�??
            app.LogPanel = uipanel(main);
            app.LogPanel.BorderType = 'none';
            app.LogPanel.Layout.Row = 4;
            app.LogPanel.Layout.Column = [1 2];
            footer = uigridlayout(app.LogPanel, [1 1]);
            footer.Padding = [0 0 0 0];
            uilabel(footer, 'Text', '流程：�?�串口→打开串口→设参数→开始循环测试；传感器按42字节HEX帧记录，帧尾0D 0A；发�?/接收时间均保存到txt�?', 'FontColor', [0.2 0.2 0.2]);

            refreshPorts(app);
            receiveModeChanged(app);
            app.UIFigure.Visible = 'on';
        end

        function refreshPorts(app)
            ports = serialportlist('available');
            if isempty(ports)
                app.PortDropDown.Items = {'无可用串�?'};
                app.PortDropDown.Value = '无可用串�?';
            else
                app.PortDropDown.Items = cellstr(ports);
                app.PortDropDown.Value = char(ports(1));
            end
        end

        function receiveModeChanged(app)
            mode = string(app.ReceiveModeDropDown.Value);
            if mode == "42字节HEX�?(0D0A结尾)"
                app.TerminatorDropDown.Enable = 'off';
                app.FrameLengthField.Enable = 'on';
                app.FrameLengthField.Value = 42;
            elseif mode == "固定字节�?"
                app.TerminatorDropDown.Enable = 'off';
                app.FrameLengthField.Enable = 'on';
            else
                app.TerminatorDropDown.Enable = 'off';
                app.FrameLengthField.Enable = 'off';
            end
            reconfigureCallback(app);
        end

        function toggleSerial(app)
            if isempty(app.SerialObj) || ~isvalid(app.SerialObj)
                openSerial(app);
            else
                closeSerial(app);
            end
        end

        function openSerial(app)
            try
                port = app.PortDropDown.Value;
                if strcmp(port, '无可用串�?')
                    uialert(app.UIFigure, '没有可用串口。请连接硬件后点击刷新�??', '串口错误');
                    return;
                end
                baud = str2double(app.BaudRateDropDown.Value);
                stopBits = str2double(app.StopBitsDropDown.Value);
                parity = app.ParityDropDown.Value;
                timeout = max(0.01, app.TimeoutField.Value);

                app.SerialObj = serialport(port, baud, 'StopBits', stopBits, 'Parity', parity, 'Timeout', timeout);
                flush(app.SerialObj);
                app.ReceiveBuffer = uint8([]);
                reconfigureCallback(app);

                app.SerialLamp.Color = [0 0.75 0];
                app.OpenSerialButton.Text = '关闭串口';
                app.SerialStatusLabel.Text = sprintf('已打�?�?%s, %d bps', port, baud);
                app.StatusLabel.Text = '状�?�：串口已打�?';
                appendReceiveLine(app, sprintf('[%s] 串口已打�?�?%s, %d bps', nowString(app), port, baud));
            catch ME
                app.SerialObj = [];
                app.SerialLamp.Color = [0.8 0 0];
                app.OpenSerialButton.Text = '打开串口';
                uialert(app.UIFigure, ['串口打开失败�?' ME.message], '串口错误');
            end
        end

        function closeSerial(app)
            try
                if app.IsRunning
                    stopTest(app, true, '关闭串口时停�?');
                end
                if ~isempty(app.SerialObj) && isvalid(app.SerialObj)
                    configureCallback(app.SerialObj, 'off');
                    flush(app.SerialObj);
                    delete(app.SerialObj);
                end
            catch
            end
            app.SerialObj = [];
            app.SerialLamp.Color = [0.8 0 0];
            app.OpenSerialButton.Text = '打开串口';
            app.SerialStatusLabel.Text = '串口未打�?';
            app.StatusLabel.Text = '状�?�：串口已关�?';
        end

        function reconfigureCallback(app)
            if isempty(app.SerialObj) || ~isvalid(app.SerialObj)
                return;
            end
            try
                configureCallback(app.SerialObj, 'off');
                mode = string(app.ReceiveModeDropDown.Value);
                if mode == "42字节HEX�?(0D0A结尾)"
                    app.FrameLengthField.Value = 42;
                    app.ReceiveBuffer = uint8([]);
                    configureCallback(app.SerialObj, 'byte', 42, @(src,event) serialCallback(app, src, event));
                elseif mode == "固定字节�?"
                    frameLen = max(1, round(app.FrameLengthField.Value));
                    app.FrameLengthField.Value = frameLen;
                    configureCallback(app.SerialObj, 'byte', frameLen, @(src,event) serialCallback(app, src, event));
                else
                    configureCallback(app.SerialObj, 'byte', 1, @(src,event) serialCallback(app, src, event));
                end
            catch ME
                appendReceiveLine(app, ['[回调配置失败] ' ME.message]);
            end
        end

        function serialCallback(app, src, ~)
            try
                if isempty(app.T0)
                    app.T0 = tic;
                end
                mode = string(app.ReceiveModeDropDown.Value);

                if mode == "42字节HEX�?(0D0A结尾)"
                    n = src.NumBytesAvailable;
                    if n <= 0
                        return;
                    end
                    bytes = read(src, n, 'uint8');
                    processHex42SensorBytes(app, bytes);

                elseif mode == "固定字节�?"
                    frameLen = max(1, round(app.FrameLengthField.Value));
                    while src.NumBytesAvailable >= frameLen
                        bytes = read(src, frameLen, 'uint8');
                        rawLine = ['HEX:' bytesToHex(app, bytes)];
                        values = double(bytes);
                        recordSensor(app, rawLine, values, sprintf('byte_frame_%d', frameLen));
                    end

                else
                    n = src.NumBytesAvailable;
                    if n <= 0
                        return;
                    end
                    bytes = read(src, n, 'uint8');
                    rawLine = ['HEX:' bytesToHex(app, bytes)];
                    values = double(bytes);
                    recordSensor(app, rawLine, values, 'bytes');
                end
            catch ME
                appendReceiveLine(app, ['[接收错误] ' ME.message]);
            end
        end


        function processHex42SensorBytes(app, bytes)
            % 传感器数据帧�?42个uint8字节，最后两个字节为0D 0A�?
            % 使用0D 0A同步帧尾；如果前面有残留/错位字节，自动丢弃，取帧尾前42字节作为�?帧�??
            bytes = uint8(bytes(:).');
            app.ReceiveBuffer = [app.ReceiveBuffer bytes];
            frameLen = 42;

            while numel(app.ReceiveBuffer) >= 2
                buf = app.ReceiveBuffer;
                endIdxList = find(buf(1:end-1) == uint8(13) & buf(2:end) == uint8(10), 1, 'first');
                if isempty(endIdxList)
                    % 防止异常数据无限堆积：保留最�?41字节，用于等待下�?�?0D 0A�?
                    if numel(app.ReceiveBuffer) > 4 * frameLen
                        app.ReceiveBuffer = app.ReceiveBuffer(end-frameLen+2:end);
                    end
                    break;
                end

                endIdx = endIdxList + 1; % 指向0A
                if endIdx < frameLen
                    % 这一段不�?42字节，不是完整传感器帧，丢弃�?0A�?
                    discarded = app.ReceiveBuffer(1:endIdx);
                    appendReceiveLine(app, sprintf('[帧同步] 丢弃不足42字节数据�?%s', bytesToHex(app, discarded)));
                    app.ReceiveBuffer = app.ReceiveBuffer(endIdx+1:end);
                    continue;
                end

                frameStart = endIdx - frameLen + 1;
                if frameStart > 1
                    discarded = app.ReceiveBuffer(1:frameStart-1);
                    appendReceiveLine(app, sprintf('[帧同步] 丢弃帧前错位数据�?%s', bytesToHex(app, discarded)));
                end

                frame = app.ReceiveBuffer(frameStart:endIdx);
                app.ReceiveBuffer = app.ReceiveBuffer(endIdx+1:end);

                rawLine = ['HEX:' bytesToHex(app, frame)];
                values = double(frame);
                recordSensor(app, rawLine, values, 'hex42_crlf');
            end
        end

        function values = parseNumericValues(~, rawLine)
            values = [];
            txt = char(rawLine);
            txt = strrep(txt, ',', ' ');
            txt = strrep(txt, ';', ' ');
            parts = regexp(strtrim(txt), '\s+', 'split');
            for k = 1:numel(parts)
                if isempty(parts{k})
                    continue;
                end
                v = str2double(parts{k});
                if ~isnan(v)
                    values(end+1) = v; %#ok<AGROW>
                end
            end
        end

        function startTest(app)
            try
                requireOpenSerial(app);
                stopTimerOnly(app);
                clearAllLogs(app);
                app.ReceiveBuffer = uint8([]);
                if ~isempty(app.SerialObj) && isvalid(app.SerialObj)
                    flush(app.SerialObj);
                end

                normalizeParams(app);
                app.IsRunning = true;
                app.T0 = tic;
                app.Phase = 1;
                app.PhaseStartTime = 0;
                app.CurrentCycle = 1;
                app.TotalCycles = round(app.CycleField.Value);
                app.LastSavedFile = '';
                app.LastFileLabel.Text = '测试中，尚未保存';

                appendCommandLine(app, sprintf('[%s] �?始循环测试：�?%d�?', nowString(app), app.TotalCycles));
                app.StatusLabel.Text = sprintf('状�?�：�?%d/%d�? �?活中', app.CurrentCycle, app.TotalCycles);

                sendContactCommand(app, 'activate', app.CurrentCycle, 'cycle_activate');
                app.PhaseStartTime = toc(app.T0);

                period = max(0.005, app.TimerPeriodField.Value);
                app.TestTimer = timer('ExecutionMode', 'fixedSpacing', ...
                    'Period', period, ...
                    'TimerFcn', @(~,~) testTimerFcn(app), ...
                    'Name', 'SingleContactResponseTimer');
                start(app.TestTimer);
            catch ME
                app.IsRunning = false;
                stopTimerOnly(app);
                uialert(app.UIFigure, ['测试启动失败�?' ME.message], '错误');
            end
        end

        function testTimerFcn(app)
            if ~app.IsRunning
                return;
            end
            try
                t = toc(app.T0);
                activateTime = max(0.001, app.ActivateTimeField.Value);
                resetTime = max(0.001, app.ResetTimeField.Value);
                waitA = max(0, app.WaitAfterActivateField.Value);
                waitR = max(0, app.WaitAfterResetField.Value);

                switch app.Phase
                    case 1 % �?活加热中
                        if t - app.PhaseStartTime >= activateTime
                            sendContactCommand(app, 'stop', app.CurrentCycle, 'stop_after_activate');
                            app.Phase = 2;
                            app.PhaseStartTime = t;
                            app.StatusLabel.Text = sprintf('状�?�：�?%d/%d�? �?活后等待', app.CurrentCycle, app.TotalCycles);
                        end
                    case 2 % �?活后等待
                        if t - app.PhaseStartTime >= waitA
                            sendContactCommand(app, 'reset', app.CurrentCycle, 'cycle_reset');
                            app.Phase = 3;
                            app.PhaseStartTime = t;
                            app.StatusLabel.Text = sprintf('状�?�：�?%d/%d�? 复位�?', app.CurrentCycle, app.TotalCycles);
                        end
                    case 3 % 复位加热�?
                        if t - app.PhaseStartTime >= resetTime
                            sendContactCommand(app, 'stop', app.CurrentCycle, 'stop_after_reset');
                            app.Phase = 4;
                            app.PhaseStartTime = t;
                            app.StatusLabel.Text = sprintf('状�?�：�?%d/%d�? 复位后等�?', app.CurrentCycle, app.TotalCycles);
                        end
                    case 4 % 复位后等�?
                        if t - app.PhaseStartTime >= waitR
                            if app.CurrentCycle >= app.TotalCycles
                                stopTest(app, true, '测试完成');
                            else
                                app.CurrentCycle = app.CurrentCycle + 1;
                                sendContactCommand(app, 'activate', app.CurrentCycle, 'cycle_activate');
                                app.Phase = 1;
                                app.PhaseStartTime = t;
                                app.StatusLabel.Text = sprintf('状�?�：�?%d/%d�? �?活中', app.CurrentCycle, app.TotalCycles);
                            end
                        end
                end
            catch ME
                stopTest(app, true, ['出错停止�?' ME.message]);
            end
        end

        function stopTest(app, doSave, reason)
            if nargin < 2
                doSave = true;
            end
            if nargin < 3
                reason = '停止';
            end
            try
                stopTimerOnly(app);
                if ~isempty(app.SerialObj) && isvalid(app.SerialObj)
                    sendContactCommand(app, 'stop_all', max(0, app.CurrentCycle), 'stop_all');
                end
            catch ME
                appendCommandLine(app, ['[停止指令失败] ' ME.message]);
            end
            app.IsRunning = false;
            app.Phase = 0;
            app.StatusLabel.Text = ['状�?�：' reason];
            appendCommandLine(app, sprintf('[%s] %s', nowString(app), reason));
            if doSave
                saveCurrentLog(app);
            end
        end

        function stopTimerOnly(app)
            try
                if ~isempty(app.TestTimer) && isvalid(app.TestTimer)
                    stop(app.TestTimer);
                    delete(app.TestTimer);
                end
            catch
            end
            app.TestTimer = [];
        end

        function sendManualContactCommand(app, action)
            try
                requireOpenSerial(app);
                if isempty(app.T0)
                    app.T0 = tic;
                end
                switch action
                    case 'activate'
                        phaseLabel = 'manual_activate';
                    case 'reset'
                        phaseLabel = 'manual_reset';
                    otherwise
                        phaseLabel = 'manual_stop_all';
                end
                sendContactCommand(app, action, max(0, app.CurrentCycle), phaseLabel);
            catch ME
                uialert(app.UIFigure, ME.message, '发�?�错�?');
            end
        end

        function sendContactCommand(app, action, cycleIndex, phaseLabel)
            [cmd, row, col, pos, code] = makeCommand(app, action);
            if isempty(app.T0)
                app.T0 = tic;
            end

            tSend = toc(app.T0);
            absTime = nowString(app);
            write(app.SerialObj, cmd, 'uint8');
            tDone = toc(app.T0);
            hexStr = bytesToHex(app, cmd);

            app.CommandIndex = app.CommandIndex + 1;
            app.CommandLog(end+1,:) = {app.CommandIndex, tSend, tDone, absTime, cycleIndex, phaseLabel, row, col, pos, code, hexStr};
            appendCommandLine(app, sprintf('#%04d  t=%.6f s  cycle=%d  %s  R%dC%d pos=%d code=%d', ...
                app.CommandIndex, tSend, cycleIndex, phaseLabel, row, col, pos, code));
            appendCommandLine(app, sprintf('    HEX: %s', hexStr));
        end

        function [cmd, row, col, pos, code] = makeCommand(app, action)
            row = min(8, max(1, round(app.RowField.Value)));
            col = min(5, max(1, round(app.ColField.Value)));
            app.RowField.Value = row;
            app.ColField.Value = col;
            pos = (row - 1) * 5 + col; % �?1排第5�? = 5

            cmd = uint8(ones(1, 42));
            cmd(1) = uint8(hex2dec('CC'));
            cmd(42) = uint8(hex2dec('FE'));

            switch action
                case 'activate'
                    code = 3;
                    cmd(pos + 1) = uint8(code);
                case 'reset'
                    code = 2;
                    cmd(pos + 1) = uint8(code);
                otherwise
                    code = 1;
                    % 全部停止或该触点停止：整帧默认全1即可
                    cmd(pos + 1) = uint8(code);
            end
        end

        function sendManualHex(app)
            try
                requireOpenSerial(app);
                if isempty(app.T0)
                    app.T0 = tic;
                end
                hexText = strtrim(app.ManualHexField.Value);
                hexText = regexprep(hexText, '0x', '', 'ignorecase');
                hexText = regexprep(hexText, '[,;\s]+', ' ');
                parts = regexp(hexText, '\s+', 'split');
                parts = parts(~cellfun('isempty', parts));
                data = zeros(1, numel(parts), 'uint8');
                for k = 1:numel(parts)
                    data(k) = uint8(hex2dec(parts{k}));
                end

                tSend = toc(app.T0);
                absTime = nowString(app);
                write(app.SerialObj, data, 'uint8');
                tDone = toc(app.T0);
                hexStr = bytesToHex(app, data);

                app.CommandIndex = app.CommandIndex + 1;
                app.CommandLog(end+1,:) = {app.CommandIndex, tSend, tDone, absTime, max(0, app.CurrentCycle), 'manual_hex', NaN, NaN, NaN, NaN, hexStr};
                appendCommandLine(app, sprintf('#%04d  t=%.6f s  manual_hex  %s', app.CommandIndex, tSend, hexStr));
            catch ME
                uialert(app.UIFigure, ['手动HEX发�?�失败：' ME.message], '发�?�错�?');
            end
        end

        function recordSensor(app, rawLine, values, modeLabel)
            if isempty(app.T0)
                app.T0 = tic;
            end
            app.SensorIndex = app.SensorIndex + 1;
            t = toc(app.T0);
            absTime = nowString(app);
            valueStr = valuesToString(app, values);
            rawSafe = sanitizeOneLine(app, rawLine);
            app.SensorLog(end+1,:) = {app.SensorIndex, t, absTime, modeLabel, numel(values), valueStr, rawSafe};

            if strncmp(rawSafe, 'HEX:', 4)
                shown = rawSafe;
            elseif numel(values) > 0
                shown = valueStr;
            else
                shown = rawSafe;
            end
            appendReceiveLine(app, sprintf('#%04d  t=%.6f s  %s  %s', app.SensorIndex, t, modeLabel, shown));
        end

        function saveCurrentLog(app)
            try
                folder = app.SaveDirField.Value;
                if isempty(folder)
                    folder = pwd;
                end
                if ~exist(folder, 'dir')
                    mkdir(folder);
                end

                prefix = sanitizeFilePrefix(app, app.FilePrefixField.Value);
                runNo = nextRunNumber(app, folder, prefix);
                fname = sprintf('%s_run%03d_%s.txt', prefix, runNo, datestr(now, 'yyyymmdd_HHMMSS'));
                outPath = fullfile(folder, fname);

                fid = fopen(outPath, 'w');
                if fid < 0
                    error('无法创建文件�?%s', outPath);
                end
                cleaner = onCleanup(@() fclose(fid));

                row = min(8, max(1, round(app.RowField.Value)));
                col = min(5, max(1, round(app.ColField.Value)));
                pos = (row - 1) * 5 + col;

                fprintf(fid, '# Single contact response test\n');
                fprintf(fid, '# One serial port is used for both command sending and sensor receiving.\n');
                fprintf(fid, '# created_abs_time\t%s\n', nowString(app));
                fprintf(fid, '# contact_row\t%d\n', row);
                fprintf(fid, '# contact_col\t%d\n', col);
                fprintf(fid, '# contact_position\t%d\n', pos);
                fprintf(fid, '# command_format\t42 bytes, CC ... FE, byte(pos+1)=3 activate, 2 reset, 1 stop\n');
                fprintf(fid, '# sensor_format\t42 uint8 bytes in HEX, frame tail = 0D 0A\n');
                fprintf(fid, '\n[PARAMETERS]\n');
                fprintf(fid, 'baud_rate\t%s\n', app.BaudRateDropDown.Value);
                fprintf(fid, 'receive_mode\t%s\n', app.ReceiveModeDropDown.Value);
                fprintf(fid, 'terminator\t%s\n', app.TerminatorDropDown.Value);
                fprintf(fid, 'frame_length\t%d\n', round(app.FrameLengthField.Value));
                fprintf(fid, 'activate_time_s\t%.9g\n', app.ActivateTimeField.Value);
                fprintf(fid, 'reset_time_s\t%.9g\n', app.ResetTimeField.Value);
                fprintf(fid, 'wait_after_activate_s\t%.9g\n', app.WaitAfterActivateField.Value);
                fprintf(fid, 'wait_after_reset_s\t%.9g\n', app.WaitAfterResetField.Value);
                fprintf(fid, 'cycles\t%d\n', round(app.CycleField.Value));
                fprintf(fid, 'timer_period_s\t%.9g\n', app.TimerPeriodField.Value);

                fprintf(fid, '\n[COMMAND_LOG]\n');
                fprintf(fid, 'command_index\tt_send_s\tt_write_done_s\tabs_time\tcycle\tphase\trow\tcol\tposition\tcode\tcommand_hex\n');
                for i = 1:size(app.CommandLog, 1)
                    r = app.CommandLog(i,:);
                    fprintf(fid, '%d\t%.9f\t%.9f\t%s\t%d\t%s\t%s\t%s\t%s\t%s\t%s\n', ...
                        r{1}, r{2}, r{3}, r{4}, r{5}, r{6}, numToTxt(app, r{7}), numToTxt(app, r{8}), numToTxt(app, r{9}), numToTxt(app, r{10}), r{11});
                end

                fprintf(fid, '\n[SENSOR_LOG]\n');
                fprintf(fid, 'sensor_index\tt_s\tabs_time\treceive_mode\tbyte_count\tbyte_dec\tframe_hex\n');
                for i = 1:size(app.SensorLog, 1)
                    r = app.SensorLog(i,:);
                    fprintf(fid, '%d\t%.9f\t%s\t%s\t%d\t%s\t%s\n', r{1}, r{2}, r{3}, r{4}, r{5}, r{6}, r{7});
                end

                app.LastSavedFile = outPath;
                app.LastFileLabel.Text = ['已保存：' outPath];
                appendCommandLine(app, ['[保存完成] ' outPath]);
            catch ME
                uialert(app.UIFigure, ['保存失败�?' ME.message], '保存错误');
            end
        end

        function chooseSaveDir(app)
            folder = uigetdir(app.SaveDirField.Value, '选择数据保存文件�?');
            if isequal(folder, 0)
                return;
            end
            app.SaveDirField.Value = folder;
        end

        function normalizeParams(app)
            app.ActivateTimeField.Value = max(0.001, app.ActivateTimeField.Value);
            app.ResetTimeField.Value = max(0.001, app.ResetTimeField.Value);
            app.WaitAfterActivateField.Value = max(0, app.WaitAfterActivateField.Value);
            app.WaitAfterResetField.Value = max(0, app.WaitAfterResetField.Value);
            app.CycleField.Value = max(1, round(app.CycleField.Value));
            app.TimerPeriodField.Value = max(0.005, app.TimerPeriodField.Value);
            app.RowField.Value = min(8, max(1, round(app.RowField.Value)));
            app.ColField.Value = min(5, max(1, round(app.ColField.Value)));
            app.FrameLengthField.Value = max(1, round(app.FrameLengthField.Value));
        end

        function requireOpenSerial(app)
            if isempty(app.SerialObj) || ~isvalid(app.SerialObj)
                error('请先打开串口�?');
            end
        end

        function clearReceiveDisplay(app)
            app.ReceiveTextArea.Value = {'接收显示已清�?'};
        end

        function clearCommandDisplay(app)
            app.CommandTextArea.Value = {'发�?�显示已清空；后续发送会显示完整HEX�?'};
        end

        function clearAllLogs(app)
            app.CommandLog = cell(0, 11);
            app.SensorLog = cell(0, 7);
            app.CommandIndex = 0;
            app.SensorIndex = 0;
            app.ReceiveBuffer = uint8([]);
            app.CommandTextArea.Value = {'发�?�指令帧会显示在这里（每次发送一行说�? + �?行HEX帧）'};
            app.ReceiveTextArea.Value = {'接收数据会显示在这里'};
            app.LastFileLabel.Text = '日志已清空，尚未保存文件';
        end

        function appendReceiveLine(app, line)
            appendTextAreaLine(app, app.ReceiveTextArea, line);
        end

        function appendCommandLine(app, line)
            appendTextAreaLine(app, app.CommandTextArea, line);
        end

        function appendTextAreaLine(app, area, line)
            try
                old = area.Value;
                if ischar(old)
                    lines = {old};
                elseif isstring(old)
                    lines = cellstr(old);
                else
                    lines = old;
                end
                if numel(lines) == 1 && (strcmp(lines{1}, '接收数据会显示在这里') || strcmp(lines{1}, '发�?�记录会显示在这�?') || strcmp(lines{1}, '发�?�指令帧会显示在这里（每次发送一行说�? + �?行HEX帧）'))
                    lines = {};
                end
                lines{end+1,1} = char(line);
                if numel(lines) > app.MaxDisplayLines
                    lines = lines(end-app.MaxDisplayLines+1:end);
                end
                area.Value = lines;
                drawnow limitrate nocallbacks;
            catch
            end
        end

        function s = bytesToHex(~, bytes)
            if isempty(bytes)
                s = '';
                return;
            end
            bytes = uint8(bytes);
            c = cellstr(dec2hex(bytes(:), 2));
            s = strjoin(c(:).', ' ');
        end

        function s = valuesToString(~, values)
            if isempty(values)
                s = '';
            else
                s = strtrim(sprintf('%.10g ', values));
            end
        end

        function s = sanitizeOneLine(~, txt)
            s = char(txt);
            s = strrep(s, sprintf('\t'), ' ');
            s = strrep(s, sprintf('\r'), ' ');
            s = strrep(s, sprintf('\n'), ' ');
            s = strtrim(s);
        end

        function s = sanitizeFilePrefix(~, prefix)
            s = char(prefix);
            if isempty(strtrim(s))
                s = 'single_contact_R1C5';
            end
            s = regexprep(s, '[<>:"/\\|?*\s]+', '_');
        end

        function n = nextRunNumber(~, folder, prefix)
            files = dir(fullfile(folder, [prefix '_run*.txt']));
            n = 1;
            for k = 1:numel(files)
                tok = regexp(files(k).name, '_run(\d+)_', 'tokens', 'once');
                if ~isempty(tok)
                    n = max(n, str2double(tok{1}) + 1);
                end
            end
        end

        function s = nowString(~)
            s = char(datetime('now', 'Format', 'yyyy-MM-dd HH:mm:ss.SSS'));
        end

        function s = numToTxt(~, x)
            if isnumeric(x) && isnan(x)
                s = 'NaN';
            elseif isnumeric(x)
                s = sprintf('%.9g', x);
            else
                s = char(string(x));
            end
        end

        function closeApp(app)
            try
                if app.IsRunning
                    stopTest(app, true, '关闭App');
                end
                stopTimerOnly(app);
                closeSerial(app);
            catch
            end
            delete(app.UIFigure);
        end
    end

    methods (Access = public)
        function app = SingleContactResponseApp_hex42_v2
            createComponents(app);
            registerApp(app, app.UIFigure);
            if nargout == 0
                clear app
            end
        end

        function delete(app)
            try
                stopTimerOnly(app);
                if ~isempty(app.SerialObj) && isvalid(app.SerialObj)
                    configureCallback(app.SerialObj, 'off');
                    delete(app.SerialObj);
                end
            catch
            end
            try
                delete(app.UIFigure);
            catch
            end
        end
    end
end
