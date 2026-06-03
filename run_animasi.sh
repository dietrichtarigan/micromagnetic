#!/bin/bash

echo 'Mengeksekusi animasi_Capsule_Soft_Magnet.mx3...'
mumax3 animasi_Capsule_Soft_Magnet.mx3
echo 'Mengeksekusi animasi_Disk_Soft_Magnet.mx3...'
mumax3 animasi_Disk_Soft_Magnet.mx3
echo 'Mengeksekusi animasi_Square_Soft_Magnet.mx3...'
mumax3 animasi_Square_Soft_Magnet.mx3
echo 'Mengeksekusi animasi_Capsule_Real_FGT.mx3...'
mumax3 animasi_Capsule_Real_FGT.mx3
echo 'Mengeksekusi animasi_Disk_Real_FGT.mx3...'
mumax3 animasi_Disk_Real_FGT.mx3
echo 'Mengeksekusi animasi_Square_Real_FGT.mx3...'
mumax3 animasi_Square_Real_FGT.mx3

echo 'Mengonversi frame ke PNG...'
mumax3-convert -png animasi_*.out/*.ovf
