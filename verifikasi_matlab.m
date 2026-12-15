%% VERIFIKASI SIMULASI PENURUNAN TEKANAN PIPA (MATLAB)
% Tujuan : memeriksa hasil simulasi Python secara independen.
% Metode : (1) turbulen -> Colebrook-White (implisit, diselesaikan dengan fzero),
%              berbeda dari Swamee-Jain (eksplisit) yang dipakai di Python.
%          (2) laminar  -> solusi analitik Hagen-Poiseuille.
% Jalankan dari folder proyek_pipa (yang berisi folder data dan paper).
clear; clc; close all;

%% 1. Parameter (HARUS sama dengan yang dipakai saat ekspor di GUI Python)
Q_Ls   = 0.20;      % debit (L/s)
eps_mm = 0.0015;    % kekasaran (mm)
K      = 5.0;       % jumlah koefisien kehilangan minor
T_C    = 25.0;      % suhu air (C)
L_list = [5 10 20 40];            % m   (kolom file sweep_diameter.csv)
D_list = [12.7 19.0 25.4 32.0];   % mm  (kolom file sweep_panjang.csv)

fileD = fullfile('data','sweep_diameter.csv');
fileL = fullfile('data','sweep_panjang.csv');
assert(isfile(fileD) && isfile(fileL), ...
    'File CSV tidak ditemukan. Jalankan GUI Python, klik Ekspor, dan jalankan skrip ini dari folder proyek_pipa.');

%% 2. Verifikasi titik tunggal (kasus acuan: D=19 mm, L=20 m)
r = hitung_colebrook(Q_Ls, 19.0, 20.0, eps_mm, K, T_C);
fprintf('=== KASUS ACUAN: Q=%.2f L/s, D=19 mm, L=20 m ===\n', Q_Ls);
fprintf('rho = %.1f kg/m3 | mu = %.4f mPa.s\n', r.rho, r.mu*1e3);
fprintf('v   = %.3f m/s   | Re = %.0f\n', r.v, r.Re);
fprintf('f (Colebrook) = %.4f\n', r.f);
fprintf('dP total (Colebrook) = %.3f kPa\n\n', r.dP_total/1000);

%% 3. Bandingkan dengan sweep diameter (data Python)
dataD = readmatrix(fileD, 'NumHeaderLines', 1);
D_mm  = dataD(:,1);
dP_py_D  = dataD(:,2:end);              % kPa, hasil Python
dP_ml_D  = zeros(size(dP_py_D));
for j = 1:numel(L_list)
    for i = 1:numel(D_mm)
        rr = hitung_colebrook(Q_Ls, D_mm(i), L_list(j), eps_mm, K, T_C);
        dP_ml_D(i,j) = rr.dP_total/1000;
    end
end
err_D = 100*(dP_py_D - dP_ml_D)./dP_ml_D;   % galat relatif Python vs MATLAB (%)

%% 4. Bandingkan dengan sweep panjang (data Python)
dataL = readmatrix(fileL, 'NumHeaderLines', 1);
L_m   = dataL(:,1);
dP_py_L  = dataL(:,2:end);
dP_ml_L  = zeros(size(dP_py_L));
for j = 1:numel(D_list)
    for i = 1:numel(L_m)
        rr = hitung_colebrook(Q_Ls, D_list(j), L_m(i), eps_mm, K, T_C);
        dP_ml_L(i,j) = rr.dP_total/1000;
    end
end
err_L = 100*(dP_py_L - dP_ml_L)./dP_ml_L;

fprintf('=== GALAT RELATIF PYTHON (Swamee-Jain) vs MATLAB (Colebrook) ===\n');
fprintf('Sweep diameter : rata-rata = %.3f %% | maksimum = %.3f %%\n', mean(abs(err_D(:))), max(abs(err_D(:))));
fprintf('Sweep panjang  : rata-rata = %.3f %% | maksimum = %.3f %%\n\n', mean(abs(err_L(:))), max(abs(err_L(:))));

