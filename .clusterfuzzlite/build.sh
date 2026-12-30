#!/bin/bash -eu
# The builder does not find what is only named while running: a program with a dash, and parts of fontTools.
compile_python_fuzzer fuzz/fuzz_measured_font.py --paths scripts --hidden-import prove-fonts --collect-submodules fontTools
# The fuzzer begins with small fonts of this repository, so none is kept twice.
zip -q -j "$OUT/fuzz_measured_font_seed_corpus.zip" \
  fonts/beonux-lettering/beonux-display-regular.{ttf,otf} \
  fonts/beonux-sans-languages/BeonuxSans{Lydian,Ogham,Lycian}.ttf
