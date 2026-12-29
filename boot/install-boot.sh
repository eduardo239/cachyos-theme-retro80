#!/usr/bin/env bash
# Tela de boot (Plymouth). Mexe no sistema: copia o tema para /usr/share e refaz o initramfs.
#   sudo ./install-boot.sh            instala e ativa
#   sudo ./install-boot.sh --remove   volta ao tema anterior e apaga este
set -euo pipefail
root="$(dirname "$(readlink -f "$0")")/.."
id=cos-retro-80
src="$root/theme/plymouth/$id"
dst="/usr/share/plymouth/themes/$id"
backup="/var/lib/$id-plymouth-anterior"

[[ $EUID == 0 ]] || { echo "Rode com sudo." >&2; exit 1; }
command -v plymouth-set-default-theme >/dev/null || { echo "O Plymouth não está instalado." >&2; exit 1; }

rebuild() {   # no CachyOS com Limine, é este comando que atualiza também as entradas de boot
    if command -v limine-mkinitcpio >/dev/null; then limine-mkinitcpio
    elif command -v mkinitcpio >/dev/null; then mkinitcpio -P
    elif command -v dracut >/dev/null; then dracut --regenerate-all --force
    else echo "Refaça o initramfs manualmente." >&2; fi
}

case "${1:-}" in
    "")
        [[ -f $src/$id.plymouth ]] || { echo "Arquivos não encontrados em $src" >&2; exit 1; }
        current="$(plymouth-set-default-theme)"
        [[ $current == "$id" ]] || printf '%s\n' "$current" > "$backup"
        install -d "$dst"
        install -m644 "$src"/* "$dst/"
        plymouth-set-default-theme "$id"
        rebuild
        echo "Tela de boot ativada. Tema anterior: $(cat "$backup" 2>/dev/null || echo desconhecido)" ;;
    --remove)
        previous="$(cat "$backup" 2>/dev/null || echo bgrt)"
        [[ -d /usr/share/plymouth/themes/$previous ]] || previous=bgrt
        # se outro tema estiver ativo, ele continua
        if [[ $(plymouth-set-default-theme) == "$id" ]]; then plymouth-set-default-theme "$previous"; fi
        rm -rf -- "$dst" "$backup"
        rebuild
        echo "Tema de boot removido. Tema atual: $(plymouth-set-default-theme)" ;;
    *) echo "Uso: sudo $0 [--remove]" >&2; exit 1 ;;
esac
