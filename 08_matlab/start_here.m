function stats = start_here()
% START_HERE Inspect the included measurements and the independent 1-kg test.
% No external engine, path changes, toolboxes or file writes.
folder = fullfile(fileparts(fileparts(mfilename('fullpath'))),'05_results');
obs = readtable(fullfile(folder,'us_pairs.csv'),'TextType','string');
series = readtable(fullfile(folder,'transport_series.csv'),'TextType','string', ...
    'VariableNamingRule','preserve');
assert(height(obs)==143, 'Unexpected sample count. Check the snapshot version.');
loadRate = 1e-3 .* obs.Q .* obs.U;  % m3/s * ug/L = mg/s
assert(max(abs(loadRate - obs.instant_g_s)) < 1e-8,'Check units or missing values.');
b = series(series.("case")=="base",:);
assert(~isempty(b),'Missing base scenario.');
residual = b.input_kg - b.output_kg - b.water_kg - b.bed_kg;
assert(max(abs(residual)) < 1e-9, 'The model mass budget does not close.');
stats = table(height(obs),b.input_kg(end),b.output_kg(end),b.bed_kg(end), ...
    b.water_kg(end),max(abs(residual)), 'VariableNames', ...
    {'pairedSamples','input_kg','export_kg','bed_kg','water_kg','maxError_kg'});
disp(stats);
figure('Name','River copper | observations and a separate scenario','Color','w');
tiledlayout(1,2,'Padding','compact','TileSpacing','compact');
nexttile;
scatter(obs.Q,obs.U,28,log10(obs.SSC),'filled');
set(gca,'XScale','log','YScale','log'); grid on;
xlabel('Discharge (m^3/s)'); ylabel('Whole-water Cu (\mug/L)');
title('Measured samples | four stations');
c = colorbar; c.Label.String = 'log_{10} SSC (mg/L)';
nexttile;
plot(b.end_h,[b.input_kg b.output_kg b.bed_kg b.water_kg],'LineWidth',1.6);
grid on; xlabel('Elapsed time (h)'); ylabel('Cu mass (kg)');
legend('Cumulative input','Cumulative export','Bed','Water','Location','best');
title('Hypothetical 1 kg pulse | base');
end
