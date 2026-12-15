%% VERIFIKASI 12 SKENARIO (Python vs MATLAB)
% Membaca data/tabel_skenario.csv (hasil Python), menghitung ulang penurunan tekanan
% dengan persamaan Colebrook-White di MATLAB, lalu membandingkannya.
% Hasil: data/verifikasi_12skenario.csv, paper/tabel_verifikasi.tex,
%        paper/makro_matlab.tex, paper/figures/verifikasi_12skenario.png
% Jalankan dari folder proyek_pipa (yang berisi folder data dan paper).
clear; clc; close all;

EPS_mm = 0.0015;  K = 5.0;  T_C = 25.0;     % harus sama dengan buat_data_skenario.py
berkas = fullfile('data','tabel_skenario.csv');
assert(isfile(berkas), 'data/tabel_skenario.csv belum ada. Jalankan: python buat_data_skenario.py');

T = readtable(berkas);
n = height(T);
kode = string(T.kode);
dP_py = T.dPtotal_kPa;
dP_ml = zeros(n,1);
for i = 1:n
    r = hitung_colebrook(T.Q_Ls(i), T.D_mm(i), T.L_m(i), EPS_mm, K, T_C);
    dP_ml(i) = r.dP_total/1000;                 % kPa
end
galat = 100*(dP_py - dP_ml)./dP_ml;             % persen
sel   = dP_py - dP_ml;                          % kPa

rmse_total = sqrt(mean(sel.^2));
rmse_A = sqrt(mean(sel(1:4).^2));
rmse_B = sqrt(mean(sel(5:8).^2));
rmse_C = sqrt(mean(sel(9:12).^2));

fprintf('=== VERIFIKASI 12 SKENARIO ===\n');
fprintf('%-4s %12s %12s %10s\n','Kode','dP Python','dP MATLAB','Galat(%)');
for i = 1:n
    fprintf('%-4s %12.4f %12.4f %10.4f\n', kode(i), dP_py(i), dP_ml(i), galat(i));
end
fprintf('\nGalat rata-rata (mutlak) = %.3f %% | maksimum = %.3f %%\n', mean(abs(galat)), max(abs(galat)));
fprintf('RMSE semua skenario = %.4f kPa (A: %.4f | B: %.4f | C: %.4f)\n', rmse_total, rmse_A, rmse_B, rmse_C);

%% Simpan tabel dan makro untuk LaTeX (koma desimal)
kom = @(x,d) strrep(sprintf(['%.' num2str(d) 'f'], x), '.', ',');
fid = fopen(fullfile('paper','tabel_verifikasi.tex'),'w');
for i = 1:n
    if i < n, akhir = ' \\\\\n'; else, akhir = '\n'; end      % baris terakhir tanpa \\
    fprintf(fid, ['%s & %s & %s & %s' akhir], kode(i), kom(dP_py(i),2), kom(dP_ml(i),2), kom(galat(i),2));
end
fclose(fid);

fid = fopen(fullfile('paper','makro_matlab.tex'),'w');
fprintf(fid, '\\newcommand{\\galatskenrata}{%s}\n', kom(mean(abs(galat)),2));
fprintf(fid, '\\newcommand{\\galatskenmaks}{%s}\n', kom(max(abs(galat)),2));
fprintf(fid, '\\newcommand{\\rmseskentotal}{%s}\n', kom(rmse_total,3));
fprintf(fid, '\\newcommand{\\rmseskenA}{%s}\n', kom(rmse_A,3));
fprintf(fid, '\\newcommand{\\rmseskenB}{%s}\n', kom(rmse_B,3));
fprintf(fid, '\\newcommand{\\rmseskenC}{%s}\n', kom(rmse_C,3));
fclose(fid);

writetable(table(kode, dP_py, dP_ml, galat, 'VariableNames', ...
    {'kode','dP_Python_kPa','dP_MATLAB_kPa','Galat_persen'}), fullfile('data','verifikasi_12skenario.csv'));

%% Grafik
fig = figure('Position',[100 100 1000 420]);
try, theme(fig,'light'); catch, set(fig,'Color','w'); end
tiledlayout(1,2,'TileSpacing','compact');

nexttile;
b = bar(1:n, [dP_py dP_ml]); grid on;
set(gca,'XTick',1:n,'XTickLabel',kode,'YScale','log');
xlabel('Kode skenario'); ylabel('Penurunan tekanan (kPa)');
legend({'Python (Swamee-Jain)','MATLAB (Colebrook)'},'Location','northwest');
title('Penurunan tekanan 12 skenario');

nexttile;
bar(1:n, galat, 'FaceColor', [0.85 0.33 0.10]); grid on;
set(gca,'XTick',1:n,'XTickLabel',kode);
xlabel('Kode skenario'); ylabel('Galat relatif (%)');
title('Galat Python terhadap MATLAB');

exportgraphics(fig, fullfile('paper','figures','verifikasi_12skenario.png'), 'Resolution', 200);
disp('Selesai. Berkas: paper/figures/verifikasi_12skenario.png, paper/tabel_verifikasi.tex, paper/makro_matlab.tex, data/verifikasi_12skenario.csv');

%% ===================== FUNGSI LOKAL =====================
function [rho, mu] = sifat_air(T)
    rho = 1000*(1 - (T+288.9414)/(508929.2*(T+68.12963))*(T-3.9863)^2);
    mu  = 2.414e-5*10^(247.8/(T+273.15-140));
end

function r = hitung_colebrook(Q_Ls, D_mm, L_m, eps_mm, K, T_C)
    [rho, mu] = sifat_air(T_C);
    Q = Q_Ls/1000; D = D_mm/1000; eps = eps_mm/1000;
    A  = pi*D^2/4;
    v  = Q/A;
    Re = rho*v*D/mu;
    if Re < 2300
        f = 64/Re;
    else
        g = @(x) x + 2*log10(eps/(3.7*D) + 2.51*x/Re);
        x = fzero(g, 6);
        f = 1/x^2;
    end
    dyn = 0.5*rho*v^2;
    r.v = v; r.Re = Re; r.f = f;
    r.dP_major = f*L_m/D*dyn;
    r.dP_minor = K*dyn;
    r.dP_total = r.dP_major + r.dP_minor;
end
