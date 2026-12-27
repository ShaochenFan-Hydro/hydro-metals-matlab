function nc = fvcom_river_demo()
% FVCOM_RIVER_DEMO Prepare a single synthetic river, without a solver.
% Event and split follow example_FVCOM_river.m (Cowles and Cazenave).
% MIT license and authors in fvcom/fvcom-toolbox/COPYING or bundled/fvcom-toolbox/COPYING.
base = fileparts(mfilename('fullpath'));
tool = fullfile(base,'fvcom','fvcom-toolbox');
if ~isfile(fullfile(tool,'fvcom_prepro','write_FVCOM_river.m'))
    tool = fullfile(base,'bundled','fvcom-toolbox');
end
oldPath = path;
restore = onCleanup(@() path(oldPath));
addpath(fullfile(tool,'utilities'),fullfile(tool,'fvcom_prepro'));
assert(strcmpi(which('write_FVCOM_river'),fullfile(tool,'fvcom_prepro','write_FVCOM_river.m')), ...
    'Unexpected writer. Check MATLAB current directory and path.');
folder = fullfile(base,'runs');
if ~isfolder(folder), mkdir(folder); end
nc = [tempname(folder) '.nc'];
time = (greg2mjulian(2007,1,1,0,0,0):greg2mjulian(2007,2,1,0,0,0))';
mid = mean(time);
q = 400+300*exp(-(time-mid).^2/(2*(0.1*(mid-time(1)))^2));
write_FVCOM_river(nc,{'tstRiver'},time,q,20*ones(size(q)),zeros(size(q)), ...
    'Idealized river inflow','Synthetic example. No heavy metals.');
% Use the dimensions written by the toolbox. Avoid assuming size(flux,1)
% is the number of time samples for a one-river NetCDF file.
assert(numel(ncread(nc,'river_flux')) == numel(q),'Unexpected NetCDF size.');
names = {'fine_sand','coarse_silt','fine_silt'};
for k = 1:numel(names)
    nccreate(nc,names{k},'Dimensions',{'rivers',1,'time',Inf},'Datatype','single');
    ncwriteatt(nc,names{k},'units','kg m-3');
    ncwriteatt(nc,names{k},'long_name',['concentration of ' strrep(names{k},'_',' ')]);
    ncwrite(nc,names{k},single(0.333 * 0.030 * q'.^1.4 / 1000));
end
flow = double(ncread(nc,'river_flux'));
assert(max(abs(flow(:)-q))<1e-3,'Discharge read-back failed.');
figure('Color','w'); plot(time-time(1),flow(:),'LineWidth',1.6);
xlabel('Days since 2007-01-01'); ylabel('Discharge (m^3/s)'); grid on
title('Synthetic FVCOM river boundary');
fprintf('Wrote a boundary file only: %s\n',nc);
end
