function stats = start_here()
% START_HERE Compare frozen out-of-period whole-water Cu predictions.
% Base MATLAB, no external solvers, path changes, fitting or file writes.
folder = fullfile(fileparts(fileparts(mfilename('fullpath'))), '10_pilot', 'sensors');
obs = readColumns(fullfile(folder, 'paired.csv'), ...
    {'site','id','name'}, {'wy','U','Q','SSC','T'});
pred = readColumns(fullfile(folder, 'predictions.csv'), ...
    {'site','id','name','clock','family','target'}, ...
    {'wy','obs','Q','SSC','T','p_Q','p_SSC','p_QS','p_T','p_QT'});

% Select one matching clock and one target. Other rows are sensitivity checks.
selected = pred.("clock") == "nearest" & pred.target == "U";
flow = pred(selected & pred.family == "flow", :);
sensor = pred(selected & pred.family == "sensor", :);
assert(height(obs)==276 && height(flow)==114 && height(sensor)==35, ...
    'Expected the 276-sample release and 114/35 test rows.');
key = obs.site + "|" + obs.id;
assert(numel(unique(key))==height(obs), 'Duplicate activity in paired.csv.');
hasFlow = obs.wy>=2021 & obs.wy<=2024 & isfinite(obs.Q) & isfinite(obs.SSC);
hasSensor = hasFlow & isfinite(obs.T) & ismember(obs.name, ["Deer Lodge","Garrison"]);
verifyRows(flow, obs, key, hasFlow, false);
verifyRows(sensor, obs, key, hasSensor, true);

% Recalculate MAE from the same observations within each model family.
stations = ["Galen"; "Deer Lodge"; "Garrison"; "Missoula"];
flowStats = scores(flow, stations, {'p_Q','p_SSC','p_QS'}, {'Q','SSC','Q_SSC'});
sensorStats = scores(sensor, stations(2:3), ...
    {'p_Q','p_SSC','p_T','p_QS','p_QT'}, {'Q','SSC','T','Q_SSC','Q_T'});
assert(isequal(flowStats.N, [31;29;29;25]) && isequal(sensorStats.N,[16;19]), ...
    'The test samples by station have changed.');
stats = struct('pairedSamples',height(obs),'flowTest',flowStats,'sensorTest',sensorStats);
fprintf('Whole-water Cu MAE (ug/L) | %d samples, %d flow tests, %d sensor subset tests\n', ...
    height(obs),height(flow),height(sensor));
disp(flowStats);
disp(sensorStats);

figure('Name','Clark Fork | whole-water copper', 'Color','w');
tiledlayout(1,2,'Padding','compact','TileSpacing','compact');
nexttile;
bar(flowStats{:,3:end},'grouped');
xticks(1:height(flowStats)); xticklabels(flowStats.Station);
ylabel('Cu MAE (\mug/L)'); title('Flow test | 114 samples');
legend('Q','SSC','Q + SSC','Location','best'); grid on
nexttile;
bar(sensorStats{:,3:end},'grouped');
xticks(1:height(sensorStats)); xticklabels(sensorStats.Station);
ylabel('Cu MAE (\mug/L)'); title('Sensor subset | 35 samples');
legend('Q','SSC','T','Q + SSC','Q + T','Location','best'); grid on
end

function t = readColumns(file, textCols, numericCols)
% Preserve the case-sensitive column names and force numeric missing values.
opts = detectImportOptions(file,'FileType','text','Delimiter',',', ...
    'VariableNamingRule','preserve');
opts = setvartype(opts,textCols,'string');
opts = setvartype(opts,numericCols,'double');
opts.SelectedVariableNames = [textCols,numericCols];
t = readtable(file,opts);
end

function verifyRows(rows, obs, key, expected, useT)
testKey = rows.site + "|" + rows.id;
[found,idx] = ismember(testKey,key);
assert(all(found) && isequal(sort(idx),find(expected)), ...
    'A test activity is missing, repeated or unexpected.');
assert(all(rows.name==obs.name(idx)) && all(rows.wy==obs.wy(idx)) && ...
    all(abs(rows.obs-obs.U(idx))<1e-8) && all(abs(rows.SSC-obs.SSC(idx))<1e-8) && ...
    all(abs(rows.Q-obs.Q(idx))<1e-8), 'Sample or flow mismatch.');
if useT
    assert(all(abs(rows.T-obs.T(idx))<1e-8), 'Turbidity mismatch.');
end
end

function out = scores(rows, stations, cols, labels)
values = rows{:,cols};
assert(all(isfinite(values(:))), 'Missing prediction in matched model comparison.');
n = zeros(numel(stations),1);
mae = zeros(numel(stations),numel(cols));
for k = 1:numel(stations)
    pick = rows.name == stations(k);
    n(k) = nnz(pick);
    mae(k,:) = mean(abs(values(pick,:) - rows.obs(pick)),1);
end
out = [table(stations,n,'VariableNames',{'Station','N'}), ...
    array2table(mae,'VariableNames',labels)];
end
