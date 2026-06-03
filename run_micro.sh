#!/bin/bash

echo 'Mengeksekusi micro_Cobalt.mx3...'
mumax3 micro_Cobalt.mx3
mumax3-convert -numpy micro_Cobalt.out/*.ovf

echo 'Mengeksekusi micro_FGT.mx3...'
mumax3 micro_FGT.mx3
mumax3-convert -numpy micro_FGT.out/*.ovf

