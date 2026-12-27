#!/bin/sh
# Links Linux programs so that they start on glibc 2.34 (2021) and later. Blood packs relative relocations,
# which only glibc 2.36 and later can load. Use:  BLOOD_CC=$PWD/tools/cc-portable.sh blood build ...
case " $* " in
  *" -c "* | *" -S "* | *" -E "* | *" -v "* | *" --version "* | *" -dumpmachine "*) exec clang "$@" ;;
esac
exec clang "$@" -Wl,-z,nopack-relative-relocs
