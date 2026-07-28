# 🛸 Alien Invasion AI - Upgraded Edition

A highly feature-rich, modernized implementation of the classic **Alien Invasion** game built on **Pygame**, featuring advanced capabilities such as **Computer Vision (CV) Gesture Controls**, **Reinforcement Learning (Gymnasium + Stable-Baselines3)**, **LAN Multiplayer**, **Dynamic Sound Synthesis**, a **Particle System**, and a **Streamlit Web Dashboard** for pilot flight analytics.

Developed by **Divyam Khajuria**.

---

## 🚀 Key Features

*   **🎮 Dual-Player Local Co-op & LAN Multiplayer**: Play locally on the same screen (Keyboard controls for Player 1 & 2) or connect over a Local Area Network (LAN) using a TCP client/server socket architecture.
*   **📷 Computer Vision Gesture Controls**: Use your webcam to control the ship using hand gestures! Powered by `OpenCV` and `MediaPipe` running in a concurrent background thread.
*   **🧠 Reinforcement Learning (RL)**: Features a custom `Gymnasium` environment (`AlienInvasionEnv`) modeling the combat, and training pipelines using Stable-Baselines3 (`PPO`) to train intelligent agents.
*   **📊 Streamlit Analytics Dashboard**: A web-based pilot analytics app to view missions flown, high scores, accuracy trends, survival durations, and pilot leaderboards powered by `Plotly` graphs.
*   **👾 Dynamic Alien Hierarchy & Boss Fights**: Face diverse alien types (Normal, Fast, Flying) and survive intense Boss Battles featuring dynamic health bars and unique projectile attack patterns.
*   **⚡ Power-Up System**: Boost your gameplay with three collectable drops:
    *   🛡️ **Shield**: Invincibility bubble.
    *   🔫 **Triple-Shot**: Launches three bullets in a spread.
    *   ⏳ **Slow-Motion**: Slows down the speed of incoming alien forces.
*   **✨ Particle System**: Immersive visual feedback with screen-space particle effects for ship thrusters, alien explosions, power-up collections, and menu backgrounds.
*   **🎵 Procedural Sound Synthesis**: Built-in sound manager synthesizing sound effects and music procedurally via `numpy` sound waves, eliminating external audio asset dependencies.
*   **💾 Profile & Save State System**: File-based profile system (`JSON` format) to save and load pilot progress, high scores, and achievement unlock states.
*   **🌐 Localization Support**: Multilingual UI supports English (EN), Spanish (ES), and other localizations.

---

## 📂 Project Architecture

Here is the outline of the codebase structure:

*   **`alien_invasion.py`**: Main entry point initializing Pygame, starting CV threads, LAN connections, particle systems, menu layouts, and the game loop.
*   **`settings.py`**: Centralized configuration store for screen dimensions, entity speed coefficients, localizations, and power-up variables.
*   **`game_stats.py`**: Tracks live game statistics (score, level, ships remaining, active power-ups).
*   **`scoreboard.py`**: Visual HUD displaying current scores, high scores, levels, lives, and multiplayer statistics.
*   **`ship.py`**: Class defining player spacecraft behavior, bounds checking, and shield overlays.
*   **`bullet.py`**: Bullet physics and drawing routines for player and enemy lasers.
*   **`alien.py`** & **`boss.py`**: AI opponent configurations, movement matrices, and health bars.
*   **`game_functions.py`**: Primary controller logic managing collisions, keypresses, button clicks, and frame rendering.
*   **`cv_controller.py`**: Integrates webcam frames, landmarks detection, and translates spatial hand coordinates to Pygame inputs.
*   **`rl_env.py`** & **`train_rl.py`**: Gymnasium simulation wrapper and PPO model training script.
*   **`multiplayer.py`**: Networking protocol for TCP packet serialization and state synchronization.
*   **`analytics_app.py`**: Streamlit application rendering performance dashboards.
*   **`save_manager.py`**: Manages JSON data serialization for high scores and achievements.
*   **`sound_manager.py`**: Generates and mixes synthetic sound waves in real-time.
*   **`particle_system.py`**: Renders dynamic space dust and explosion effects.
*   **`powerup.py`**: Handles dynamic item drops, movement, and collision side-effects.

---

## 🔧 Installation & Setup

Ensure you have **Python 3.8+** installed. Clone the repository and install the dependencies:

```bash
pip install pygame numpy pandas streamlit plotly
```

### Optional Packages (For Advanced Features)
If you wish to use **Webcam Gesture Control** or **Reinforcement Learning**:
```bash
# For Webcam Gesture Controls
pip install opencv-python mediapipe

# For Reinforcement Learning Agent Training
pip install stable-baselines3 gymnasium torch
```

---

## 🎮 How to Play

Run the main game:
```bash
python alien_invasion.py
```

### Controls Layout

| Action | Player 1 (Left / Main) | Player 2 (Right / Co-op) |
| :--- | :--- | :--- |
| **Move Left** | `←` Left Arrow | `A` Key |
| **Move Right** | `→` Right Arrow | `D` Key |
| **Fire Laser** | `Spacebar` | `Left Shift` |
| **Pause Game** | `Escape` | `Escape` |
| **Restart Game** | `R` (on Game Over) | `R` (on Game Over) |

---

## 📹 Webcam Gesture Control

1. Launch the game and click the **Settings** button on the Main Menu.
2. Toggle **Gesture Control** to **ON**.
3. Allow access to your webcam.
4. **Controls**:
    *   Position your hand in the webcam field of view.
    *   **Move Left / Right**: Shift your hand to the left or right of the frame center.
    *   **Shoot**: Raise your index finger up to fire.

---

## 🧠 Reinforcement Learning (RL)

Train an AI agent (alien) using Proximal Policy Optimization (PPO):

```bash
python train_rl.py
```
This trains a model using Stable-Baselines3 on the simulated environment (`AlienInvasionEnv`) for 50,000 steps and saves the trained weights to `alien_ppo_model.zip`.

---

## 📊 Analytics Dashboard

Launch the Streamlit dashboard to analyze pilot profiles and score trends:

```bash
streamlit run analytics_app.py
```
This starts a web application in your browser (usually at `http://localhost:8501`) showing key metrics, mission counts, and interactive graphs.
