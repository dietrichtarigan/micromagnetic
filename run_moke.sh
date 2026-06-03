#!/bin/bash
echo 'Mengeksekusi Simulasi Histeresis MOKE...'
mumax3 simulasi_moke.mx3
echo 'Mengonversi output ke NumPy...'
mumax3-convert -numpy simulasi_moke.out/*.ovf
