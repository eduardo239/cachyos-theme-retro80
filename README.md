# COS Retro 80

Tema dos anos 80 para CachyOS com KDE Plasma 6: fósforo verde, pixel art, janelas no espírito do Workbench e as
listras dos micros de 8 bits.

![Área de trabalho](screenshots/animado.png)
![Janelas](screenshots/area-de-trabalho.png)
![Menu e terminal](screenshots/menu.png)
![Janelas](screenshots/janelas.png)

## Instalar

```sh
./install.sh                     # só instala
./install.sh --apply --fontes    # instala, aplica e troca as fontes (recomendado)
```

Não usa `sudo`. Sem opções, nada do que você usa hoje é alterado. O `--apply` troca o tema global e os sons do
sistema; o `--fontes` troca as fontes.

Seu painel atual é mantido. Para usar o do tema, aplique em **Configurações do Sistema > Cores e temas >
Tema global** marcando o layout da área de trabalho. Isso substitui seus painéis.

Para o botão do menu combinar: clique direito nele > Configurar > Ícone > `start-here-cos-retro-80` (o micro) ou
`cachyos` (o "C" verde).

## O que vem no tema

O tema global já ativa cores, estilo do Plasma, bordas das janelas, ícones, cursor, splash e wallpaper
(16:9, 16:10 e 21:9). O resto você liga onde quiser:

| Parte | Como ativar |
|---|---|
| Wallpaper animado (cursor, drive e vapor da caneca) | Configurar área de trabalho > Tipo de papel de parede > **COS Retro 80 — Mesa de 1984** |
| Konsole (com linhas de varredura no fundo) | Configurações > Gerenciar perfis > **COS Retro 80** > Definir como padrão |
| fish | `fish_config theme choose cos-retro-80` (para manter: `fish_config theme save cos-retro-80`) |
| fastfetch | `fastfetch -c cos-retro-80` |
| btop | Esc > Options > Color theme > **cos-retro-80** |
| Alacritty | em `alacritty.toml`: `[general]` e `import = ["~/.config/alacritty/cos-retro-80.toml"]` |
| VS Code / Code OSS | Ctrl+K Ctrl+T > **COS Retro 80** |
| MangoHud | `MANGOHUD_CONFIGFILE=~/.config/MangoHud/cos-retro-80.conf mangohud jogo` |

### Ícones

![Ícones de aplicativos e de arquivos](screenshots/icones.png)

Além de pastas, lugares, discos e mídias, o tema desenha estes aplicativos:

| Grupo | Ícones |
|---|---|
| Internet | Firefox, Chrome, Chromium, Discord, YouTube, GitHub Desktop, qBittorrent, KDE Connect, navegador genérico |
| Jogos | Steam, Heroic, Lutris, Faugus, GOverlay, Wine / Protontricks, Winetricks |
| Som e vídeo | Spotify, mpv, Haruna, controle de volume (pavucontrol e KMix) |
| Texto e código | VS Code / Code OSS / VSCodium, Kate, KWrite, Vim, Micro, Meld |
| CachyOS | CachyOS Hello, Kernel Manager, SchedExt, Cachy-Update, Assistente Btrfs, Limine-snapper |
| Sistema | KWallet Manager, Partition Manager e GParted, Configurações, Monitor do Sistema, btop, Discover, Octopi, Konsole, Alacritty, Kitty e Yakuake |
| Utilitários | Dolphin, Ark, KCalc, Spectacle, Gwenview, Okular, Ajuda |
| Avulsos | `linux` e `windows`, para usar em atalhos seus |

E estes tipos de arquivo, com versões próprias para a lista do Dolphin (16 e 22 px):

![Arquivos no Dolphin](screenshots/arquivos.png)

| Tipo | Arquivos |
|---|---|
| Texto | `.txt`, `.log` e textos sem ícone próprio |
| Dados | `.csv`, `.tsv`, `.json`, `.yaml`, `.toml` |
| Código | Python, shell (inclusive fish) e Terraform (`.tf`, `.tfvars`) |
| Compactados | `.zip`, `.7z`, `.rar`, `.tar`, `.gz`, `.xz`, `.zst` e semelhantes |

O Linux não reconhece arquivos `.tf`, então o instalador cadastra esse tipo só para o seu usuário. Eles continuam
abrindo nos editores de texto, e o `./uninstall.sh` desfaz o cadastro.

