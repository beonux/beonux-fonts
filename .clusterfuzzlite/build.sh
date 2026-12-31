#!/bin/bash -eu
# The builder does not find what is only named while running: a program with a dash, and parts of fontTools.
compile_python_fuzzer fuzz/fuzz_measured_font.py --paths scripts --hidden-import prove-fonts --collect-submodules fontTools
# The fuzzer begins with broken fonts, one fault in each, and with small whole fonts of this repository.
zip -q -j "$OUT/fuzz_measured_font_seed_corpus.zip" \
  fuzz/corpus/measured_font/*.ttf \
  fonts/beonux-lettering/beonux-display-regular.{ttf,otf} \
  fonts/beonux-sans-languages/BeonuxSans{Lydian,Ogham,Lycian}.ttf
