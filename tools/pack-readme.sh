#!/bin/sh
# Prints README.md as it goes into a package: a link to a file that is not packed leads to the tagged version on GitHub.
# Fails if a link leads to a file that is neither in the package nor in the commit.
# Use:  tools/pack-readme.sh TAG PACKAGE        PACKAGE is the folder with what is packed.
set -eu
package=$(cd "$2" && pwd)
cd "$(dirname "$0")/.."
TAG=$1 PACKAGE=$package exec perl -0pe '
  sub lead {
    my ($before, $to) = @_;
    return $to if $to =~ m{^(#|//|[a-z][a-z0-9+.-]*:)}i;
    my ($file) = $to =~ m{^(?:\./)?([^#?]*)};
    return $to if -e "$ENV{PACKAGE}/$file";
    system("git", "cat-file", "-e", "HEAD:$file") == 0 or die "README.md links to $to, which does not exist\n";
    # Only the raw file can be shown as a picture.
    my $kind = $before =~ /src|!\[/ ? "raw" : "blob";
    $to =~ s{^\./}{};
    return "https://github.com/0xRowdy/the-search/$kind/$ENV{TAG}/$to";
  }
  # [text](file), ![text](file), [name]: file, and src or href in HTML.
  s{((?:!\[[^\]]*|)\]\(\s*<?|^\s*\[[^\]]+\]:\s*<?|\b(?:src|href)\s*=\s*["\x27])([^\s)>"\x27]+)}{$1 . lead($1, $2)}gme;
' README.md
