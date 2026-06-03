#!/bin/bash

echo 'Mengeksekusi shape_Capsule_Soft_Magnet.mx3...'
mumax3 shape_Capsule_Soft_Magnet.mx3
echo 'Mengeksekusi shape_Disk_Soft_Magnet.mx3...'
mumax3 shape_Disk_Soft_Magnet.mx3
echo 'Mengeksekusi shape_Square_Soft_Magnet.mx3...'
mumax3 shape_Square_Soft_Magnet.mx3
echo 'Mengeksekusi shape_Capsule_Real_FGT.mx3...'
mumax3 shape_Capsule_Real_FGT.mx3
echo 'Mengeksekusi shape_Disk_Real_FGT.mx3...'
mumax3 shape_Disk_Real_FGT.mx3
echo 'Mengeksekusi shape_Square_Real_FGT.mx3...'
mumax3 shape_Square_Real_FGT.mx3

echo 'Mengonversi hasil relaksasi ke PNG...'
mumax3-convert -png shape_*.out/*.ovf
