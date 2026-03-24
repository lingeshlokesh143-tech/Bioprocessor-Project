import webview
import threading
import sys
import os
import multiprocessing
from time import sleep

def start_streamlit():
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.py')
    
    # We must set sys.argv so streamlit knows what to run
    sys.argv = [
        "streamlit", 
        "run", 
        script_path, 
        "--server.port", "8501", 
        "--server.headless", "true",
        "--global.developmentMode", "false"
    ]
    
    # Import streamlit cli and run it in this thread
    from streamlit.web import cli as stcli
    try:
        stcli.main()
    except SystemExit:
        pass

if __name__ == '__main__':
    # CRITICAL: Fix for infinite spawning in PyInstaller!
    multiprocessing.freeze_support()
    
    # Start streamlit server in a separate thread
    t = threading.Thread(target=start_streamlit)
    t.daemon = True
    t.start()
    
    # Wait for the server to spin up
    sleep(3)
    
    # Create the webview window
    webview.create_window(
        'In-Silico Bioreactor', 
        'http://localhost:8501',
        width=1200, 
        height=800,
        min_size=(800, 600)
    )
    
    # Start the application loop
    webview.start()
    
    # Force process exit when the window is closed
    os._exit(0)
