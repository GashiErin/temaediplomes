# Performance Comparison: OpenCV vs Pillow for Image Processing

This project implements a comprehensive benchmarking framework to compare the performance characteristics of OpenCV and Pillow libraries for various image processing operations. The research focuses on execution time, memory usage, and image quality metrics to provide empirical data for library selection decisions.

## Research Objectives

- Compare execution time between OpenCV and Pillow for common image operations
- Analyze memory consumption patterns during image processing
- Evaluate image quality using SSIM (Structural Similarity Index) metrics
- Provide quantitative data for choosing between the two libraries

## Methodology

The benchmarking framework measures:
- **Execution Time**: Using `time.perf_counter()` for high-precision timing
- **Memory Usage**: Tracking RSS (Resident Set Size) with `psutil`
- **Image Quality**: SSIM comparison between original and processed images
- **Operations Tested**: Resize, rotate, blur, sharpen, grayscale conversion, edge detection

## Setup Instructions

### Prerequisites
- Python 3.13.7
- Windows environment

### Installation
```bash
# Create virtual environment
py -3 -m venv .venv

# Activate and upgrade pip
./.venv/Scripts/python -m pip install --upgrade pip

# Install dependencies
./.venv/Scripts/pip install -r requirements.txt
```

### Running the Application
```bash
# Start the FastAPI server
./.venv/Scripts/python -m uvicorn uvicorn_app:app --reload

# Access API documentation
# Open http://localhost:8000/docs in your browser
```

## API Endpoints

### Image Processing
- `POST /process/upload` - Upload and process images via multipart form
- `POST /process/local` - Process local files with query parameter path
- `GET /files/{name}` - Retrieve processed images

### Analysis and Benchmarking
- `POST /analyze` - Generate performance analysis with charts
- `POST /analyze/visual` - Create visual analysis with SSIM metrics

## Configuration Options

### TransformRequest Parameters
- `resize`: [width, height] - Image resizing dimensions
- `rotate`: angle_degrees - Rotation angle (positive = counter-clockwise)
- `convert_format`: "PNG", "JPEG", etc. - Output format conversion
- `blur`: radius_value - Blur intensity (different for each library)
- `sharpen`: boolean - Apply sharpening filter
- `grayscale`: boolean - Convert to grayscale
- `edge_detection`: boolean - Apply edge detection
- `libraries`: ["opencv", "pillow"] - Which libraries to benchmark
- `repeat`: integer - Number of iterations for performance testing

## File Organization

- `data/` - Input images for processing
- `processed/` - Output images after processing
- `charts/` - Generated performance analysis charts

## Research Findings

The framework generates comprehensive reports including:
- Duration comparison charts
- Memory usage analysis
- Operation breakdown by library
- Statistical summaries
- SSIM quality metrics

## Technical Implementation

- **FastAPI** for REST API framework
- **OpenCV** and **Pillow** for image processing
- **scikit-image** for SSIM calculations
- **matplotlib** for visualization
- **pandas** for data analysis
- **psutil** for system monitoring


