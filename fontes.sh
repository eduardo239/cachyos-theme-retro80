#!/usr/bin/env bash
# Troca as fontes do sistema: Share Tech Mono na interface, VT323 nos títulos, IBM 3270 na largura fixa.
#   ./fontes.sh            instala as fontes e aplica, mantendo os tamanhos atuais
#   ./fontes.sh --konsole  se as fontes já estão em uso, acerta os perfis do Konsole (usado pelo install.sh)
#   ./fontes.sh --remove   volta às fontes anteriores (os arquivos continuam instalados, sem uso)
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
data="${XDG_DATA_HOME:-$HOME/.local/share}"
config="${XDG_CONFIG_HOME:-$HOME/.config}"
saved="$config/cos-retro-80-fontes-anteriores"
dir="$data/fonts/cos-retro-80"
# grupo e chave | família | peso | tamanho se não houver um definido
FONTS=("General font|Share Tech Mono|400|10" "General menuFont|Share Tech Mono|400|10" "General toolBarFont|Share Tech Mono|400|10"
       "General smallestReadableFont|Share Tech Mono|400|9" "WM activeFont|VT323|400|" "General fixed|IBM 3270|400|11")

get() { kreadconfig6 --file kdeglobals --group "$1" --key "$2"; }
put() { kwriteconfig6 --file kdeglobals --group "$1" --key "$2" "$3"; }
in_use() { [[ "$(get General font)" == "Share Tech Mono,"* ]]; }
konsole() {   # troca a família nos perfis do tema, com o tamanho que cada um já tem
    local file
    for file in "$data/konsole/COSRetro80.profile"; do
        [[ ! -f $file ]] || sed -i "s/^Font=[^,]*,/Font=$1,/" "$file"
    done
}
notify() {   # avisa os programas abertos
    dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:1 int32:0 2>/dev/null || true
}

case "${1:-}" in
    --konsole) if in_use; then konsole "IBM 3270"; fi ;;
    "")
        mkdir -p "$dir" "$config"
        cp -r fonts/. "$dir/"
        fc-cache "$dir"
        if ! in_use; then
            for item in "${FONTS[@]}"; do
                read -r group key <<< "${item%%|*}"
                printf '%s|%s|%s\n' "$group" "$key" "$(get "$group" "$key")"
            done > "$saved"
        fi
        for item in "${FONTS[@]}"; do
            IFS='|' read -r where family weight size <<< "$item"
            read -r group key <<< "$where"
            current="$(get "$group" "$key" | cut -d, -f2)"
            # o VT323 só fica nítido em 16px (12pt)
            [[ $family == VT323 ]] && current=12
            put "$group" "$key" "$family,${current:-$size},-1,5,$weight,0,0,0,0,0,0,0,0,0,0,1"
        done
        konsole "IBM 3270"
        notify
        echo "Fontes aplicadas. Programas abertos podem precisar ser reiniciados. Para voltar: ./fontes.sh --remove" ;;
    --remove)
        [[ -f $saved ]] || { echo "Não há fontes anteriores guardadas." >&2; exit 1; }
        while IFS='|' read -r group key value; do
            now="$(get "$group" "$key")"
            [[ $now == "Share Tech Mono,"* || $now == "VT323,"* || $now == "IBM 3270,"* ]] || continue   # você já trocou por outra
            if [[ -n $value ]]; then put "$group" "$key" "$value"
            else kwriteconfig6 --file kdeglobals --group "$group" --key "$key" --delete; fi
        done < "$saved"
        konsole "FantasqueSansM Nerd Font Mono"
        notify
        echo "Fontes anteriores restauradas." ;;
    *) echo "Uso: $0 [--remove]" >&2; exit 1 ;;
esac
