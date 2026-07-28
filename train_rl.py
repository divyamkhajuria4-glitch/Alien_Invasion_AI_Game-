import os
import sys

# Dynamic checks for libraries
SB3_AVAILABLE = False
try:
    from stable_baselines3 import PPO
    SB3_AVAILABLE = True
except ImportError:
    pass

from rl_env import AlienInvasionEnv

def train_agent():
    """Trains the alien agent using Stable-Baselines3 PPO on the custom Gymnasium environment."""
    if not SB3_AVAILABLE:
        print("Error: stable-baselines3 is not installed.")
        print("Please install it via: pip install stable-baselines3 gymnasium torch")
        sys.exit(1)
        
    print("Initializing environment and training agent...")
    env = AlienInvasionEnv()
    
    # Initialize PPO model
    # MlpPolicy is standard Multi-Layer Perceptron policy neural network
    model = PPO("MlpPolicy", env, verbose=1, learning_rate=0.0003, n_steps=2048)
    
    print("Training model for 50,000 steps (PPO)...")
    try:
        model.learn(total_timesteps=50000)
        
        # Save model
        model_path = "alien_ppo_model"
        model.save(model_path)
        print(f"Training completed successfully! Saved model to {model_path}.zip")
    except KeyboardInterrupt:
        print("Training interrupted. Saving current progress...")
        model.save("alien_ppo_model_interrupted")
        print("Saved current checkpoint to alien_ppo_model_interrupted.zip")
    except Exception as e:
        print(f"An error occurred during training: {e}")

if __name__ == "__main__":
    train_agent()
