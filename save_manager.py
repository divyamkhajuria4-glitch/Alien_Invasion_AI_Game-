import json
import os

class SaveManager:
    """Manages local JSON file save and load system for game profiles."""
    def __init__(self, save_dir='.'):
        self.save_path = os.path.join(save_dir, 'game_profiles.json')
        self.profiles = {}
        self.load_all_profiles()

    def load_all_profiles(self):
        """Loads all profiles from the JSON save file."""
        if os.path.exists(self.save_path):
            try:
                with open(self.save_path, 'r') as f:
                    self.profiles = json.load(f)
            except Exception as e:
                print(f"Error loading profiles: {e}")
                self.profiles = {}
        else:
            self.profiles = {}

    def get_profile_names(self):
        """Returns list of profile names."""
        return list(self.profiles.keys()) if self.profiles else ["Pilot 1"]

    def save_profile(self, profile_name, level, score, lives, achievements):
        """Saves current statistics to a specific profile."""
        self.profiles[profile_name] = {
            "level": level,
            "score": score,
            "lives": lives,
            "achievements": achievements
        }
        
        try:
            with open(self.save_path, 'w') as f:
                json.dump(self.profiles, f, indent=4)
        except Exception as e:
            print(f"Error writing profile data: {e}")

    def load_profile(self, profile_name):
        """Loads profile data. Returns dictionary of stats or default dict."""
        self.load_all_profiles()
        if profile_name in self.profiles:
            return self.profiles[profile_name]
        return {
            "level": 1,
            "score": 0,
            "lives": 3,
            "achievements": []
        }

    def append_analytics(self, profile_name, score, accuracy, kills, survival_time):
        """Appends stats to dynamic file history for streamlit dashboard visualization."""
        csv_path = os.path.join(os.path.dirname(self.save_path), 'game_analytics.csv')
        file_exists = os.path.exists(csv_path)
        
        import datetime
        date_str = datetime.date.today().strftime("%Y-%m-%d")
        
        try:
            with open(csv_path, 'a') as f:
                if not file_exists:
                    f.write("Date,Profile,Score,Accuracy,Kills,SurvivalTime\n")
                f.write(f"{date_str},{profile_name},{score},{accuracy:.2f},{kills},{survival_time:.1f}\n")
        except Exception as e:
            print(f"Error appending analytics: {e}")
