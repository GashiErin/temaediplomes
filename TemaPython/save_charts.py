import base64
import json

# Paste your API response here
api_response = {
    "charts": {
        "duration_comparison": "PASTE_YOUR_BASE64_STRING_HERE",
        "memory_usage": "PASTE_YOUR_BASE64_STRING_HERE",
        "operation_breakdown": "PASTE_YOUR_BASE64_STRING_HERE", 
        "summary_table": "PASTE_YOUR_BASE64_STRING_HERE"
    }
}

# Save charts as PNG files
for chart_name, base64_data in api_response["charts"].items():
    if base64_data != "PASTE_YOUR_BASE64_STRING_HERE":
        image_data = base64.b64decode(base64_data)
        filename = f"{chart_name}.png"
        with open(filename, 'wb') as f:
            f.write(image_data)
        print(f"Saved: {filename}")

print("All charts saved as PNG files!")
