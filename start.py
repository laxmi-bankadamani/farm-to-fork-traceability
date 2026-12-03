from pyngrok import ngrok
import subprocess
import os

# Start ngrok tunnel
public_url = ngrok.connect(8501)
print(f"\n✅ Public URL: {public_url}")
print(f"✅ Share this URL with judges!\n")

# Set environment variable so app knows the public URL
os.environ["PUBLIC_URL"] = str(public_url)

# Start streamlit
subprocess.run(["streamlit", "run", "app.py"])