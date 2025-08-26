from pathlib import Path
import io
import os
import imghdr
from random import choice
from string import printable

from PIL import Image
from resizeimage import resizeimage
from tornado.options import options

from libs.ValidationError import ValidationError

MAX_AVATAR_SIZE = 1024 * 1024
MIN_AVATAR_SIZE = 64
IMG_FORMATS = {"png", "jpeg", "jpg", "gif", "bmp"}
IMG_SIZE = (500, 250)

def is_xss_image(data):
    return all(char in printable for char in data[:16])

def get_new_avatar(dir, forceteam=False):
    avatar = default_avatar(dir)
    avatars = filter_avatars(dir)
    if not avatars:
        return avatar

    cmplist = get_complist(dir, forceteam)
    dblist = {item._avatar for item in cmplist if item._avatar}

    for image in avatars:
        if image not in dblist:
            return image
    return choice(avatars)

def default_avatar(dir):
    return {
        "team": "default_team.jpg",
        "user": "default_user.jpg"
    }.get(dir, "default_box.jpg")

def filter_avatars(dir):
    avatar_dir = Path(options.avatar_dir) / dir
    return [
        str(avatar_dir / avatar)
        for avatar in os.listdir(avatar_dir)
        if avatar.lower().endswith(tuple(IMG_FORMATS))
    ]

def get_complist(dir, forceteam):
    if dir == "team" or forceteam:
        from models.Team import Team
        return Team.all()
    elif dir == "user":
        from models.User import User
        return User.all()
    else:
        from models.Box import Box
        return Box.all()

def existing_avatars(dir):
    if dir == "team":
        from models.Team import Team
        return [team.avatar for team in Team.all() if team.avatar and team.members]
    else:
        from models.User import User
        return [user.avatar for user in User.all() if user.avatar]

def verify_image_size(image_data):
    image = Image.open(io.BytesIO(image_data))
    if image.size < IMG_SIZE:
        raise ValidationError(f"Image is too small, minimum size {IMG_SIZE[0]} x {IMG_SIZE[1]}")

def avatar_validation(image_data) -> str:
    if MIN_AVATAR_SIZE < len(image_data) < MAX_AVATAR_SIZE:
        ext = imghdr.what(None, h=image_data)
        if ext in IMG_FORMATS and not is_xss_image(image_data):
            verify_image_size(image_data)
            return ext
        raise ValidationError(f"Invalid image format, avatar must be: {', '.join(IMG_FORMATS)}")
    raise ValidationError(f"The image is too large must be {MIN_AVATAR_SIZE} - {MAX_AVATAR_SIZE} bytes")

def save_avatar(path: str, image_data: bytes) -> str:
    try:
        base_path = Path(path)
        image_path = Path(options.avatar_dir) / base_path

        if image_path.exists():
            image_path.unlink()

        image = Image.open(io.BytesIO(image_data))
        cover = resizeimage.resize_cover(image, IMG_SIZE)
        cover.save(image_path, image.format)
        return str(base_path)

    except Exception as e:
        raise ValidationError(e)
