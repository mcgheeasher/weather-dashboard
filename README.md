# Weather Dashboard

A web-based Weather Dashboard hosted on an AWS EC2 instance.

## Features

- Enter any city worldwide to view current weather
- Displays:
  - City name
  - Temperature (°F)
  - Weather icon
  - City background image
- Snow and rain overlays for weather effects
- Built with Python, Flask, HTML/CSS
- Uses OpenWeatherMap API for weather
- Uses Pexels API for city images

## Deployment

- Hosted on AWS EC2 (Amazon Linux 2, t2.micro)
- Publicly accessible via instance IP
- Secured via SSH key and security group rules

## How to Run

1. Clone the repo
2. Install Python 3 and dependencies:
   ```bash
   pip install flask requests

# Weather Dashboard

A web-based Weather Dashboard hosted on an AWS EC2 instance.

## Features

- Enter any city worldwide to view current weather
- Displays:
  - City name
  - Temperature (°F)
  - Weather icon
  - City background image
- Snow and rain overlays for weather effects
- Built with Python, Flask, HTML/CSS
- Uses OpenWeatherMap API for weather
- Uses Pexels API for city images

## Deployment

- Hosted on AWS EC2 (Amazon Linux 2, t2.micro)
- Publicly accessible via instance IP
- Secured via SSH key and security group rules

## How to Run

1. Clone the repo
2. Install Python 3 and dependencies:
   ```bash
   pip install flask requests
Set your API keys in app.py (OpenWeatherMap & Pexels)

Run the app:

sudo python3 app.py


Visit http://<EC2_PUBLIC_IP> in your browser


---

### **3️⃣ Save and exit**  
- Press `Ctrl+O` → Enter → `Ctrl+X`  

---

### **4️⃣ Stage, commit, and push**

```bash
git add README.md
git commit -m "Add README.md with project details"
git push

