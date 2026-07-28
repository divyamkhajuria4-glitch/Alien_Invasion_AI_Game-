import socket
import json
import threading
import time

class LANMultiplayer:
    """Handles networking client/server socket connections for LAN multiplayer."""
    def __init__(self, ai_settings, stats):
        self.settings = ai_settings
        self.stats = stats
        
        self.socket = None
        self.conn = None
        self.is_server = not ai_settings.is_client
        self.running = False
        
        # Shared game coordinates state
        self.remote_ship_x = 0
        self.remote_ship_y = 0
        self.remote_fired = False
        self.remote_score = 0
        self.remote_lives = 3
        
        # Thread
        self.net_thread = None

    def start(self):
        """Starts socket server listener or client connection thread."""
        self.running = True
        self.net_thread = threading.Thread(target=self._network_loop, daemon=True)
        self.net_thread.start()

    def stop(self):
        """Disconnect and stop threads."""
        self.running = False
        if self.conn:
            try:
                self.conn.close()
            except:
                pass
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        if self.net_thread:
            self.net_thread.join(timeout=0.2)

    def _network_loop(self):
        """Standard TCP network thread loop."""
        if self.is_server:
            # Bind and wait for client
            try:
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                self.socket.bind(('0.0.0.0', self.settings.server_port))
                self.socket.listen(1)
                print(f"LAN Server listening on port {self.settings.server_port}...")
                
                # Non-blocking accept check loop
                self.socket.settimeout(1.0)
                while self.running:
                    try:
                        self.conn, addr = self.socket.accept()
                        print(f"Connected to client: {addr}")
                        break
                    except socket.timeout:
                        continue
            except Exception as e:
                print(f"Server bind error: {e}")
                self.running = False
                return
        else:
            # Connect to server
            start_conn = time.time()
            while self.running:
                try:
                    self.conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    self.conn.connect((self.settings.server_ip, self.settings.server_port))
                    print(f"Connected to LAN Server at {self.settings.server_ip}!")
                    break
                except Exception as e:
                    print(f"Waiting to connect to Server: {e}")
                    time.sleep(1.0)
                    if time.time() - start_conn > 10.0:  # Timeout after 10s
                        self.running = False
                        return

        # Synchronous send/recv data loop
        if self.conn:
            self.conn.settimeout(0.5)
            while self.running:
                try:
                    # Prepare status message
                    data_out = {
                        "ship_x": self.local_ship_x,
                        "ship_y": self.local_ship_y,
                        "fired": self.local_fired,
                        "score": self.stats.score,
                        "lives": self.stats.ships_left
                    }
                    # Reset fire flag after sending
                    self.local_fired = False
                    
                    # Send bytes with a delimiter
                    payload = json.dumps(data_out) + "\n"
                    self.conn.sendall(payload.encode('utf-8'))
                    
                    # Receive bytes
                    raw_data = b""
                    while b"\n" not in raw_data:
                        chunk = self.conn.recv(1024)
                        if not chunk:
                            raise ConnectionResetError()
                        raw_data += chunk
                        
                    # Parse bytes
                    data_in = json.loads(raw_data.decode('utf-8').split("\n")[0])
                    self.remote_ship_x = data_in.get("ship_x", 0)
                    self.remote_ship_y = data_in.get("ship_y", 0)
                    self.remote_fired = data_in.get("fired", False)
                    self.remote_score = data_in.get("score", 0)
                    self.remote_lives = data_in.get("lives", 3)
                    
                    time.sleep(0.016)  # ~60 FPS rate limit sync
                except Exception as e:
                    print(f"Multiplayer connection lost: {e}")
                    break
            
            try:
                self.conn.close()
            except:
                pass
        self.running = False

    def sync_local_state(self, x, y, fired):
        """Update coordinates of the local ship so we can send to peer."""
        self.local_ship_x = x
        self.local_ship_y = y
        if fired:
            self.local_fired = True
