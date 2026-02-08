# Installation Guide

## Prerequisites

### Python Requirements
- Python 3.6+
- pip package manager

### Go Requirements (for MQTT and WebSocket)
- Go 1.16+
- CGO_ENABLED=0 for static builds

### System Tools
- curl (for detailed timing measurements)
- tshark (optional, for WebSocket TCP analysis)
- ping (optional, for network delay)
- iperf3 (optional, for bandwidth measurement)

## Installation Steps

### 1. Clone Repository
```bash
git clone https://github.com/levouinse/sofinco-latency.git
cd sofinco-latency
```

### 2. Install Python Dependencies
```bash
pip install requests
```

### 3. Build MQTT Latency Tester (Optional)
```bash
cd latency-tester/latency-tester-mqtt
CGO_ENABLED=0 go build -o latency-tester-mqtt-client cmd/client/client.go
CGO_ENABLED=0 go build -o latency-tester-mqtt-server cmd/server/server.go
cd ../..
```

### 4. Build WebSocket Latency Tester (Optional)
```bash
cd latency-tester/latency-tester-websocket/server
go build -o server server.go utility.go
cd ../enhanced-client
go build -o enhanced-client enhanced-client.go
cd ../../..
```

### 5. Make Python Script Executable
```bash
chmod +x sofinco_latency.py
```

## Docker Installation (Alternative)

### MQTT Docker Images
```bash
cd latency-tester/latency-tester-mqtt
docker build -t latency-tester-mqtt-client -f build/client/Dockerfile .
docker build -t latency-tester-mqtt-server -f build/server/Dockerfile .
```

### WebSocket Docker Images
```bash
cd latency-tester/latency-tester-websocket
docker build -t latency-tester-websocket-server -f server/Dockerfile .
docker build -t latency-tester-websocket-client -f enhanced-client/Dockerfile .
```

## Verification

Test the installation:
```bash
python sofinco_latency.py http google.com 5
```

Expected output: Latency measurements with geographic information.

## Troubleshooting

### Python Import Errors
```bash
pip install --upgrade requests urllib3
```

### Go Build Errors
```bash
go mod tidy
go mod download
```

### Permission Denied
```bash
chmod +x sofinco_latency.py
```

### SSL Certificate Errors
The tool disables SSL verification by default for testing purposes. For production use, modify the `verify` parameter in the code.

## Configuration

### MQTT Configuration
Edit command-line flags when running:
- `-broker`: MQTT broker address
- `-messages`: Number of messages to send
- `-delay`: Delay between messages
- `-qos`: QoS level (0, 1, 2)

### WebSocket Configuration
Create a `config.yaml` file:
```yaml
server: "ws://localhost:8080"
messages: 1000
delay: 100ms
size: 1024
```

## Support

For issues and questions, visit: https://github.com/levouinse/sofinco-latency/issues
