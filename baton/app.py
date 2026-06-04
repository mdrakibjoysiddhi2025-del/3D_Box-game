import random
import threading
import winsound  # উইন্ডোজের বিল্ট-ইন সাউন্ডের জন্য
from ursina import *

# ১. ইঞ্জিন চালু করা এবং ব্যাকগ্রাউন্ড সুন্দর করা
app = Ursina()
window.borderless = False
window.title = "3D Temple Runner"
Sky(color=color.cyan)

# ২. গেম ভ্যারিয়েবলস
game_speed = 15.0
score = 0
coins_collected = 0
game_over = False

# জাম্প করার ভ্যারিয়েবলস
is_jumping = False
jump_speed = 0
gravity = 25.0

# ৩. ক্যামেরা অ্যাঙ্গেল
camera.position = (0, 5, -12)
camera.rotation_x = 18

# ৪. প্লেয়ার
player = Entity(
    model="cube",
    color=color.orange,
    scale=(1, 1.8, 1),
    position=(0, 0.9, -5),
    collider="box",
)

# ৫. অন্তহীন রাস্তা
road = Entity(
    model="quad",
    color=color.brown,
    scale=(8, 150),
    rotation_x=90,
    position=(0, 0, 60),
)

# ৬. বাধা এবং কয়েনের তালিকা
obstacles = []
coins = []


# বাধা ও কয়েন স্পন করার ফাংশন
def spawn_items():
    if game_over:
        return

    lane = random.choice([-2.5, 0, 2.5])

    # বাধা তৈরি
    if random.random() < 0.7:
        obs_type = random.choice(["low", "high"])
        if obs_type == "low":
            obs = Entity(
                model="cube",
                color=color.red,
                scale=(1.8, 0.6, 1),
                position=(lane, 0.3, 70),
                collider="box",
            )
        else:
            obs = Entity(
                model="cube",
                color=color.dark_gray,
                scale=(1.8, 3, 1),
                position=(lane, 1.5, 70),
                collider="box",
            )
        obstacles.append(obs)

    # কয়েন তৈরি
    coin_lane = random.choice([-2.5, 0, 2.5])
    coin = Entity(
        model="cube",
        color=color.gold,
        scale=(0.5, 0.5, 0.1),
        position=(coin_lane, 1, 60),
        collider="box",
    )
    coins.append(coin)

    invoke(spawn_items, delay=1.2)


spawn_items()

# ৭. ইউজার ইন্টারফেস (UI) টেক্সট
score_text = Text(text=f"Score: 0", position=(-0.85, 0.45), scale=2, color=color.black)
coin_text = Text(
    text=f"Coins: 0", position=(-0.85, 0.40), scale=2, color=color.gold
)


# সাউন্ড বাজানোর জন্য আলাদা একটি ছোট ফাংশن
def play_coin_sound():
    # ১০০০ হার্টজে ১৫০ মিলি-সেকেন্ডের একটি 'টিন' শব্দ হবে
    winsound.Beep(1000, 150)


# ৮. গেম লুপ (Update)
def update():
    global game_speed, score, coins_collected, game_over, is_jumping, jump_speed

    if game_over:
        return

    score += 1
    score_text.text = f"Distance: {int(score/10)}m"

    # মুভমেন্ট
    if held_keys["left arrow"] or held_keys["a"]:
        if player.x > -3:
            player.x -= 7 * time.dt
    if held_keys["right arrow"] or held_keys["d"]:
        if player.x < 3:
            player.x += 7 * time.dt

    # লাফানোর (Jumping) লজিক
    if is_jumping:
        player.y += jump_speed * time.dt
        jump_speed -= gravity * time.dt
        if player.y <= 0.9:
            player.y = 0.9
            is_jumping = False

    # বাধা হ্যান্ডলিং
    for obs in obstacles[:]:
        obs.z -= game_speed * time.dt

        if player.intersects(obs).hit:
            game_over = True
            show_game_over_screen()

        if obs.z < -15:
            obstacles.remove(obs)
            destroy(obs)

    # কয়েন হ্যান্ডলিং (ক্র্যাশ সমস্যাটি এখানে সম্পূর্ণ ফিক্স করা হয়েছে)
    for coin in coins[:]:
        coin.z -= game_speed * time.dt
        coin.rotation_y += 180 * time.dt

        if player.intersects(coin).hit:
            coins_collected += 1
            coin_text.text = f"Coins: {coins_collected}"

            # আলাদা থ্রেডে সাউন্ড বাজানো হচ্ছে যাতে গেম আটকে না যায়
            threading.Thread(target=play_coin_sound, daemon=True).start()

            coins.remove(coin)
            destroy(coin)
            continue

        if coin.z < -15:
            coins.remove(coin)
            destroy(coin)


# ৯. ইনপুট হ্যান্ডলিং
def input(key):
    global is_jumping, jump_speed
    if key == "space" and not is_jumping and not game_over:
        is_jumping = True
        jump_speed = 12.0  # লাফানোর পারফেক্ট স্পিড

    if key == "r" and game_over:
        import os
        import sys

        os.execv(sys.executable, ["python"] + sys.argv)


# ১০. গেম ওভার স্ক্রিন
def show_game_over_screen():
    Text(text="GAME OVER", origin=(0, 0), scale=5, color=color.red, background=True)
    Text(
        text=f"Total Coins: {coins_collected}",
        origin=(0, -1.5),
        scale=2,
        color=color.gold,
    )
    Text(text="Press 'R' to Run Again", origin=(0, -3), scale=1.5, color=color.white)


app.run()