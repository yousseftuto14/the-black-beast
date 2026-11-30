from PIL import Image
import os
src = r"C:\Users\youssef\Pictures\WhatsApp Image 2026-11-26 at 15.25.17.jpeg"
root = r"C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source"
im = Image.open(src).convert("RGB")
w,h = im.size
s = min(w,h)
left = (w-s)//2; top = (h-s)//2
sq = im.crop((left, top, left+s, top+s))
master = sq.resize((1024,1024), Image.LANCZOS)
master.save(os.path.join(root, "mobile", "www", "assets", "icon-master.png"), "PNG")
master.resize((192,192), Image.LANCZOS).save(os.path.join(root, "mobile", "www", "assets", "icon-192.png"), "PNG")
master.resize((512,512), Image.LANCZOS).save(os.path.join(root, "mobile", "www", "assets", "icon-512.png"), "PNG")
print("PWA icons saved")
# Android mipmap densities
densities = {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}
res = os.path.join(root, "mobile", "android", "app", "src", "main", "res")
for name, px in densities.items():
    d = os.path.join(res, "mipmap-" + name)
    os.makedirs(d, exist_ok=True)
    img = master.resize((px,px), Image.LANCZOS)
    img.save(os.path.join(d, "ic_launcher.png"), "PNG")
    img.save(os.path.join(d, "ic_launcher_round.png"), "PNG")
    print("wrote", name, px)
# high-res for adaptive foreground fallback (drawable)
os.makedirs(os.path.join(res, "drawable"), exist_ok=True)
master.save(os.path.join(res, "drawable", "ic_launcher_photo.png"), "PNG")
print("done")
