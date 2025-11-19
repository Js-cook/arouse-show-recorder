import requests
import threading

flag = True
flag_lock = threading.Lock()
# Streaming URL -> change this if endpoint ever changes
STREAMING_URL = "https://streaming.live365.com/a05133"
# File name -> change this if you want to rename the mp3 to something else
DEFAULT_FILE_NAME = "show_recording.mp3"

# Keyboard listening thread
def handle():
    global flag
    input("Press enter to stop recording: ")
    # Send signal to main to stop
    with flag_lock:
        flag = False


def main():   
    thread = threading.Thread(target=handle, args=())
    thread.start()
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
    print("File successfully saved as show_recording.mp3 in current directory")

if __name__ == "__main__":
    main() 