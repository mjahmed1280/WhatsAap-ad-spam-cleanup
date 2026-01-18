import streamlit as st
import subprocess
import threading
import os
import time
import qrcode
from PIL import Image

# Page config
st.set_page_config(
    page_title="WhatsApp AdBlocker & Cleaner",
    page_icon="🟢",
    layout="wide"
)

# --- Process Manager ---
class ProcessManager:
    def __init__(self):
        self.process = None
        self.logs = []
        self.qr_data = None
        self.running = False
        self.active_script = None
        self._lock = threading.Lock()

    def is_alive(self):
        if self.process:
            return self.process.poll() is None
        return False

    def run_script(self, script_name, dry_run=False):
        if self.is_alive():
            st.warning(f"A process ({self.active_script}) is already running. Stop it first.")
            return

        self.logs = []
        self.qr_data = None
        self.active_script = script_name
        self.running = True

        env = os.environ.copy()
        if dry_run:
            env['DRY_RUN'] = 'true'

        # Determine command
        # running from root, so target is in backend/
        # We set CWD to backend/ so node_modules resolution works simply
        cmd = ['node', script_name]

        try:
            # CREATE_NO_WINDOW prevents a popup terminal on Windows
            creation_flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                cwd=os.path.join(os.getcwd(), 'backend'),
                env=env,
                creationflags=creation_flags
            )

            # Start reader thread
            t = threading.Thread(target=self._reader_thread)
            t.daemon = True
            t.start()

        except Exception as e:
            self.logs.append(f"❌ Failed to start process: {e}")
            self.running = False

    def _reader_thread(self):
        try:
            while self.process:
                line = self.process.stdout.readline()
                if not line:
                    if self.process.poll() is not None:
                        break
                    continue
                
                clean_line = line.strip()
                # Check for QR Code
                if "QR_CODE_DATA:" in line:
                    parts = line.split("QR_CODE_DATA:")
                    if len(parts) > 1:
                        self.qr_data = parts[1].strip()
                        # Don't append raw QR string to logs to keep it clean
                        continue
                
                # Append to logs
                with self._lock:
                    self.logs.append(clean_line)
                    # Keep log size manageable
                    if len(self.logs) > 1000:
                        self.logs.pop(0)

        except Exception as e:
            with self._lock:
                self.logs.append(f"❌ Reader thread error: {e}")
        finally:
            self.running = False
            self.active_script = None

    def stop(self):
        if self.process and self.is_alive():
            self.process.terminate()
            # Wait a bit
            time.sleep(1)
            if self.is_alive():
                self.process.kill()
            self.logs.append("🛑 Process stopped by user.")
        self.running = False
        self.active_script = None

    def get_logs(self):
        with self._lock:
            return list(self.logs)

# --- Singleton ---
@st.cache_resource
def get_manager():
    return ProcessManager()

manager = get_manager()

# --- UI Layout ---

st.title("🟢 WhatsApp AdBlocker & Cleaner")
st.markdown("Run your WhatsApp automation tools from this dashboard.")

# Sidebar Controls
with st.sidebar:
    st.header("Control Panel")
    
    st.subheader("Options")
    dry_run = st.checkbox("Dry Run Mode", value=True, help="If checked, no chats will be actually deleted or archived.")
    
    st.subheader("Actions")
    
    if st.button("🚀 Run Chat Cleanup", use_container_width=True):
        manager.run_script("index.js", dry_run=dry_run)

    if st.button("👀 Start Watcher", use_container_width=True):
        manager.run_script("watch.js", dry_run=dry_run)

    if st.button("📦 Archive Promos", use_container_width=True):
        manager.run_script("archive-promo.js", dry_run=dry_run)

    st.divider() 
    
    if st.button("🛑 Stop Process", type="primary", use_container_width=True):
        manager.stop()
        st.rerun()

    if st.button("🔓 Logout Session", use_container_width=True):
        manager.run_script("logout.js")


# Main Display
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Console Output")
    
    # Auto-refresh mechanism
    if manager.is_alive():
        time.sleep(1) # Simple poll interval
        st.rerun()
    
    logs = manager.get_logs()
    if logs:
        # Display logs in a code block
        log_text = "\n".join(logs)
        st.text_area("Logs", log_text, height=500, label_visibility="collapsed")
    else:
        st.info("No logs yet. Start a process from the sidebar.")

with col2:
    st.subheader("Status")
    
    if manager.is_alive():
        st.success(f"Running: {manager.active_script}")
        st.spinner("Processing...")
    else:
        st.warning("Stopped")

    # QR Code Display
    if manager.qr_data:
        st.subheader("Scan QR Code")
        try:
            qr = qrcode.QRCode(box_size=10, border=4)
            qr.add_data(manager.qr_data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            st.image(img.get_image(), caption="Scan with WhatsApp")
        except Exception as e:
            st.error(f"Error generating QR: {e}")
