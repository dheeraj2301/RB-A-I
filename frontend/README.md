# RBI Circular Chatbot Frontend

This is the Streamlit frontend for the RBI Circular Chatbot.

## Setup

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

2. Create a `.env` file with the following content:

```
API_URL=http://127.0.0.1:8000
```

You can adjust the API URL if your backend is running on a different host or port.

## Running the Application

To run the Streamlit app:

```bash
streamlit run app.py
```

This will start the Streamlit server and open the application in your default web browser.

## Features

- **Chat**: Ask questions about RBI circulars with team-specific context
- **Upload**: Upload and process new RBI circulars
- **Circulars**: View all processed circulars and their status
- **Latest Summary**: View a summary of the most recently processed circular

## Troubleshooting

- Make sure the backend API is running before starting the frontend
- Check the `.env` file to ensure the API URL is correct
- If you encounter any issues with API connections, check the console for error messages
