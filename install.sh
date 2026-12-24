#!/usr/bin/env bash
# Installs Yubi & Kaji for your user. No root, and nothing outside your home folder.
#
#   ./install.sh                from a copy of the repository: install or update
#   ./install.sh --no-bashrc    the same, without touching ~/.bashrc (they will not react to your commands)
#   ./install.sh --remove       takes everything out again
#
# Or without downloading anything by hand (options go after "bash -s --"):
#   curl -fsSL https://raw.githubusercontent.com/yberudev/Yubi-Kaji---Pets/main/install.sh | bash
set -euo pipefail

REPO=yberudev/Yubi-Kaji---Pets UUID=yubi-pet@yberudev OLDEST=5.6
DATA="${XDG_DATA_HOME:-$HOME/.local/share}" BIN="$HOME/.local/bin" CONF="$HOME/.config/yubi" RC="$HOME/.bashrc"
EXT="$DATA/cinnamon/extensions/$UUID" FONT="$DATA/fonts/yubi-kaji"

has() { command -v "$1" >/dev/null 2>&1; }
die() { printf '%s\n' "$*" >&2; exit 1; }
cinnamon_call() { gdbus call --session --dest org.Cinnamon --object-path /org/Cinnamon --method "org.Cinnamon.$1" "${@:2}" 2>/dev/null; }

get_cinnamon() {              # the command that installs Cinnamon on this distro
  local ID= ID_LIKE=
  [ -r /etc/os-release ] && . /etc/os-release
  case " $ID $ID_LIKE " in
    *' mageia '*) echo 'sudo dnf install task-cinnamon' ;;
    *' ubuntu '*|*' debian '*) echo 'sudo apt install cinnamon-desktop-environment' ;;
    *' fedora '*) echo 'sudo dnf install @cinnamon-desktop-environment' ;;
    *' arch '*) echo 'sudo pacman -S cinnamon' ;;
    *suse*) echo 'sudo zypper install -t pattern cinnamon' ;;
    *' void '*) echo 'sudo xbps-install -S cinnamon' ;;
    *' gentoo '*) echo 'sudo emerge --ask gnome-extra/cinnamon' ;;
    *' nixos '*) echo 'services.xserver.desktopManager.cinnamon.enable = true;   (in configuration.nix)' ;;
    *) echo 'look for a package called "cinnamon" in your distro' ;;
  esac
}

clean_bashrc() {              # takes our lines, and only ours, out of ~/.bashrc
  { [ -f "$RC" ] && grep -q '^# >>> yubi >>>$' "$RC" && grep -q '^# <<< yubi <<<$' "$RC"; } || return 0
  local rest; rest="$(sed '/^# >>> yubi >>>$/,/^# <<< yubi <<<$/d' "$RC" && echo .)"      # the dot keeps the blank lines at the end
  printf '%s' "${rest%.}" > "$RC"
}

remove() {
  if [ -x "$BIN/pets" ]; then "$BIN/pets" off >/dev/null 2>&1 || true; fi
  rm -rf "$EXT" "$FONT" "$CONF"; rm -f "$BIN/yubi" "$BIN/kaji" "$BIN/pets"; clean_bashrc
  if has fc-cache; then fc-cache "$DATA/fonts" 2>/dev/null || true; fi
  echo 'Yubi and Kaji are gone. Bye bye!'
}

main() {
  local bashrc=yes src='' v url tmp running
  [ "$(id -u)" != 0 ] || die 'Run it as your normal user, without sudo: it only writes to your home folder.'
  for a; do
    case "$a" in
      --remove) remove; return ;;
      --no-bashrc) bashrc= ;;
      *) die 'Usage: install.sh [--no-bashrc | --remove]' ;;
    esac
  done

  has cinnamon || die "Yubi and Kaji live in the Cinnamon desktop, and it is not installed here. To get it:
  $(get_cinnamon)
Then log in to a Cinnamon session and run this again."
  v="$(cinnamon --version | grep -oE '[0-9]+\.[0-9]+' | head -n 1)"
  [ "$(printf '%s\n' $OLDEST "$v" | sort -V | head -n 1)" = $OLDEST ] || die "They need Cinnamon $OLDEST or newer, and this is $v."

  # next to this script, or straight from GitHub
  if [ -f "${BASH_SOURCE[0]:-}" ]; then src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; fi
  if [ ! -f "$src/$UUID/metadata.json" ]; then
    url="https://github.com/$REPO/archive/refs/heads/main.tar.gz"; tmp="$(mktemp -d)"; trap "rm -rf '$tmp'" EXIT
    echo 'Fetching the rabbits...'
    if has curl; then curl -fsSL "$url"; elif has wget; then wget -qO- "$url"; else die 'This needs curl or wget.'; fi | tar -xz -C "$tmp" --strip-components=1
    src="$tmp"
  fi

  mkdir -p "${EXT%/*}" "$FONT" "$BIN" "$CONF"
  rm -rf "$EXT"; cp -r "$src/$UUID" "$EXT"
  cp "$src"/fonts/BitcountSingle* "$FONT/"
  if has fc-cache; then fc-cache "$DATA/fonts" 2>/dev/null || true; fi
  install -m 755 "$src/terminal/yubi" "$src/terminal/pets" "$BIN/"; ln -sf yubi "$BIN/kaji"
  if [ "$bashrc" ]; then
    install -m 644 "$src/terminal/yubi.bash" "$CONF/yubi.bash"; clean_bashrc
    if [ -s "$RC" ] && [ -n "$(tail -c 1 "$RC")" ]; then echo >> "$RC"; fi
    printf '%s\n' '# >>> yubi >>>' '[ -f ~/.config/yubi/yubi.bash ] && . ~/.config/yubi/yubi.bash' '# <<< yubi <<<' >> "$RC"
  fi

  has dbus-send || echo 'Note: the yubi and kaji commands need dbus-send (package dbus, dbus-bin or dbus-tools).'
  python3 -c 'import ctypes; ctypes.CDLL("libpulse-simple.so.0")' 2>/dev/null || echo 'Note: the fights will be silent, because python3 or libpulse is missing.'

  if ! running="$(cinnamon_call GetRunningXletUUIDs extension)"; then
    echo 'Installed. Now log in to a Cinnamon session, open a terminal and run: pets on'; return
  fi
  if [[ "$running" == *"'$UUID'"* ]]; then cinnamon_call ReloadXlet "$UUID" EXTENSION >/dev/null
  else "$BIN/pets" off >/dev/null; "$BIN/pets" on >/dev/null; fi
  cat <<'END'

  (\(\      Yubi and Kaji are on your desktop!
  ( -.-)
  o_(")(")  yubi help    everything you can ask them (in a new terminal)
            pets         turns them off, or on again
            Super+Y      hides them for a while
  Click one to pet it, drag it to throw it, right-click to feed it.
END
}

main "$@"
