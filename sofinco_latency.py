#!/usr/bin/env python3
import sys
import json
import subprocess
import os
import socket
from time import time, sleep
from math import sin, cos, sqrt, atan2, radians
from collections import Counter
from urllib.parse import urlparse
import requests
from requests.models import MissingSchema
from requests.packages.urllib3.exceptions import MaxRetryError
from urllib3.exceptions import InsecureRequestWarning

requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

class HostInformation:
    def __init__(self, host, timeout):
        self.Host = host
        self.Timeout = timeout
        self.IPAddress = ""
        self.Port = 0
        self.Country = ""
        self.City = ""
        self.Timezone = ""
        self.ISP = ""
        self.Organization = ""
        self.Latitude = ""
        self.Longitude = ""

    def MakeRequest(self, host):
        try:
            response = requests.get(host, timeout=self.Timeout, verify=False)
        except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectTimeout, 
                MaxRetryError, MissingSchema, requests.exceptions.ConnectionError) as e:
            print(f"[ERROR] {type(e).__name__}")
            return None
        return response

    def SetHostInformation(self):
        if self.Host:
            response = self.MakeRequest(self.Host)
            if not response:
                return -1
            
            # Extract IP and port from URL
            parsed = urlparse(self.Host)
            hostname = parsed.hostname or parsed.netloc.split(':')[0]
            try:
                self.IPAddress = socket.gethostbyname(hostname)
                self.Port = parsed.port or (443 if parsed.scheme == 'https' else 80)
            except:
                print("[ERROR] Could not resolve hostname")
                return -1

        geoInfoResponse = self.MakeRequest("http://ip-api.com/json/" + self.IPAddress)
        if not geoInfoResponse:
            return -1
        jsonResponse = json.loads(geoInfoResponse.text)
        self.Country = jsonResponse["country"]
        self.City = jsonResponse["regionName"]
        self.Timezone = jsonResponse["timezone"]
        self.Latitude = jsonResponse["lat"]
        self.Longitude = jsonResponse["lon"]
        self.ISP = jsonResponse["isp"]
        self.Organization = jsonResponse["org"]
        return 1

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6373.0
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return R * 2 * atan2(sqrt(a), sqrt(1-a))

def measure_http(url, attempts, timeout=5):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    print(f"\nGiven host address: {url}\n")
    
    remoteHost = HostInformation(url, timeout)
    if remoteHost.SetHostInformation() == -1:
        return
    
    localHost = HostInformation(None, timeout)
    if localHost.SetHostInformation() == -1:
        return

    print(f'Connected to {remoteHost.Host} at {remoteHost.IPAddress}:{remoteHost.Port}\n')
    print(f'Remote Host Details\n{"Country":{13}}: {remoteHost.Country}\n{"City":{13}}: {remoteHost.City}\n{"Timezone":{13}}: {remoteHost.Timezone}\n{"ISP":{13}}: {remoteHost.ISP}\n{"Organization":{13}}: {remoteHost.Organization}\n{"Latitude":{13}}: {remoteHost.Latitude}\n{"Longitude":{13}}: {remoteHost.Longitude}\n')
    print(f'Local Host Details\n{"Country":{13}}: {localHost.Country}\n{"City":{13}}: {localHost.City}\n{"Timezone":{13}}: {localHost.Timezone}\n{"ISP":{13}}: {localHost.ISP}\n{"Organization":{13}}: {localHost.Organization}\n{"Latitude":{13}}: {localHost.Latitude}\n{"Longitude":{13}}: {localHost.Longitude}\n')
    
    distance = calculate_distance(remoteHost.Latitude, remoteHost.Longitude, localHost.Latitude, localHost.Longitude)
    print(f'Distance: {distance:.1f} km\n')

    totalTime, minTime, maxTime = 0, sys.maxsize, -1
    statusCodes = []

    for i in range(attempts):
        try:
            response = requests.get(url, timeout=timeout, verify=False)
            elapsed = response.elapsed.total_seconds()
            totalTime += elapsed
            minTime = min(minTime, elapsed)
            maxTime = max(maxTime, elapsed)
            print(f'{i+1:>10}  {elapsed:<8.4f} s [{response.status_code}]')
            statusCodes.append(response.status_code)
        except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectTimeout, MaxRetryError):
            print(f'{i+1:>10}  timeout')
        except KeyboardInterrupt:
            break

    print(f'\nResults\n{"Min":>10}  {minTime:<8.4f} s\n{"Max":>10}  {maxTime:<8.4f} s\n{"Average":>10}  {totalTime/attempts:<8.4f} s\n')
    for code, count in Counter(statusCodes).items():
        print(f'Status {code} occurred {count} times.')

