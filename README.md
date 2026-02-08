# Sofinco Latency

Integrated latency measurement tool for web servers, APIs, and network endpoints. Combines HTTP/HTTPS testing, MQTT, WebSocket, and detailed curl timing analysis with geographic distance calculation.

## Features

- **HTTP/HTTPS Latency Testing**: Measure response times with detailed statistics (min, max, average)
- **Geographic Information**: Display location details of both local and remote hosts
- **Distance Calculation**: Calculate approximate distance between endpoints
- **Detailed Timing**: Curl-based breakdown of connection phases
- **MQTT Latency Testing**: Measure latency using MQTT publish/subscribe
- **WebSocket Testing**: Full-duplex communication latency measurement with TCP/network metrics
- **Status Code Tracking**: Monitor HTTP response codes across multiple attempts

## Quick Start

### HTTP Latency Test
```bash
python sofinco_latency.py http github.com 10
```

### Detailed Curl Timing
```bash
python sofinco_latency.py curl https://github.com
```

### MQTT Latency Test
```bash
# Start server
./latency-tester/latency-tester-mqtt/latency-tester-mqtt-server -broker tcp://broker:1883

# Run client
./latency-tester/latency-tester-mqtt/latency-tester-mqtt-client -broker tcp://broker:1883 -messages 100
```

### WebSocket Latency Test
```bash
# Start server
./latency-tester/latency-tester-websocket/server/server -port 8080

# Run client
./latency-tester/latency-tester-websocket/enhanced-client/enhanced-client -config config.yaml
```

## Output Example

```
Given host address: https://github.com

Connected to https://github.com at 140.82.121.3:443

Remote Host Details
Country      : Germany
City         : Hesse
Timezone     : Europe/Berlin
ISP          : GitHub, Inc.
Organization : GitHub, Inc.
Latitude     : 50.1109
Longitude    : 8.68213

Local Host Details
Country      : Turkey
City         : Istanbul
Timezone     : Europe/Istanbul
ISP          : Example ISP
Organization : Example Org
Latitude     : 41.0082
Longitude    : 28.9784

Distance: 2553.3 km

         1  0.2121   s [200]
         2  0.1873   s [200]
         3  0.1925   s [200]
         4  0.1911   s [200]
         5  0.1936   s [200]

Results
       Min  0.1873   s
       Max  0.2121   s
   Average  0.1953   s

Status 200 occurred 5 times.
```

## Configuration

### MQTT Options
- Broker address and credentials
- Message size (request/response)
- Delay between messages
- Number of messages
- QoS level

### WebSocket Options
- Server port
- Message frequency and size
- Metrics: E2E application delay, TCP delay (tshark), Network delay (ping), Bandwidth (iperf3)
- YAML configuration file support

## Repository

https://github.com/levouinse/sofinco-latency

## Notes

- Measurements are in seconds
- HTTP/HTTPS auto-detection (defaults to HTTPS)
- SSL verification disabled by default for testing
- Geographic data provided by ip-api.com
- Distance calculation uses Haversine formula (Earth radius: 6373 km)
