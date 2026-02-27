import requests
import threading
import os
import time

flag = True
flag_lock = threading.Lock()
# Streaming URL -> change this if endpoint ever changes
STREAMING_URL = "https://streaming.live365.com/a05133"
# Data URL -> change this if endpoint ever changes
DATA_URL = "https://api.live365.com/station/a05133"
# File name -> change this if you want to rename the mp3 to something else
DEFAULT_FILE_NAME = "show_recording_4.mp3"

# Keyboard listening thread
def handle():
    global flag
    input("Press enter to stop recording: ")
    # Send signal to main to stop
    with flag_lock:
        flag = False

def data_handler():
    while True:
        # Termination of thread
        with flag_lock:
            if not flag:
                break
        res = requests.get(DATA_URL).json()

        # System specific clear command
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")
        
        # Data output
        print(r"""
              ______   _______    ______   __    __   ______   ________ 
             /      \ |       \  /      \ |  \  |  \ /      \ |        \
            |  $$$$$$\| $$$$$$$\|  $$$$$$\| $$  | $$|  $$$$$$\| $$$$$$$$
            | $$__| $$| $$__| $$| $$  | $$| $$  | $$| $$___\$$| $$__    
            | $$    $$| $$    $$| $$  | $$| $$  | $$ \$$    \ | $$  \   
            | $$$$$$$$| $$$$$$$\| $$  | $$| $$  | $$ _\$$$$$$\| $$$$$   
            | $$  | $$| $$  | $$| $$__/ $$| $$__/ $$|  \__| $$| $$_____ 
            | $$  | $$| $$  | $$ \$$    $$ \$$    $$ \$$    $$| $$     \
             \$$   \$$ \$$   \$$  \$$$$$$   \$$$$$$   \$$$$$$  \$$$$$$$$
        """)
        print(f"Time: {time.asctime(time.localtime())}")
        print(f"Listeners: {res.get('listeners', '0')}")
        current_track = res.get("current-track")
        if current_track:
            print(f"Current track: {res['current-track']['title']} - {res['current-track']['artist']}")
        print("Press enter to stop recording: ")
        
        # Delay
        time.sleep(5.0)

def main():   
    thread = threading.Thread(target=handle, args=())
    data_thread = threading.Thread(target=data_handler, args=())
    thread.start()
    data_thread.start()
    with requests.get(STREAMING_URL, stream=True, allow_redirects=True) as audio_stream:
        with open(DEFAULT_FILE_NAME, "wb") as file:
            # Stream into file 1KB at a time
            for chunk in audio_stream.iter_content(chunk_size=1024):
                with flag_lock:
                    # Check for signal
                    if not flag:
                        print("Stop received, recording ending...")
                        break
                # Don't write empty chunks
                if chunk:
                    file.write(chunk)
    thread.join()
    data_thread.join()
    print(f"File successfully saved as {DEFAULT_FILE_NAME} in current directory.")

if __name__ == "__main__":
    main() 