Os demais vêm do Breeze Dark ou do próprio programa. Se o painel continuar com um ícone antigo depois de instalar:
`systemctl --user restart plasma-plasmashell`.

### Fontes

`./fontes.sh` aplica e `./fontes.sh --remove` volta às que você usava. São **Share Tech Mono** na interface,
**VT323** nos títulos das janelas e **IBM 3270** no terminal. As três vêm em `fonts/`, com as licenças.

### Steam (opcional)

![Steam](screenshots/steam.png)

Feche o Steam (Steam > Sair) e rode:

```sh
steam/tema-steam.py            # aplica
steam/tema-steam.py --remove   # devolve o original
```

Troca as cores, os cantos e a fonte (Share Tech Mono, instalada por `./fontes.sh`) da biblioteca, dos menus, das
configurações e do chat. Só os arquivos CSS da interface são alterados, e os originais ficam guardados. Loja,
comunidade e perfis são páginas da internet e continuam com as cores normais. Quando o Steam se atualiza, ele pode
trazer as cores antigas de volta: é só rodar o script de novo. Não é um recurso oficial do Steam.

### Tela de boot (opcional, com sudo)

```sh
sudo boot/install-boot.sh            # ativa
sudo boot/install-boot.sh --remove   # volta ao tema anterior
```

Copia o tema do Plymouth para `/usr/share` e refaz o initramfs. **Ainda não foi testada num boot real.**
Se ela não aparecer, aperte Esc durante o boot para ver as mensagens e depois use `--remove`.

## Remover

Aplique outro tema global, rode `./fontes.sh --remove` se trocou as fontes e depois `./uninstall.sh`.

## Personalizar

As cores ficam em `gen/palette.py`. Depois de editar, rode `python3 build.py` (ou só uma parte, como
`python3 build.py plasma icons`) e `./install.sh`. A geração para se algum texto ficar com contraste abaixo de 4.5:1.
Precisa de `librsvg`, `ffmpeg`, `python-numpy` e `python-pillow`.

### Adicionar ou trocar um ícone

1. Tenha uma imagem quadrada em pixel art, com fundo transparente ou magenta (`#ff00ff`). O padrão do tema é a grade
   de 32x32; [tools/referencia-icones.png](tools/referencia-icones.png) serve de modelo de estilo para desenhar ou
   para mandar a um gerador de imagens.
2. Descubra o nome que o programa usa: é a linha `Icon=` do `.desktop` dele em `/usr/share/applications`.
3. Importe, gere e instale:

```sh
python3 tools/importar-icone.py imagem.png nome-do-icone 32   # 32 é a grade do desenho
python3 build.py icons
./install.sh
```

As cores são ajustadas para a paleta do tema e o desenho fica em `gen/arte/nome-do-icone.txt`, substituindo o que já
existir com esse nome. Se o programa usa mais de um nome, acrescente os outros em `IMPORTED`, em `gen/icons.py`.
`gen/arte/alternativos/` guarda outras versões de Firefox, Steam e qBittorrent: para usar uma, copie-a para `gen/arte/`.

### Refazer as imagens

`python3 tools/galeria-icones.py` refaz a galeria de ícones.

`FONTES=1 tools/preview.sh`, com `animado` ou `arquivos` no fim para as outras telas, refaz as capturas num Plasma isolado, sem tocar na
sua sessão.

Testado no Plasma 6.8. O estilo dos programas é o Breeze.

## Licença

Código: GPL-3.0-or-later ([LICENSE](LICENSE)). Wallpapers: CC-BY-SA-4.0. Fontes: SIL OFL 1.1 (Share Tech Mono e VT323) e BSD (IBM 3270).

Os ícones de Firefox, Chrome, Chromium, Discord, Spotify, YouTube, GitHub, Steam, VS Code, Linux, Windows, KDE Connect, KWallet,
Partition Manager, GOverlay, Faugus, Vim, controle de volume, qBittorrent, Kate, CachyOS, Kernel Manager, SchedExt,
Cachy-Update, Btrfs, Limine-snapper, btop, Heroic, Wine, Winetricks, Micro e Meld, e os
de tipos de arquivo em tamanho grande, foram gerados com Astra 6.3 e convertidos para a paleta do tema. Os demais são desenhados por código, em `gen/icons.py`.

Os nomes e logotipos dos programas nos ícones pertencem aos seus donos.
