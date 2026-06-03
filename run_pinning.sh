#!/bin/bash

echo 'Mengeksekusi pinning_FGT_0nm.mx3...'
mumax3 pinning_FGT_0nm.mx3
mumax3-convert -numpy pinning_FGT_0nm.out/*.ovf

echo 'Mengeksekusi pinning_FGT_10nm.mx3...'
mumax3 pinning_FGT_10nm.mx3
mumax3-convert -numpy pinning_FGT_10nm.out/*.ovf

echo 'Mengeksekusi pinning_FGT_20nm.mx3...'
mumax3 pinning_FGT_20nm.mx3
mumax3-convert -numpy pinning_FGT_20nm.out/*.ovf

