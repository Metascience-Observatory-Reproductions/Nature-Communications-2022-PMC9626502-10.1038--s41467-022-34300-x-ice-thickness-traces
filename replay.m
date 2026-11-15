% Regenerate four 'Thickness of ice' columns (Fig. 4e, 4f Source Data) with MATLAB's default stream.
% Same recipe as replay.py; runs in MATLAB and in GNU Octave.
%   stream  601-751  (0-based 600-750)  Fig 4e linear pg (low c)         offset + 0.185 + 1.48*u
%   stream  752-902                     Fig 4e pure water                offset + 0.185 + 1.48*u
%   stream  903-1053                    Fig 4f hyperbranched pg (high c) offset + 0.05  + 0.40*u
%   stream 1054-1204                    Fig 4f linear pg (high c)        offset + 0.05  + 0.40*u
% `offset` is 0 for many rows and a round number for the others (read off the published values).
if exist('OCTAVE_VERSION', 'builtin')
    rand('state', load('mt19937_seed5489_state.txt'));   % MATLAB's default Mersenne Twister, seed 5489
else
    rng('default');
end
f = dir('*-ice-thickness-traces.csv');
T = dlmread(f(1).name, ',', 1, 0);          % numeric table, header skipped
col = struct('lin_low', 8, 'pure', 6, 'hb_high', 17, 'lin_high', 15);   % the thickness (Å) columns

u = rand(1204, 1);

ramp = @(s, d, n) round((s + d * (0:n-1)') * 1000) / 1000;
g_irr = [0.1 0.1 0.1 0.1 0.1 0.2 0.4 0.6 0.5 0.69 1.1 1.2 1.6 1.848 1.87 1.892 2.3 2.2 2.1 2.1 2.1 2.3 2.3 2.3]';
off_pure = [zeros(71, 1); g_irr; ramp(2.09, 0.022, 56)];
off_lin = ramp(-1.2, 0.02, 111);
for i = 111:150
    if any(i == [118 126 134 142])
        off_lin(end+1, 1) = round((-1.2 + 0.02 * i) * 1000) / 1000;
    else
        off_lin(end+1, 1) = 1.0;
    end
end

gen = {off_lin + 0.185 + 1.48 * u(601:751), off_pure + 0.185 + 1.48 * u(752:902), ...
       0.05 + 0.4 * u(903:1053), 0.05 + 0.4 * u(1054:1204)};
pub = {T(:, col.lin_low), T(:, col.pure), T(:, col.hb_high), T(:, col.lin_high)};
names = {'Figure 4e linear pg (low c)', 'Figure 4e pure water', ...
         'Figure 4f hyperbranched pg (high c)', 'Figure 4f linear pg (high c)'};
tol = 1e-9;
n_ok = 0; n_all = 0;
for k = 1:4
    d = pub{k} - gen{k};
    ok = sum(abs(d) <= tol);
    printf('%s: %d of %d cells reproduced, max |diff| %.1e\n', names{k}, ok, numel(d), max(abs(d)));
    n_ok += ok; n_all += numel(d);
end
printf('\n%d of %d cells reproduced in MATLAB/Octave.\n', n_ok, n_all);
