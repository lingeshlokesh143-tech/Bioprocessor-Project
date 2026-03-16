import webview
import threading
import sys
import os
import subprocess
from time import sleep

def start_streamlit():
    # Provide the path to your streamlit application
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.py')
    os.system(f'{sys.executable} -m streamlit run "{script_path}" --server.port 8501 --server.headless true')

if __name__ == '__main__':
    # Start streamlit server in a separate thread
    t = threading.Thread(target=start_streamlit)
    t.daemon = True
    t.start()
    
    # Wait for the server to start (simple sleep, could be improved by polling the port)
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
