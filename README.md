# WhatsApp AdBlocker & Cleaner (Python + Streamlit)

This project provides a modern User Interface for managing your WhatsApp chats, cleaning up business/promotional conversations, and watching for new spam messages. It wraps the powerful `whatsapp-web.js` library with a Python Streamlit UI.

## Features

*   **Chat Cleanup:** Delete chats from business accounts (bulk delete).
*   **Promo Archiver:** Auto-archive chats from Enterprise/Verified business accounts.
*   **Watcher:** Real-time monitoring to auto-archive new promotional messages.
*   **Dry Run Mode:** Safe testing mode (default) to see what would happen without deleting anything.
*   **QR Code Login:** Easy login via QR code displayed directly in the UI.

## Prerequisites

1.  **Node.js:** Required for the backend engine. Ensure `node` is in your system PATH.
2.  **Python 3.8+:** Required for the UI.

## Installation

1.  **Install Python Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Install Backend Dependencies:**
    ```bash
    cd backend
    npm install
    cd ..
    ```

## Usage

1.  **Start the Application:**
    ```bash
    streamlit run app.py
    ```

2.  **Open in Browser:**
    The app should automatically open in your browser (usually `http://localhost:8501`).

3.  **Connect WhatsApp:**
    *   Select an action (e.g., "Run Chat Cleanup" or "Start Watcher").
    *   Wait for the QR code to appear.
    *   Scan it with your WhatsApp mobile app (Linked Devices).

4.  **Manage:**
    *   Use "Dry Run Mode" to test first.
    *   View logs in real-time in the console output panel.
    *   Stop processes using the "Stop Process" button.

## Project Structure

*   `app.py`: Main Python Streamlit application.
*   `backend/`: Contains the Node.js scripts (legacy logic ported for this app).
    *   `index.js`: Logic for chat cleanup.
    *   `watch.js`: Real-time watcher.
    *   `archive-promo.js`: Archiver logic.
*   `requirements.txt`: Python dependencies.

## Troubleshooting

*   **Node not found:** Ensure Node.js is installed and added to PATH.
*   **QR Code not showing:** Check the logs panel. If it says "Scan this QR code", the image should render shortly after.
*   **Chrome errors:** The backend uses Puppeteer. It will download a local Chromium. If it fails, you might need to install dependencies for Puppeteer.

## License

MIT
