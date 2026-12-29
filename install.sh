#!/usr/bin/env bash
# Instala o tema COS Retro 80 só para o usuário atual (sem sudo). Não altera nenhuma configuração existente.
#   ./install.sh            apenas instala
#   ./install.sh --apply    instala e aplica o tema global e os sons
# Com --fontes, troca também as fontes do sistema (veja fontes.sh).
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
data="${XDG_DATA_HOME:-$HOME/.local/share}"
config="${XDG_CONFIG_HOME:-$HOME/.config}"

apply= fonts=
for arg in "$@"; do
    case "$arg" in
        --apply) apply=1 ;;
        --fontes) fonts=1 ;;
        *) echo "Uso: $0 [--apply] [--fontes]" >&2; exit 1 ;;
    esac
done

mkdir -p "$data" "$config"
for part in color-schemes konsole plasma aurorae wallpapers icons sounds; do
    cp -r --remove-destination "theme/$part" "$data/"
done
cp -r theme/config/. "$config/"
mkdir -p "$data/mime/packages"
cp theme/mime/packages/cos-retro-80-terraform.xml "$data/mime/packages/"   # faz o sistema reconhecer arquivos .tf
update-mime-database "$data/mime"
./fontes.sh --konsole
echo "COS Retro 80 instalado em $data"

if command -v code >/dev/null; then
    code --install-extension theme/vscode/cos-retro-80.vsix --force >/dev/null 2>&1 \
        && echo "Tema do VS Code instalado" || echo "Aviso: não consegui instalar o tema do VS Code" >&2
fi

if [[ -n $apply ]]; then
    before="$config/cos-retro-80-sons-anteriores"
    sound="$(kreadconfig6 --file kdeglobals --group Sounds --key Theme)"
    [[ $sound == cos-retro-80 ]] || printf '%s\n' "$sound" > "$before"
    plasma-apply-lookandfeel --apply org.cosretro80.desktop
    kwriteconfig6 --file kdeglobals --group Sounds --key Theme cos-retro-80   # o tema global não cuida dos sons
else
    echo "Para aplicar: ./install.sh --apply, ou Configurações do Sistema > Cores e temas > Tema global"
fi

if [[ -n $fonts ]]; then ./fontes.sh; fi
