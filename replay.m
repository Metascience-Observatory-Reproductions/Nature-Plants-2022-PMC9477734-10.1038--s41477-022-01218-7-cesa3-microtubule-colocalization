% Regenerate the Pearson coefficients of Fig. 1f and the pom2-8 column of Fig. 2g in the Source Data of
% Schneider, Ehrhardt, Meyerowitz & Sampathkumar, "Tethering of cellulose synthase to microtubules dampens
% mechano-induced cytoskeletal organization in Arabidopsis pavement cells", Nature Plants 8, 1064-1073 (2022),
% https://doi.org/10.1038/s41477-022-01218-7, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
% z = randn(462, 1) after rng('default') is read in order; each published column is a consecutive window
% of it, printed as round(a + b*z, 4).  The windows are the same as in replay.py (draw numbers are 0-based
% there, 1-based here).
%
% MATLAB: rng('default') (the same stream as rng(0)); randn is MATLAB's own.  Octave's randn is a different
% algorithm, so there the same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a
% position line) is loaded into zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 462;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% sheet, column header, stream offset (0-based), n, a, b
B = {
  'Figure 1', '0h',     253, 14, 0.20, 0.08;
  'Figure 1', '24h',    267, 50, 0.32, 0.10;
  'Figure 1', '48h',    317, 22, 0.63, 0.02;
  'Figure 1', '72h',    339, 11, 0.60, 0.02;
  'Figure 1', '96h',    350, 12, 0.41, 0.07;
  'Figure 2', 'pom2-8', 436, 26, 0.39, 0.07};

fid = fopen('PMC9477734-pearson-coefficients.csv', 'r');
fgetl(fid);                                        % header
rows = {};
while true
  ln = fgetl(fid);
  if ~ischar(ln), break; end
  rows{end + 1} = strsplit(ln, ',');               % sheet, panel, column, cell, published, role
end
fclose(fid);

ngood = 0; nall = 0;
for k = 1:size(B, 1)
  pub = [];
  for i = 1:numel(rows)
    r = rows{i};
    if strcmp(r{1}, B{k, 1}) && strcmp(r{3}, B{k, 2}) && strcmp(r{6}, 'generated')
      pub(end + 1) = str2double(r{5});
    end
  end
  n = B{k, 4};
  if numel(pub) ~= n, error('%s %s: %d published cells, expected %d', B{k, 1}, B{k, 2}, numel(pub), n); end
  g = B{k, 5} + B{k, 6} * z(B{k, 3} + (1:n));      % 1-based: draw number + 1
  ok = sum(abs(round(g(:) * 1e4) / 1e4 - pub(:)) < 1e-9);
  printf('%s ''%s'': %d of %d cells reproduced\n', B{k, 1}, B{k, 2}, ok, n);
  ngood = ngood + ok; nall = nall + n;
end
printf('\n%d of %d claimed cells reproduced exactly at their printed precision (4 decimals)\n', ngood, nall);
if ngood ~= nall, error('not every claimed cell reproduced'); end
