AetherBOTAI -> Delta Exchange India Personal Bridge Server
==========================================================

WHAT THIS DOES:
Lets your AetherBOTAI app place real BUY LONG / SELL SHORT / CLOSE ALL orders
on your personal Delta Exchange India account (Demo Testnet or Live).

5-STEP SETUP (ONE-TIME):
1. Host these files on any Indian server with a static Indian IP
   (e.g. AWS EC2 Mumbai / Lightsail Mumbai / Oracle Cloud Mumbai / Indian VPS).
   Install & run:
     pip install -r requirements.txt
     export DELTA_API_KEY="your_key"
     export DELTA_API_SECRET="your_secret"
     export BRIDGE_PIN="choose_a_4_to_8_digit_pin"
     export DELTA_MODE="testnet"   # change to "live" ONLY after testing on Demo!
     gunicorn -b 0.0.0.0:5000 server:app

2. Open http://<YOUR-SERVER-IP>:5000/my-ip in Chrome to see your server's IP.
3. Log into Delta Exchange India (Demo Testnet first: testnet.delta.exchange)
   -> API Management -> Create API Key -> enable Read + Trading -> paste that IP once.
4. Open your AetherBOTAI app -> Connectors tab -> Delta Direct Trade -> Bridge Setup.
5. Enter your Server URL and your Bridge PIN -> tap "Test & Save".
   Now you can tap BUY LONG, SELL SHORT, or CLOSE ALL straight from AetherBOTAI.

SECURITY NOTE:
- Never share your DELTA_API_SECRET or BRIDGE_PIN.
- Always test on DELTA_MODE=testnet before switching to live.
