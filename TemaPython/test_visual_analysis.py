#!/usr/bin/env python3
"""
Test script for the Image Processing API with Visual Analysis
This script will process an image and generate visual charts
"""

import requests
import json
import base64
from pathlib import Path

# API Configuration
API_BASE_URL = "http://localhost:8000"
IMAGE_PATH = "erininipinsta44.png"  # Using one of your existing images

def test_visual_analysis():
    """Test the complete visual analysis workflow"""
    
    print("Starting Visual Analysis Test...")
    print("=" * 50)
    
    # Step 1: Process an image with your specified parameters
    print("Step 1: Processing image...")
    
    process_data = {
        "resize": [800, 600],  # Fixed resize values instead of null
        "rotate": 0,
        "convert_format": "PNG",
        "blur": 2.0,  # Added some blur for interesting results
        "sharpen": False,
        "grayscale": True,  # Enable grayscale for visual variety
        "edge_detection": False,
        "libraries": ["opencv", "pillow"]  # Test both libraries
    }
    
    try:
        # Process the image
        process_url = f"{API_BASE_URL}/process/local"
        process_params = {"path": IMAGE_PATH}
        
        response = requests.post(
            process_url, 
            params=process_params,
            json=process_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            process_result = response.json()
            print("Image processing successful!")
            print(f"Processed {len(process_result['results'])} libraries")
            
            # Step 2: Get visual analysis
            print("\nStep 2: Generating visual analysis...")
            
            analyze_url = f"{API_BASE_URL}/analyze"
            analyze_response = requests.post(
                analyze_url,
                json=process_result,
                headers={"Content-Type": "application/json"}
            )
            
            if analyze_response.status_code == 200:
                analysis_result = analyze_response.json()
                print("Visual analysis successful!")
                
                # Display results
                print("\nAnalysis Results:")
                print("=" * 30)
                print(f"Total Results: {analysis_result['total_results']}")
                print(f"Libraries Used: {', '.join(analysis_result['libraries_used'])}")
                
                # Show insights
                print("\nKey Insights:")
                for insight in analysis_result['insights']:
                    print(f"   {insight}")
                
                # Show available charts
                print(f"\nAvailable Visual Charts:")
                for chart_name, description in analysis_result['chart_descriptions'].items():
                    print(f"   {chart_name}: {description}")
                
                # Save charts to files
                print(f"\nSaving visual charts...")
                save_charts(analysis_result['visual_charts'])
                
                print("\nVisual Analysis Complete!")
                print("Charts saved to: charts/ directory")
                
            else:
                print(f"Analysis failed: {analyze_response.status_code}")
                print(analyze_response.text)
                
        else:
            print(f"Image processing failed: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("Connection failed! Make sure the server is running at http://localhost:8000")
    except Exception as e:
        print(f"Error: {e}")

def save_charts(charts_data):
    """Save base64 charts as image files"""
    charts_dir = Path("charts")
    charts_dir.mkdir(exist_ok=True)
    
    for chart_name, base64_data in charts_data.items():
        try:
            # Decode base64 to image
            image_data = base64.b64decode(base64_data)
            
            # Save to file
            chart_path = charts_dir / f"{chart_name}.png"
            with open(chart_path, 'wb') as f:
                f.write(image_data)
            
            print(f"   Saved: {chart_path}")
            
        except Exception as e:
            print(f"   Failed to save {chart_name}: {e}")

def test_simple_endpoint():
    """Test basic API connectivity"""
    try:
        response = requests.get(f"{API_BASE_URL}/")
        if response.status_code == 200:
            print("API is running and accessible!")
            return True
        else:
            print(f"API returned status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("Cannot connect to API. Make sure server is running!")
        return False

if __name__ == "__main__":
    print("Image Processing API - Visual Analysis Test")
    print("=" * 50)
    
    # Test API connectivity first
    if test_simple_endpoint():
        print()
        test_visual_analysis()
    else:
        print("\n💡 To start the server, run:")
        print("   .\\.venv\\Scripts\\python -m uvicorn uvicorn_app:app --reload")
