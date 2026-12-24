# Yubi in the terminal: tells the rabbits how your commands went (loaded by ~/.bashrc).
# It only sends, through the local D-Bus, the exit code, the duration or the kind (commit/push).
# The text of the command never leaves the shell. To turn it off in one session: YUBI_QUIET=1
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) PATH="$HOME/.local/bin:$PATH" ;; esac       # where yubi, kaji and pets are
if [[ $- == *i* && -n "$DBUS_SESSION_BUS_ADDRESS" && -z "$__yubi_on" ]] && command -v dbus-send >/dev/null; then
  __yubi_on=1
  YUBI_LONG=${YUBI_LONG:-10}      # from how many seconds on a finished command is worth a party
  __yubi_t0=
  # PS0 is expanded right before each command: it stores the time without starting any process
  PS0='${PS1:$((__yubi_t0=SECONDS+1,0)):0}'"$PS0"
  __yubi_send() { ( dbus-send --session --type=signal /io/github/yberudev/Yubi io.github.yberudev.Yubi.Do string:"$1" string:"$2" >/dev/null 2>&1 & ) }
  __yubi_prompt() {
    local s=$? t0=$__yubi_t0 d h; __yubi_t0=
    [[ -z "$t0" || -n "$YUBI_QUIET" ]] && return $s
    d=$((SECONDS + 1 - t0)); h=$(HISTTIMEFORMAT='' builtin history 1)
    h="${h#"${h%%[![:space:]]*}"}"; h="${h#*[[:space:]]}"; h="${h#"${h%%[![:space:]]*}"}"
    if [[ $h =~ ^(yubi|kaji|pets)( |$) ]]; then :
    elif ((s >= 128)); then :                       # Ctrl+C and the like are not errors
    elif ((s != 0)); then
      # these return 1 just to say "not found" or "they differ"
      [[ $s == 1 && $h =~ ^(grep|rg|diff|test|\[|pgrep|which)( |$) ]] || __yubi_send error "$s"
    elif [[ $h =~ ^git\ push ]]; then __yubi_send push ""
    elif [[ $h =~ ^git\ commit ]]; then __yubi_send commit ""
    elif ((d >= YUBI_LONG)) && ! [[ $h =~ ^(sudo\ )?(nano|vim?|nvim|emacs|less|man|top|htop|btop|ssh|tmux|bash|watch|python3?$) ]]; then
      if ((d >= 60)); then __yubi_send done "$((d / 60)) min"; else __yubi_send done "$d s"; fi
    fi
    return $s
  }
  if [[ "$(declare -p PROMPT_COMMAND 2>/dev/null)" == "declare -a"* ]]; then
    PROMPT_COMMAND=(__yubi_prompt "${PROMPT_COMMAND[@]}")
  else
    PROMPT_COMMAND="__yubi_prompt${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
  fi
fi
