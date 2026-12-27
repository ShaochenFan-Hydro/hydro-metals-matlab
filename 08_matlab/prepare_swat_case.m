function caseDir = prepare_swat_case(model)
% PREPARE_SWAT_CASE Copy the inputs to a new working directory. Does not run.
% caseDir = prepare_swat_case('SWAT-HM') or prepare_swat_case('SWAT+')
model = validatestring(model,{'SWAT-HM','SWAT+'});
here = fileparts(mfilename('fullpath'));
runs = fullfile(here,'runs');
if ~isfolder(runs), mkdir(runs); end
dest = tempname(runs);
if strcmp(model,'SWAT-HM')
    root = fullfile(here,'availability','SWAT-HM');
    data = fullfile(root,'data');
    source = fullfile(data,'TxtInOut');
    assert(isfile(fullfile(source,'SWAT2012HM.exe')), ...
        'Fetch swat-hm first. See RESTORE.md.');
    mkdir(dest);
    caseDir = fullfile(dest,'TxtInOut');
    copyfile(source,caseDir);
    copyfile(fullfile(data,'HeavyMetalModuleDataBase.xlsx'),dest);
    code = fileread(fullfile(root,'code','matlab','preprocessing','HMInputsPreparation.m'));
    for name = {'xlsdir','projdir'}
        key = name{1};
        expr = ['(?m)^' key '\s*=[^\r\n]*'];
        assert(numel(regexp(code,expr,'match'))==1,'Unexpected preprocessing script.');
        if strcmp(key,'xlsdir'), leaf = 'HeavyMetalModuleDataBase.xlsx';
        else, leaf = 'TxtInOut'; end
        line = sprintf('%s = fullfile(fileparts(mfilename(''fullpath'')),''%s'');',key,leaf);
        code = regexprep(code,expr,line);
    end
    target = fullfile(dest,'HMInputsPreparation_LOCAL.m');
    [fid,why] = fopen(target,'wt','n','UTF-8');
    assert(fid~=-1,'%s',why);
    cleaner = onCleanup(@() fclose(fid));
    fprintf(fid,'%% Local working copy. Only xlsdir and projdir changed.\n%s', ...
        strrep(code,sprintf('\r\n'),sprintf('\n')));
    clear cleaner
    fprintf('Optional preprocessing (overwrites inputs in copy): %s\n',target);
else
    source = fullfile(here,'swatplus','source','refdata','Ames_sub1');
    exe = fullfile(here,'swatplus','bin','swatplus-62.0.1-gnu-win_amd64-Rel.exe');
    assert(isfile(fullfile(source,'file.cio')) && isfile(exe), ...
        'Fetch swatplus first. See RESTORE.md.');
    caseDir = dest;
    copyfile(source,caseDir);
    copyfile(exe,caseDir);
end
assert(isfile(fullfile(caseDir,'file.cio')),'Missing control file.');
fprintf('Working copy only. No simulation executed.\n%s\n',caseDir);
end
