function export_matlab_panel(fig,folder,sourceNote)
% Preserve the supplied figure. Sidecar samples are plotted coordinates only.
arguments
    fig (1,1) matlab.ui.Figure
    folder (1,1) string
    sourceNote (1,1) string
end
assert(~ismissing(sourceNote) && strlength(strtrim(sourceNote))>0, 'Specify data provenance.');
assert(~isfolder(folder) && ~isfile(folder),'Use a new folder.');
[ok,msg]=mkdir(folder);assert(ok,msg);
file=@(name)fullfile(folder,name);
savefig(fig,file("panel.fig"));
writelines(sourceNote,file("source.txt"),Encoding="UTF-8");
curves=findall(fig,'Type','line');
for k=1:numel(curves)
    h=curves(k); x=h.XData(:); y=h.YData(:); z=h.ZData(:);
    if numel(x)~=numel(y), error('Check curve dimensions'); end
    T=table(repmat(string(h.DisplayName),numel(x),1),x,y,'VariableNames',{'DisplayName','X','Y'});
    if ~isempty(z), T.Z=z; end
    writetable(T,file(sprintf('plotted_line_%03d.csv',k)),Encoding="UTF-8");
end
exportgraphics(fig,file("panel.pdf"),'ContentType','vector','BackgroundColor','white');
exportgraphics(fig,file("panel.png"),'Resolution',600,'BackgroundColor','white');
print(fig,char(file("panel.svg")),'-dsvg','-painters');
end