def measure_curl(url):
    cmd = f'''curl -w "time_namelookup: %{{time_namelookup}}\\ntime_connect: %{{time_connect}}\\ntime_appconnect: %{{time_appconnect}}\\ntime_pretransfer: %{{time_pretransfer}}\\ntime_redirect: %{{time_redirect}}\\ntime_starttransfer: %{{time_starttransfer}}\\ntime_total: %{{time_total}}\\n" -o /dev/null -s {url}'''
    subprocess.run(cmd, shell=True)

def build_mqtt():
    mqtt_path = "latency-tester/latency-tester-mqtt"
    if not os.path.exists(mqtt_path):
        print(f"[ERROR] MQTT source not found at {mqtt_path}")
        return False
    
    print("Building MQTT client and server...")
    os.chdir(mqtt_path)
    
    client_cmd = "CGO_ENABLED=0 go build -o latency-tester-mqtt-client cmd/client/client.go"
    server_cmd = "CGO_ENABLED=0 go build -o latency-tester-mqtt-server cmd/server/server.go"
    
    if subprocess.run(client_cmd, shell=True).returncode != 0:
        print("[ERROR] Failed to build MQTT client")
        return False
    if subprocess.run(server_cmd, shell=True).returncode != 0:
        print("[ERROR] Failed to build MQTT server")
        return False
    
    print("MQTT tools built successfully")
    os.chdir("../..")
    return True

def build_websocket():
    server_path = "latency-tester/latency-tester-websocket/server"
    client_path = "latency-tester/latency-tester-websocket/enhanced-client"
    
    if not os.path.exists(server_path):
        print(f"[ERROR] WebSocket server source not found")
        return False
    
    print("Building WebSocket server...")
    os.chdir(server_path)
    if subprocess.run("go build -o server *.go", shell=True).returncode != 0:
        print("[ERROR] Failed to build WebSocket server")
        return False
    
    os.chdir("../../..")
    print("Building WebSocket client...")
    os.chdir(client_path)
    if subprocess.run("go build -o enhanced-client enhanced-client.go", shell=True).returncode != 0:
        print("[ERROR] Failed to build WebSocket client")
        return False
    
    print("WebSocket tools built successfully")
    os.chdir("../../..")
    return True

def run_mqtt_server(broker, username="", password="", response_size=1024, qos=0):
    mqtt_server = "latency-tester/latency-tester-mqtt/latency-tester-mqtt-server"
    if not os.path.exists(mqtt_server):
        print("[ERROR] MQTT server not built. Run: python sofinco_latency.py build mqtt")
        return
    
    cmd = f"{mqtt_server} -broker {broker} -responseSize {response_size} -qos {qos}"
    if username:
        cmd += f" -username {username} -password {password}"
    
    print(f"Starting MQTT server: {cmd}")
    subprocess.run(cmd, shell=True)

def run_mqtt_client(broker, reps=100, interval=100, request_size=1024, qos=0, log="./mqtt_log.csv", username="", password=""):
    mqtt_client = "latency-tester/latency-tester-mqtt/latency-tester-mqtt-client"
    if not os.path.exists(mqtt_client):
        print("[ERROR] MQTT client not built. Run: python sofinco_latency.py build mqtt")
        return
    
    cmd = f"{mqtt_client} -broker {broker} -reps {reps} -interval {interval} -requestSize {request_size} -qos {qos} -log {log}"
    if username:
        cmd += f" -username {username} -password {password}"
    
    print(f"Starting MQTT client: {cmd}")
    subprocess.run(cmd, shell=True)

