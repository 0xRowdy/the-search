#!/bin/sh
# Links Linux programs so that they start on glibc 2.34 (2021) and later, and fails if one asks for a newer version of
# a function. What else could stop a program there, tools/start-on-old-linux.sh finds.
# Use:  BLOOD_CC=$PWD/tools/cc-portable.sh blood build ...
set -eu
oldest=34

case " $* " in
  *" -c "* | *" -S "* | *" -E "* | *" -v "* | *" --version "* | *" -dumpmachine "*) exec clang "$@" ;;
esac

out=
before=
for arg; do
  [ "$before" = -o ] && out=$arg
  before=$arg
done
[ -n "$out" ] || { echo "$0 needs -o PATH, to look at what it linked" >&2; exit 2; }

# glibc 2.38 has a second fmod and fmodf, and a program linked there asks for it. They differ only in how they
# report an error, so ask for the first, which every glibc has.
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cat > "$dir/first.c" <<'C'
#ifdef __x86_64__
double first_fmod(double, double);
float first_fmodf(float, float);
__asm__(".symver first_fmod, fmod@GLIBC_2.2.5");
__asm__(".symver first_fmodf, fmodf@GLIBC_2.2.5");
double __wrap_fmod(double x, double y) { return first_fmod(x, y); }
float __wrap_fmodf(float x, float y) { return first_fmodf(x, y); }
#else
#error "only x86-64 is released"
#endif
C

# Before the other arguments, which name libm: it is linked only if something before it needs it.
# Blood packs relative relocations, which only glibc 2.36 and later can load.
clang "$dir/first.c" "$@" -Wl,-z,nopack-relative-relocs -Wl,--wrap=fmod -Wl,--wrap=fmodf

symbols=$(objdump -T "$out")
newer=$(printf '%s\n' "$symbols" | awk -v oldest="$oldest" '
  match($0, /GLIBC_2\.[0-9]+/) && substr($0, RSTART + 8, RLENGTH - 8) + 0 > oldest')
if [ -n "$newer" ]; then
  printf '%s would not start on glibc 2.%s. It needs:\n%s\n' "$out" "$oldest" "$newer" >&2
  rm -f "$out"
  exit 1
fi
