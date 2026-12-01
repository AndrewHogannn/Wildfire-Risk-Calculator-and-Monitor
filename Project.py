import serial
import csv
import time
import sys

com_port = "COM27"
bit_rate = 115200
file_name = "fire_data_log.csv"

risk_buffer = 2
smooth_factor = 0.7
last_temp = 0

try:
    device = serial.Serial(com_port, bit_rate, timeout=1)
    print("Connected to Microbit sensor on " + com_port)
except:
    print("Error: Microbit not found. Check the USB cable!")
    sys.exit()

print("Logging forest data... Press Ctrl+C to stop.")

f = open(file_name, "w", newline="")
my_writer = csv.writer(f)
my_writer.writerow(["time", "temp", "limit", "status"])

row_count = 0

try:
    while True:
        raw_data = device.readline().decode("utf-8", errors="ignore").strip()
        
        if "," in raw_data:
            clean_data = raw_data.replace('"', '')
            parts = clean_data.split(",")

            if len(parts) < 2:
                continue
            
            current_t = float(parts[0].strip())
            max_limit = float(parts[1].strip())

            smoothed_temp = (smooth_factor * last_temp) + ((1 - smooth_factor) * current_t)

            last_temp = smoothed_temp
            current_t = smoothed_temp
            
            if current_t > (max_limit + risk_buffer):
                risk_status = "CRITICAL_FIRE_RISK"
            elif current_t > max_limit:
                risk_status = "WARNING"
            else:
                risk_status = "NORMAL"

            my_writer.writerow([time.time(), current_t, max_limit, risk_status])
            f.flush()
            
            print("Temp: " + str(round(current_t,2)) + "C | Limit: " + str(max_limit) + "C | Status: " + risk_status)
            row_count = row_count + 1

except KeyboardInterrupt:
    print("\nStopping logger. Total data points collected: " + str(row_count))
finally:
    f.close()

print("\n--- Running Environmental Analysis ---")

read_f = open(file_name, "r")
data_rows = list(csv.DictReader(read_f))
read_f.close()

total = len(data_rows)

if total > 0:
    heatwave_alerts = 0
    strict_limit_alerts = 0

    for r in data_rows:
        try:
            t = float(r["temp"])
            l = float(r["limit"])
        except:
            continue
        
        if (t + 5) > l:
            heatwave_alerts = heatwave_alerts + 1
            
        if t > (l - 3):
            strict_limit_alerts = strict_limit_alerts + 1

    perc_heatwave = round((heatwave_alerts / total) * 100)
    perc_strict = round((strict_limit_alerts / total) * 100)

    print("Data Analysis Results:")
    print("- Scenario 1 (Global Warming +5C): " + str(perc_heatwave) + "% of readings would be dangerous.")
    print("- Scenario 2 (Stricter Limit -3C): " + str(perc_strict) + "% would trigger early warnings.")

    last_temp = float(data_rows[-1]["temp"])
    print("\nFinal Fire Risk Assessment:")
    
    if last_temp > 35:
        print("RESULT: EXTREME RISK - High likelihood of forest fire.")
    elif last_temp > 25:
        print("RESULT: MODERATE RISK - Monitor vegetation moisture.")
    else:
        print("RESULT: LOW RISK - Conditions are stable.")

else:
    print("No data recorded to analyze.")