%% 5. Verifikasi aliran laminar: Darcy (f=64/Re) vs Hagen-Poiseuille analitik
Q_lam = 0.02; D_lam = 19.0; L_lam = 20.0;           % Re sekitar 1500
rl = hitung_colebrook(Q_lam, D_lam, L_lam, eps_mm, 0, T_C);   % K=0 -> hanya gesekan
Qm3 = Q_lam/1000; Dm = D_lam/1000;
dP_HP = 128*rl.mu*L_lam*Qm3/(pi*Dm^4);              % Pa
err_lam = 100*abs(rl.dP_major - dP_HP)/dP_HP;
fprintf('=== ALIRAN LAMINAR (Re = %.0f) ===\n', rl.Re);
fprintf('Darcy-Weisbach (f=64/Re) = %.4f Pa\n', rl.dP_major);
fprintf('Hagen-Poiseuille analitik = %.4f Pa\n', dP_HP);
fprintf('Galat = %.2e %%\n\n', err_lam);

%% 6. Simpan tabel galat (dipakai di paper)
tbl = table(D_mm, dP_py_D(:,3), dP_ml_D(:,3), err_D(:,3), ...
    'VariableNames', {'D_mm','dP_Python_kPa_L20m','dP_MATLAB_kPa_L20m','Galat_persen'});
writetable(tbl, fullfile('data','verifikasi_matlab.csv'));
disp('Tabel galat (L = 20 m):'); disp(tbl(1:6:end,:));

%% 7. Grafik perbandingan
fig = figure('Position',[100 100 1000 700]);
try, theme(fig,'light'); catch, set(fig,'Color','w'); end   % latar putih untuk paper
tiledlayout(2,2,'TileSpacing','compact');

nexttile; hold on; grid on;
for j = 1:numel(L_list)
    plot(D_mm, dP_ml_D(:,j), '-', 'LineWidth', 1.5, 'DisplayName', sprintf('MATLAB, L=%g m', L_list(j)));
    plot(D_mm(1:6:end), dP_py_D(1:6:end,j), 'o', 'HandleVisibility','off');
end
set(gca,'YScale','log'); xlabel('Diameter (mm)'); ylabel('\DeltaP (kPa)');
title('\DeltaP vs diameter (garis: MATLAB, titik: Python)'); legend('Location','northeast');

nexttile; hold on; grid on;
plot(D_mm, err_D, 'LineWidth', 1.2);
xlabel('Diameter (mm)'); ylabel('Galat relatif (%)');
title('Galat Python terhadap MATLAB (sweep diameter)');
legend(arrayfun(@(x) sprintf('L=%g m',x), L_list, 'UniformOutput', false), 'Location','best');

nexttile; hold on; grid on;
for j = 1:numel(D_list)
    plot(L_m, dP_ml_L(:,j), '-', 'LineWidth', 1.5, 'DisplayName', sprintf('MATLAB, D=%g mm', D_list(j)));
    plot(L_m(1:12:end), dP_py_L(1:12:end,j), 'o', 'HandleVisibility','off');
end
set(gca,'YScale','log'); xlabel('Panjang (m)'); ylabel('\DeltaP (kPa)');
title('\DeltaP vs panjang (garis: MATLAB, titik: Python)'); ylim([0.1 2000]); legend('Location','northwest');

nexttile; hold on; grid on;
plot(L_m, err_L, 'LineWidth', 1.2);
xlabel('Panjang (m)'); ylabel('Galat relatif (%)');
title('Galat Python terhadap MATLAB (sweep panjang)');
legend(arrayfun(@(x) sprintf('D=%g mm',x), D_list, 'UniformOutput', false), 'Location','best');

if ~exist(fullfile('paper','figures'),'dir'), mkdir(fullfile('paper','figures')); end
exportgraphics(fig, fullfile('paper','figures','verifikasi_matlab.png'), 'Resolution', 200);
disp('Selesai. Gambar: paper/figures/verifikasi_matlab.png | Tabel: data/verifikasi_matlab.csv');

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
        f = 64/Re;                                   % laminar
    else
        % Colebrook-White: x = 1/sqrt(f) memenuhi x + 2*log10(eps/(3.7D) + 2.51*x/Re) = 0
        g = @(x) x + 2*log10(eps/(3.7*D) + 2.51*x/Re);
        x = fzero(g, 6);
        f = 1/x^2;
    end
    dyn = 0.5*rho*v^2;
    r.rho = rho; r.mu = mu; r.v = v; r.Re = Re; r.f = f;
    r.dP_major = f*L_m/D*dyn;
    r.dP_minor = K*dyn;
    r.dP_total = r.dP_major + r.dP_minor;
end
