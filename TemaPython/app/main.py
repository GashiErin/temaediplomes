from __future__ import annotations

from pathlib import Path
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from . import processing_cv as cvops
from . import processing_pil as pilops
from .config import DATA_DIR, PROCESSED_DIR, DEFAULT_SAVE_FORMAT
from .perf import run_side_by_side
from .schemas import BatchResult, TransformRequest, TransformResult
from .utils import bytes_from_file


app = FastAPI(title="Image Processing API (OpenCV vs Pillow)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "processed_dir": str(PROCESSED_DIR)}


def _apply_operations_pillow(img_bytes: bytes, req: TransformRequest, base_name: str):
    img = pilops.load_image_from_bytes(img_bytes)
    perf_records = []
    repeat_count = req.repeat or 1

    # run operations multiple times to get better performance data
    for repeat_idx in range(repeat_count):
        current_img = img.copy() if hasattr(img, 'copy') else img
        
        if req.resize:
            def _fn():
                return pilops.resize(current_img, req.resize)
            perf, current_img = _measure_and_get(_fn, perf_records, "Pillow", f"resize{req.resize}_repeat{repeat_idx+1}")

        if req.rotate is not None:
            def _fn():
                return pilops.rotate(current_img, req.rotate)
            perf, current_img = _measure_and_get(_fn, perf_records, "Pillow", f"rotate{req.rotate}_repeat{repeat_idx+1}")

        if req.grayscale:
            def _fn():
                return pilops.grayscale(current_img)
            perf, current_img = _measure_and_get(_fn, perf_records, "Pillow", f"grayscale_repeat{repeat_idx+1}")

        if req.blur is not None:
            def _fn():
                return pilops.blur(current_img, req.blur)
            perf, current_img = _measure_and_get(_fn, perf_records, "Pillow", f"blur{req.blur}_repeat{repeat_idx+1}")

        if req.sharpen:
            def _fn():
                return pilops.sharpen(current_img)
            perf, current_img = _measure_and_get(_fn, perf_records, "Pillow", f"sharpen_repeat{repeat_idx+1}")

        if req.edge_detection:
            def _fn():
                return pilops.edge_detection(current_img)
            perf, current_img = _measure_and_get(_fn, perf_records, "Pillow", f"edge_detection_repeat{repeat_idx+1}")

        # keep the processed image for next operation
        img = current_img

    final_fmt = (req.convert_format or DEFAULT_SAVE_FORMAT)
    img = pilops.convert_format(img, final_fmt)
    saved = pilops.save_image(img, f"{base_name}_pil", format=final_fmt)
    return TransformResult(saved_path=saved, library="Pillow", operation_perf=perf_records)


def _apply_operations_cv(img_bytes: bytes, req: TransformRequest, base_name: str):
    img = cvops.load_image_from_bytes(img_bytes)
    perf_records = []
    repeat_count = req.repeat or 1

    # run operations multiple times to get better performance data
    for repeat_idx in range(repeat_count):
        current_img = img.copy() if hasattr(img, 'copy') else img
        
        if req.resize:
            def _fn():
                return cvops.resize(current_img, req.resize)
            perf, current_img = _measure_and_get(_fn, perf_records, "OpenCV", f"resize{req.resize}_repeat{repeat_idx+1}")

        if req.rotate is not None:
            def _fn():
                return cvops.rotate(current_img, req.rotate)
            perf, current_img = _measure_and_get(_fn, perf_records, "OpenCV", f"rotate{req.rotate}_repeat{repeat_idx+1}")

        if req.grayscale:
            def _fn():
                return cvops.grayscale(current_img)
            perf, current_img = _measure_and_get(_fn, perf_records, "OpenCV", f"grayscale_repeat{repeat_idx+1}")

        if req.blur is not None:
            def _fn():
                return cvops.blur(current_img, int(max(3, round(req.blur * 2 + 1))))
            perf, current_img = _measure_and_get(_fn, perf_records, "OpenCV", f"blur{req.blur}_repeat{repeat_idx+1}")

        if req.sharpen:
            def _fn():
                return cvops.sharpen(current_img)
            perf, current_img = _measure_and_get(_fn, perf_records, "OpenCV", f"sharpen_repeat{repeat_idx+1}")

        if req.edge_detection:
            def _fn():
                return cvops.edge_detection(current_img)
            perf, current_img = _measure_and_get(_fn, perf_records, "OpenCV", f"edge_detection_repeat{repeat_idx+1}")

        # keep the processed image for next operation
        img = current_img

    final_fmt = (req.convert_format or DEFAULT_SAVE_FORMAT)
    img = cvops.convert_format(img, final_fmt)
    saved = cvops.save_image(img, f"{base_name}_cv", format=final_fmt)
    return TransformResult(saved_path=saved, library="OpenCV", operation_perf=perf_records)


from .utils import measure_performance, PerfResult


def _measure_and_get(fn, perf_records, library, name):
    perf, out = measure_performance(fn, library=library, operation=name)
    perf_records.append(perf.__dict__)
    return perf, out


@app.post("/process/upload", response_model=BatchResult)
async def process_upload(
    file: UploadFile = File(...),
    req: str | None = Form(default=None, description="Stringified JSON of TransformRequest"),
    repeat: int = Form(default=1, description="Number of times to repeat the test")
):
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty file uploaded")
    # get the request data from the form
    if isinstance(req, str) and req.strip():
        import json
        try:
            req_obj = TransformRequest.model_validate(json.loads(req))
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid req JSON: {exc}")
    else:
        req_obj = TransformRequest()
    
    # use the repeat parameter if provided
    req_obj.repeat = repeat
    
    base = Path(file.filename or "upload").stem
    
    # keep a copy of the original for quality comparison
    original_path = PROCESSED_DIR / f"{base}_orig.png"
    with open(original_path, "wb") as f:
        f.write(data)
    
    results: List[TransformResult] = []
    if "pillow" in req_obj.libraries:
        results.append(_apply_operations_pillow(data, req_obj, base))
    if "opencv" in req_obj.libraries:
        results.append(_apply_operations_cv(data, req_obj, base))
    return BatchResult(results=results)


@app.post("/process/local", response_model=BatchResult)
def process_local(path: str, req: TransformRequest | None = None, repeat: int = 1):
    full = (DATA_DIR / path) if not Path(path).is_absolute() else Path(path)
    if not full.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {full}")
    data = bytes_from_file(str(full))
    req = req or TransformRequest()
    
    # use the repeat parameter if provided
    req.repeat = repeat
    
    base = full.stem
    
    # keep a copy of the original for quality comparison
    original_path = PROCESSED_DIR / f"{base}_orig.png"
    with open(original_path, "wb") as f:
        f.write(data)
    
    results: List[TransformResult] = []
    if "pillow" in req.libraries:
        results.append(_apply_operations_pillow(data, req, base))
    if "opencv" in req.libraries:
        results.append(_apply_operations_cv(data, req, base))
    return BatchResult(results=results)


@app.get("/files/{name}")
def get_file(name: str):
    file_path = PROCESSED_DIR / name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(str(file_path))


@app.post("/analyze")
def analyze_performance(results: BatchResult):
    """SSIM-based image quality analysis."""
    try:
        from app.analysis import compute_ssim
        
        # calculate image quality scores
        ssim_scores = {}
        for result in results.results:
            try:
                # get the original image filename
                base_name = Path(result.saved_path).stem
                if "_cv" in base_name:
                    base_name = base_name.replace("_cv", "")
                elif "_pil" in base_name:
                    base_name = base_name.replace("_pil", "")
                
                original_path = PROCESSED_DIR / f"{base_name}_orig.png"
                
                if original_path.exists():
                    ssim_score = compute_ssim(str(original_path), result.saved_path)
                    ssim_scores[result.library] = {
                        "ssim_score": ssim_score,
                        "quality_assessment": "identical" if ssim_score > 0.99 else
                                           "very_similar" if ssim_score > 0.95 else
                                           "similar" if ssim_score > 0.90 else
                                           "different" if ssim_score > 0.80 else "very_different",
                        "original_path": str(original_path),
                        "processed_path": result.saved_path
                    }
                else:
                    ssim_scores[result.library] = {
                        "ssim_score": -1.0,
                        "quality_assessment": "original_not_found",
                        "error": f"Original image not found: {original_path}",
                        "processed_path": result.saved_path
                    }
            except Exception as e:
                ssim_scores[result.library] = {
                    "ssim_score": -1.0,
                    "quality_assessment": "error",
                    "error": f"SSIM computation failed: {str(e)}",
                    "processed_path": result.saved_path
                }
        
        # figure out which library gives better quality
        best_library = None
        if ssim_scores:
            valid_scores = {k: v for k, v in ssim_scores.items() if v.get('ssim_score', -1) > 0}
            if valid_scores:
                best_library = max(valid_scores.keys(), key=lambda k: valid_scores[k]['ssim_score'])
        
        # send back the quality analysis
        return {
            "total_results": len(results.results),
            "libraries_used": [r.library for r in results.results],
            "ssim_analysis": {
                "scores": ssim_scores,
                "interpretation": {
                    "1.0": "Perfect match (identical images)",
                    "0.95-0.99": "Very similar (minimal differences)",
                    "0.90-0.95": "Similar (some differences)",
                    "0.80-0.90": "Different (noticeable differences)",
                    "<0.80": "Very different (significant differences)"
                },
                "best_quality_library": best_library
            },
            "message": "SSIM analysis completed successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/analyze/visual")
def analyze_performance_visual(results: BatchResult):
    """Get visual analysis charts as base64 images."""
    try:
        from app.analysis import create_performance_analysis
        
        # prepare data for chart generation
        results_dict = [result.dict() for result in results.results]
        
        # generate the performance charts
        analysis = create_performance_analysis(results_dict)
        
        return {
            "charts": analysis['charts'],
            "chart_descriptions": {
                "duration_comparison": "Bar chart comparing operation duration between libraries",
                "memory_usage": "Bar chart comparing memory usage between libraries", 
                "operation_breakdown": "Pie chart showing time distribution by operation",
                "summary_table": "Table with detailed performance statistics"

                
            }
        }


        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Visual analysis failed: {str(e)}")


