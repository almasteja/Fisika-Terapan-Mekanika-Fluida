# Jalankan:  gnuplot plot_semua.gp   (dari folder proyek_pipa, setelah python buat_data_skenario.py)
set datafile separator ','
set datafile missing 'NaN'
set terminal pngcairo size 1000,620 font ',12'
set grid
set key top right
set border lw 1.2
set style line 1 lc rgb '#1f77b4' lw 2.5
set style line 2 lc rgb '#ff7f0e' lw 2.5
set style line 3 lc rgb '#2ca02c' lw 2.5
set style line 4 lc rgb '#d62728' lw 2.5
set style line 5 lc rgb '#555555' lw 1.5 dt 2
F = 'paper/figures/'
unset logscale

# G1: profil tekanan sepanjang pipa, variasi diameter (kelompok A)
set output F.'g_profil_diameter.png'
set xlabel 'Jarak dari ujung masuk pipa (m)'; set ylabel 'Tekanan (kPa)'
set key bottom left
plot for [i=2:5] 'data/profil_diameter.csv' using 1:i with lines ls (i-1) title columnheader(i)

# G2: kecepatan vs diameter (beberapa debit)
set output F.'g_kecepatan_diameter.png'
set xlabel 'Diameter dalam pipa (mm)'; set ylabel 'Kecepatan air (m/s)'
set key top right
plot for [i=2:5] 'data/kecepatan_diameter.csv' using 1:i with lines ls (i-1) title columnheader(i)

# G3: penurunan tekanan vs diameter (beberapa panjang), sumbu log
set output F.'g_dp_diameter.png'
set logscale y; set format y '10^{%L}'
set xlabel 'Diameter dalam pipa (mm)'; set ylabel 'Penurunan tekanan (kPa)'
plot for [i=2:5] 'data/sweep_diameter.csv' using 1:i with lines ls (i-1) title columnheader(i)
unset logscale; set format y '%g'

# G4: profil tekanan, variasi panjang (kelompok B)
set output F.'g_profil_panjang.png'
set xlabel 'Posisi sepanjang pipa (0 = ujung masuk, 1 = ujung keluar)'; set ylabel 'Tekanan (kPa)'
set key bottom left
plot for [i=2:5] 'data/profil_panjang.csv' using 1:i with lines ls (i-1) title columnheader(i)

# G5: penurunan tekanan vs panjang (beberapa diameter), sumbu log
set output F.'g_dp_panjang.png'
set logscale y; set format y '10^{%L}'
set xlabel 'Panjang pipa (m)'; set ylabel 'Penurunan tekanan (kPa)'
set key top left
plot for [i=2:5] 'data/sweep_panjang.csv' using 1:i with lines ls (i-1) title columnheader(i)
unset logscale; set format y '%g'

# G6: tekanan tersisa di keran vs panjang
set output F.'g_tekanan_keran.png'
set xlabel 'Panjang pipa (m)'; set ylabel 'Tekanan tersisa di keran (kPa)'
set key bottom left
plot for [i=2:5] 'data/tekanan_keran.csv' using 1:i with lines ls (i-1) title columnheader(i)

# G7: penurunan tekanan vs debit
set output F.'g_dp_debit.png'
set logscale y; set format y '10^{%L}'
set xlabel 'Debit air (L/s)'; set ylabel 'Penurunan tekanan (kPa)'
set key top left
plot for [i=2:5] 'data/dp_debit.csv' using 1:i with lines ls (i-1) title columnheader(i)
unset logscale; set format y '%g'

# G8: bilangan Reynolds vs debit + batas jenis aliran
set output F.'g_re_debit.png'
set xlabel 'Debit air (L/s)'; set ylabel 'Bilangan Reynolds'
set key top left
plot for [i=2:5] 'data/re_debit.csv' using 1:i with lines ls (i-1) title columnheader(i), \
     2300 with lines ls 5 title 'batas laminar (2300)', 4000 with lines ls 5 title 'batas turbulen (4000)'

# G9: porsi kehilangan mayor dan minor (batang bertumpuk, persen)
set output F.'g_porsi.png'
set style data histograms
set style histogram rowstacked
set style fill solid 0.85 border -1
set boxwidth 0.6
set xrange [-0.6:3.6]
unset logscale; set format y '%g'
set yrange [0:100]
set xlabel 'Diameter dalam pipa (mm)'; set ylabel 'Porsi penurunan tekanan (%)'
set key outside top center horizontal
plot 'data/porsi_kehilangan.csv' every ::1 using 5:xtic(1) title 'gesekan pipa (mayor)' lc rgb '#1f77b4', \
     '' every ::1 using 4 title 'sambungan dan keran (minor)' lc rgb '#ff7f0e'
