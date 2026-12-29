#!/usr/bin/env bash
# Remove somente os arquivos do COS Retro 80. Aplique outro tema global antes.
set -euo pipefail
data="${XDG_DATA_HOME:-$HOME/.local/share}"
config="${XDG_CONFIG_HOME:-$HOME/.config}"
if [[ "$(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)" == org.cosretro80.desktop ]]; then
    echo "O COS Retro 80 está em uso. Aplique outro tema global antes de remover." >&2; exit 1
fi
if [[ -f $data/cos-retro-80/steam/aplicados.json ]]; then   # antes de tudo: com o Steam aberto, para aqui
    python3 "$(dirname "$(readlink -f "$0")")/steam/tema-steam.py" --remove
fi
rm -rf -- \
    "$data/plasma/look-and-feel/org.cosretro80.desktop" "$data/plasma/desktoptheme/cos-retro-80" \
    "$data/plasma/wallpapers/org.cosretro80.mesa" "$data/aurorae/themes/COSRetro80" "$data/wallpapers/COS-Retro-80" \
    "$data/icons/COS-Retro-80" "$data/icons/COS-Retro-80-cursors" "$data/sounds/cos-retro-80"
rm -f -- "$data/color-schemes/COSRetro80.colors" "$data/konsole/COSRetro80".{colorscheme,profile,png} \
    "$config/alacritty/cos-retro-80.toml" "$config/btop/themes/cos-retro-80.theme" \
    "$config/fastfetch/cos-retro-80".{jsonc,txt} "$config/fish/themes/cos-retro-80.theme" "$config/MangoHud/cos-retro-80.conf"
if [[ "$(kreadconfig6 --file kdeglobals --group Sounds --key Theme)" == cos-retro-80 ]]; then
    before="$(cat "$config/cos-retro-80-sons-anteriores" 2>/dev/null || true)"
    if [[ -n $before ]]; then kwriteconfig6 --file kdeglobals --group Sounds --key Theme "$before"
    else kwriteconfig6 --file kdeglobals --group Sounds --key Theme --delete; fi
fi
rm -f -- "$config/cos-retro-80-sons-anteriores"
if [[ -f $data/mime/packages/cos-retro-80-terraform.xml ]]; then
    rm -- "$data/mime/packages/cos-retro-80-terraform.xml"
    update-mime-database "$data/mime"
fi
if command -v code >/dev/null; then code --uninstall-extension cosretro80.cos-retro-80-theme >/dev/null 2>&1 || true; fi
echo "COS Retro 80 removido."
