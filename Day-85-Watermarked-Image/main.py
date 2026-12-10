from tkinter import *
from tkinter import filedialog
from tkinter import simpledialog
from urllib.request import urlopen
from PIL import Image, ImageTk

base_img = None
watermarked_img = None
window = Tk()
window.title("Watermarker")
canvas = Canvas(width=400, height=300)
canvas.grid(column=0, row=1)


def url_img():
    global base_img
    url = simpledialog.askstring("Input URL", "Please enter the URL:")

    r = Image.open(urlopen(url))
    preview = r.copy()
    preview.thumbnail((400, 300))
    u = ImageTk.PhotoImage(preview)
    base_img = r

    canvas.image = u
    canvas.create_image(200, 150, image=u)

def upload():
    global base_img
    path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg")])
    print(path)

    a = Image.open(path)
    t = a.copy()
    t.thumbnail((400, 300))
    p = ImageTk.PhotoImage(t)

    canvas.image = p
    canvas.create_image(200, 150, image=p)
    base_img = a



def add_logo():

    global base_img
    global watermarked_img
    ask = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg")])
    new = Image.open(ask).convert("RGBA")
    bg = base_img.copy().convert("RGBA")
    new.thumbnail(((bg.width // 4, bg.height // 4)))
    bg.paste(new, (0, 0), new)
    last = bg.copy()
    last.thumbnail((400,300))
    l = ImageTk.PhotoImage(last)
    canvas.image = l
    canvas.create_image(200, 150, image=l)
    watermarked_img = bg

def save():
    global watermarked_img
    if watermarked_img is None:
        return
    save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
    if not save_path:
        return
    if save_path.lower().endswith((".jpg", ".jpeg")):
        watermarked_img.convert("RGB").save(save_path)
    else:
        watermarked_img.save(save_path)


# Labels
welcome = Label(window, text="Welcome to Watermarker")
welcome.grid(column=0, row=0)


# Buttons
button = Button(window, text="Click to upload your image from Device", command=upload)
button.grid(column=0, row=2)

buts = Button(window, text="Click to upload the image from url", command=url_img)
buts.grid(column=1, row=2)

lastly = Button(window, text="Click to add watermark", command=add_logo )
lastly.grid(column=2, row=2)

save_img = Button(window, text="Save Image", command=save)
save_img.grid(column=3, row=2)




window.mainloop()