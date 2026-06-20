%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Find peak points of input data
% input: 
%        data - Data to be analyzed
% output: 
%        ids - indices of peak points
% return: ids
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

function [ids] = find_peaks(data)
   ids = find(diff(sign(diff(data)))<0 | diff(sign(diff(data)))>0)+1;
end