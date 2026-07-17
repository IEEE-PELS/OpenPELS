#!/bin/tcsh -f
#
# Configure Perforce's P4CONFIG for tcsh/csh users.
#
# Usage:
#   source scripts/setup_p4config.tcsh
#
# Optional:
#   source scripts/setup_p4config.tcsh --no-edit
#
# Note: use "source" if you want P4CONFIG to be set in your current shell.

set custom_rc = "$HOME/.cshrc_custom"
set p4config_value = ".p4config"
set open_editor = 1

if ($#argv > 0) then
    if ("$1" == "--no-edit") then
        set open_editor = 0
    else
        echo "Usage: source scripts/setup_p4config.tcsh [--no-edit]"
        goto usage_error
    endif
endif

if (! -e "$custom_rc") then
    touch "$custom_rc"
endif

chmod u+w "$custom_rc"

if (`grep -c '^[[:space:]]*setenv[[:space:]][[:space:]]*P4CONFIG[[:space:]]' "$custom_rc"` == 0) then
    echo "" >> "$custom_rc"
    echo "# Perforce searches upward from the current directory for this file." >> "$custom_rc"
    echo "setenv P4CONFIG $p4config_value" >> "$custom_rc"
else
    sed -i.bak 's|^[[:space:]]*setenv[[:space:]][[:space:]]*P4CONFIG[[:space:]].*$|setenv P4CONFIG .p4config|' "$custom_rc"
endif

if ($open_editor) then
    which nedit >& /dev/null
    if ($status == 0) then
        nedit "$custom_rc"
    else
        echo "nedit was not found on PATH; skipped editor step."
        echo "Updated $custom_rc directly."
    endif
endif

setenv P4CONFIG "$p4config_value"
source "$custom_rc"

echo "P4CONFIG is set to: $P4CONFIG"
goto done

usage_error:
set setup_p4config_status = 2

done:
