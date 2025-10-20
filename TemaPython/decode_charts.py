import base64

# Replace with your actual base64 strings from the API response
duration_chart = "PASTE_YOUR_DURATION_BASE64_HERE"
memory_chart = "PASTE_YOUR_MEMORY_BASE64_HERE"
breakdown_chart = "PASTE_YOUR_BREAKDOWN_BASE64_HERE"
summary_chart = "PASTE_YOUR_SUMMARY_BASE64_HERE"

charts = {
    "duration_comparison": duration_chart,
    "memory_usage": memory_chart,
    "operation_breakdown": breakdown_chart,
    "summary_table": summary_chart
}

# Save each chart as a PNG file
for name, base64_data in charts.items():
    if base64_data != f"PASTE_YOUR_{name.upper()}_BASE64_HERE":
        try:
            image_data = base64.b64decode(base64_data)
            filename = f"{name}.png"
            with open(filename, 'wb') as f:
                f.write(image_data)
            print(f"Saved: {filename}")
        except Exception as e:
            print(f"Error saving {name}: {e}")

print("Charts saved as PNG files!")
