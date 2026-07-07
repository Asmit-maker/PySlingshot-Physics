# PySlingshot Physics 🎯

A customizable, 2D physics-based slingshot game built with Python, Pygame, and Pymunk. 

This project simulates real-world physics (gravity, elasticity, friction, and impulses) to create an "Angry Birds"-style target practice game. It features a unique setup interface using Tkinter, allowing players to load their own custom projectile images and set personalized victory/defeat messages before the game begins.

## 🚀 Features

* **Rigid Body Physics:** Utilizes the `pymunk` physics engine for realistic drag-and-shoot mechanics, gravity, collisions, and explosive impulses.
* **Customizable Projectile:** Uses `tkinter` `filedialog` to let users upload their own image (e.g., a photo of a friend or a custom sprite) to be used as the slingshot projectile.
* **Dynamic UI Messaging:** Users can input custom "Hit" and "Miss" text via Tkinter dialogs before the game launches.
* **Interactive Environment:** Features a draggable slingshot band, destructible target blocks, and an explosive area-of-effect impulse when the target is successfully hit.
* **Reset Mechanics:** Quickly restart the level by pressing the `R` key.

## 🛠️ Tech Stack

* **Python 3**
* **Pygame:** Rendering the 2D environment, shapes, text, and handling the game loop / input events.
* **Pymunk:** 2D physics simulation (handling `Body`, `Shape`, `Space`, gravity, and collision callbacks).
* **Tkinter:** Native GUI popups for pre-game configuration (File Explorer and Text Input).

## 🎮 How to Play

1.  **Run the script.** A file explorer window will appear.
2.  **Select an image** (.png, .jpg) to be your projectile (it will be scaled to 80x80). If you cancel, it defaults to a red circle.
3.  **Enter custom text** for when you successfully hit the green target, and when you miss.
4.  Once the Pygame window opens, **click and drag** near the slingshot base.
5.  **Release the mouse** to apply an impulse and fire the projectile.
6.  Hit the green target to trigger a physics explosion! If your projectile falls off-screen without hitting the target, you miss.
7.  Press **`R`** at any time to reset the simulation and shoot again.

## ⚙️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YourUsername/PySlingshot-Physics.git](https://github.com/YourUsername/PySlingshot-Physics.git)
   cd PySlingshot-Physics