def run_websocket_server(port=8080):
    ws_server = "latency-tester/latency-tester-websocket/server/server"
    if not os.path.exists(ws_server):
        print("[ERROR] WebSocket server not built. Run: python sofinco_latency.py build websocket")
        return
    
    cmd = f"{ws_server} -port {port}"
    print(f"Starting WebSocket server on port {port}")
    subprocess.run(cmd, shell=True)

def run_websocket_client(config="config.yaml"):
    ws_client = "latency-tester/latency-tester-websocket/enhanced-client/enhanced-client"
    if not os.path.exists(ws_client):
        print("[ERROR] WebSocket client not built. Run: python sofinco_latency.py build websocket")
        return
    
    cmd = f"{ws_client} -config {config}"
    print(f"Starting WebSocket client with config: {config}")
    subprocess.run(cmd, shell=True)

def print_usage():
    print("""Sofinco Latency - Integrated Latency Measurement Tool

Usage:
  python sofinco_latency.py http <URL> <ATTEMPTS>              - HTTP latency test
  python sofinco_latency.py curl <URL>                         - Detailed curl timing
  python sofinco_latency.py build mqtt                         - Build MQTT tools
  python sofinco_latency.py build websocket                    - Build WebSocket tools
  python sofinco_latency.py build all                          - Build all tools
  python sofinco_latency.py mqtt-server <BROKER>               - Run MQTT server
  python sofinco_latency.py mqtt-client <BROKER> <MESSAGES>    - Run MQTT client
  python sofinco_latency.py ws-server [PORT]                   - Run WebSocket server
  python sofinco_latency.py ws-client <CONFIG>                 - Run WebSocket client

Examples:
  python sofinco_latency.py http github.com 10
  python sofinco_latency.py curl https://github.com
  python sofinco_latency.py build all
  python sofinco_latency.py mqtt-server tcp://localhost:1883
  python sofinco_latency.py mqtt-client tcp://localhost:1883 100
  python sofinco_latency.py ws-server 8080
  python sofinco_latency.py ws-client config.yaml

Repository: https://github.com/levouinse/sofinco-latency""")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)
    
    mode = sys.argv[1].lower()
    
    if mode == "http":
        if len(sys.argv) != 4:
            print("Usage: python sofinco_latency.py http <URL> <ATTEMPTS>")
            sys.exit(1)
        measure_http(sys.argv[2], int(sys.argv[3]))
    elif mode == "curl":
        if len(sys.argv) != 3:
            print("Usage: python sofinco_latency.py curl <URL>")
            sys.exit(1)
        measure_curl(sys.argv[2])
    elif mode == "build":
        if len(sys.argv) != 3:
            print("Usage: python sofinco_latency.py build [mqtt|websocket|all]")
            sys.exit(1)
        target = sys.argv[2].lower()
        if target == "mqtt":
            build_mqtt()
        elif target == "websocket":
            build_websocket()
        elif target == "all":
            build_mqtt()
            build_websocket()
        else:
            print("Invalid build target. Use: mqtt, websocket, or all")
    elif mode == "mqtt-server":
        if len(sys.argv) < 3:
            print("Usage: python sofinco_latency.py mqtt-server <BROKER>")
            sys.exit(1)
        run_mqtt_server(sys.argv[2])
    elif mode == "mqtt-client":
        if len(sys.argv) < 4:
            print("Usage: python sofinco_latency.py mqtt-client <BROKER> <MESSAGES>")
            sys.exit(1)
        run_mqtt_client(sys.argv[2], reps=int(sys.argv[3]))
    elif mode == "ws-server":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8080
        run_websocket_server(port)
    elif mode == "ws-client":
        if len(sys.argv) < 3:
            print("Usage: python sofinco_latency.py ws-client <CONFIG>")
            sys.exit(1)
        run_websocket_client(sys.argv[2])
    else:
        print_usage()
        sys.exit(1)
