#!/usr/bin/env bash
# Abre um Plasma real num KWin invisível, com perfil descartável, e fotografa o tema.
# Não toca na sua configuração. Uso: tools/preview.sh [estatico|animado|maximizada|arquivos]
# Com FONTES=1, usa as fontes do tema; com LARGURA=2560, a tela é 21:9; com SHOTS=pasta, grava as capturas nela.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
mode="${1:-estatico}"
theme=theme; shots="$(realpath -m "${SHOTS:-screenshots}")"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp"/{home,mesa,config/kdedefaults,cache,state,run,data/dbus-1/services} "$shots"; chmod 700 "$tmp/run"
cp -r "$theme"/{color-schemes,konsole,plasma,aurorae,wallpapers,icons,sounds} "$tmp/data/"
cp -r "$theme"/config/. "$tmp/config/"; mkdir -p "$tmp/home/.config"; ln -s "$tmp/config/fastfetch" "$tmp/home/.config/fastfetch"; mkdir -p "$tmp/home/.local"; ln -s "$tmp/data" "$tmp/home/.local/share"
mkdir -p "$tmp"/home/{Documentos,Downloads,Imagens,Músicas,Vídeos,Projetos}
printf 'XDG_DOCUMENTS_DIR="$HOME/Documentos"\nXDG_DOWNLOAD_DIR="$HOME/Downloads"\nXDG_PICTURES_DIR="$HOME/Imagens"\nXDG_MUSIC_DIR="$HOME/Músicas"\nXDG_VIDEOS_DIR="$HOME/Vídeos"\nXDG_DESKTOP_DIR="%s/mesa"\n' "$tmp" > "$tmp/config/user-dirs.dirs"
printf '[Desktop Entry]\nDefaultProfile=COSRetro80.profile\n' > "$tmp/config/konsolerc"
mkdir -p "$tmp/data/mime"; cp -r "$theme/mime/packages" "$tmp/data/mime/"; update-mime-database "$tmp/data/mime" >/dev/null 2>&1
if [[ $mode == arquivos ]]; then   # uma pasta em ícones e outra em lista, lado a lado
    printf '[General]\nGlobalViewProps=false\n' > "$tmp/config/dolphinrc"
    for dir in Projetos Documentos; do
        for file in leia-me.txt dados.csv dados.json script.py instalar.sh main.tf config.toml servico.yaml backup.zip pacote.tar.gz; do echo exemplo > "$tmp/home/$dir/$file"; done
    done
    printf '[Dolphin]\nViewMode=1\n' > "$tmp/home/Documentos/.directory"
fi
# serviços que não fazem sentido numa sessão de teste
for name in org.kde.kdeconnect org.kde.secretservicecompat org.kde.kwalletd6; do
    printf '[D-BUS Service]\nName=%s\nExec=/bin/false\n' "$name" > "$tmp/data/dbus-1/services/$name.service"
done
cat > "$tmp/session.sh" <<RUN
#!/bin/bash
export QT_QPA_PLATFORM=wayland; unset DISPLAY
plasmashell --no-respawn & sleep 5
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
  panels().forEach(p => p.remove());
  $(sed "s/'/\"/g; s#^//.*##" $theme/plasma/look-and-feel/org.cosretro80.desktop/contents/layouts/org.kde.plasma.desktop-layout.js | tr '\n' ' ')
  if ("$mode" == "animado") desktops().forEach(d => { d.wallpaperPlugin = "org.cosretro80.mesa"; });'
sleep 3
shot() { spectacle -b -n -f -o "$shots/\$1.png"; sleep 2; }
if [ "$mode" = animado ]; then shot animado; exit; fi
if [ "$mode" = arquivos ]; then dolphin --new-window --split "$tmp/home/Projetos" "$tmp/home/Documentos" & sleep 4; shot arquivos; exit; fi
dolphin --new-window "$tmp/home" & sleep 3
shot area-de-trabalho
if [ "$mode" = maximizada ]; then
    qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut "Window Maximize"; sleep 2
    shot maximizada; exit
fi
konsole --hide-menubar -e bash -c 'fastfetch -c cos-retro-80; sleep 60' & sleep 4
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu; sleep 3
shot menu
RUN
chmod +x "$tmp/session.sh"
# como no login normal, os padrões do tema ficam em kdedefaults e entram por XDG_CONFIG_DIRS
export HOME="$tmp/home" XDG_CONFIG_DIRS="$tmp/config/kdedefaults:/etc/xdg" XDG_CONFIG_HOME="$tmp/config" XDG_CACHE_HOME="$tmp/cache" XDG_DATA_HOME="$tmp/data" XDG_STATE_HOME="$tmp/state"
export XDG_RUNTIME_DIR="$tmp/run" QT_QPA_PLATFORMTHEME=kde KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 XDG_CURRENT_DESKTOP=KDE \
XDG_MENU_PREFIX=plasma- KWIN_SCREENSHOT_NO_PERMISSION_CHECKS=1
[[ -z ${FONTES:-} ]] || DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null ./fontes.sh
box=(unshare --map-current-user --pid --fork --kill-child --mount-proc dbus-run-session --)
QT_QPA_PLATFORM=offscreen timeout 20 "${box[@]}" plasma-apply-lookandfeel --apply org.cosretro80.desktop > "${LOG:-$tmp/log}" 2>&1 || true
[[ -n ${KEEP:-} ]] && cp -r "$tmp/config/." "$KEEP/"
timeout 60 "${box[@]}" \
    kwin_wayland \
    --virtual --no-lockscreen --socket cosretro --width "${LARGURA:-1920}" --height 1080 --exit-with-session "$tmp/session.sh" >> "${LOG:-$tmp/log}" 2>&1 || true
# miniatura mostrada nas Configurações do Sistema (entra no tema com python3 build.py plasma)
[[ $mode != estatico || ! -f $shots/menu.png ]] || python3 -c 'import sys; from PIL import Image
Image.open(sys.argv[1] + "/menu.png").convert("RGB").resize((600, 338), Image.LANCZOS).save(sys.argv[1] + "/previa.png")' "$shots"
