"""Tela de boot (Plymouth). Instalada à parte, por boot/install-boot.sh, pois exige sudo."""
from .icons import APPS
from .palette import C, NAME, OUT, SLUG as ID, STRIPES, channels, ini, rasterize, write

SCRIPT = """// O micro do tema, a faixa listrada e doze blocos de progresso.
Window.SetBackgroundTopColor(@view@);
Window.SetBackgroundBottomColor(@view@);

cx = Window.GetX() + Window.GetWidth() / 2;
cy = Window.GetY() + Window.GetHeight() / 2;

mark.image = Image("mark.png");
mark.sprite = Sprite(mark.image);
mark.x = cx - mark.image.GetWidth() / 2;
mark.y = cy - mark.image.GetHeight() / 2 - 40;
mark.sprite.SetPosition(mark.x, mark.y, 10);

on.image = Image("on.png");
off.image = Image("off.png");
step = on.image.GetWidth() + 4;
bar_x = cx - step * 6;
bar_y = mark.y + mark.image.GetHeight() + 56;
stripe.image = Image("stripe.png");
stripe.sprite = Sprite(stripe.image);
stripe.sprite.SetPosition(cx - stripe.image.GetWidth() / 2, bar_y - 28, 5);
for (i = 0; i < 12; i++) {
    segment[i] = Sprite(off.image);
    segment[i].SetPosition(bar_x + i * step, bar_y, 5);
}

progress = 0;
fun progress_callback(time, value) { if (value > progress) progress = value; }
Plymouth.SetBootProgressFunction(progress_callback);

tick = 0;
fun refresh_callback() {
    tick++;
    lit = Math.Int(progress * 12 + 0.5);
    if (Plymouth.GetMode() != "boot") lit = Math.Int(tick / 8) % 13;
    for (i = 0; i < 12; i++) {
        if (i < lit) segment[i].SetImage(on.image);
        else segment[i].SetImage(off.image);
    }
}
Plymouth.SetRefreshFunction(refresh_callback);

// senha de disco criptografado
entry.image = Image("entry.png");
bullet.image = Image("bullet.png");
fun password_callback(prompt, count) {
    label.image = Image.Text(prompt, @text@);
    label.sprite = Sprite(label.image);
    label.sprite.SetPosition(cx - label.image.GetWidth() / 2, bar_y + 40, 20);
    entry.sprite = Sprite(entry.image);
    entry.x = cx - entry.image.GetWidth() / 2;
    entry.y = bar_y + 76;
    entry.sprite.SetPosition(entry.x, entry.y, 20);
    bullets = NULL;
    for (i = 0; i < count && i < 20; i++) {
        bullets[i] = Sprite(bullet.image);
        bullets[i].SetPosition(entry.x + 16 + i * 14, entry.y + entry.image.GetHeight() / 2 - bullet.image.GetHeight() / 2, 21);
    }
}
Plymouth.SetDisplayPasswordFunction(password_callback);

fun normal_callback() {
    label.sprite = NULL;
    entry.sprite = NULL;
    bullets = NULL;
}
Plymouth.SetDisplayNormalFunction(normal_callback);

fun message_callback(text) {
    note.image = Image.Text(text, @muted@);
    note.sprite = Sprite(note.image);
    note.sprite.SetPosition(cx - note.image.GetWidth() / 2, Window.GetY() + Window.GetHeight() - 60, 20);
}
Plymouth.SetMessageFunction(message_callback);
"""


def build():
    base = f"plymouth/{ID}"
    where = f"/usr/share/plymouth/themes/{ID}"
    write(f"{base}/{ID}.plymouth", ini({
        "Plymouth Theme": dict(Name=NAME, Description="Micro dos anos 80 em fósforo verde", ModuleName="script"),
        "script": dict(ImageDir=where, ScriptFile=f"{where}/{ID}.script")}))
    script = SCRIPT
    for key in ("view", "text", "muted"):
        script = script.replace(f"@{key}@", ", ".join(f"{x / 255:.3f}" for x in channels(C[key])))
    write(f"{base}/{ID}.script", script)
    doc = lambda w, h, body: f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>'
    block = lambda color: doc(16, 14, f'<path d="M0,0 H16 V14 H0 Z" fill="{color}"/>')
    art = {"mark": APPS["start-here"].svg(192), "on": block(C["brand"]), "off": block(C["deep"]),
           "stripe": doc(236, 10, "".join(f'<path d="M0,{i * 2} h236 v2 h-236 Z" fill="{c}"/>' for i, c in enumerate(STRIPES))),
           "bullet": doc(8, 8, f'<path d="M0,0 H8 V8 H0 Z" fill="{C["brand"]}"/>'),
           "entry": doc(312, 38, f'<path d="M1,1 H311 V37 H1 Z" fill="{C["window"]}" stroke="{C["brand"]}" stroke-width="2"/>')}
    for name, svg in art.items():
        (OUT / base / f"{name}.png").write_bytes(rasterize(svg))
