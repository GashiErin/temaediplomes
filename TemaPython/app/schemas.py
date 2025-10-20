from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field


LibraryName = Literal["opencv", "pillow"]


class TransformRequest(BaseModel):
    # Common operations
    resize: Optional[Tuple[int, int]] = Field(default=None, description="(width, height)")
    rotate: Optional[float] = Field(default=None, description="Angle degrees, positive is counter-clockwise")
    convert_format: Optional[str] = Field(default=None, description="e.g., 'PNG', 'JPEG'")

    # Filters
    blur: Optional[float] = Field(default=None, description="Blur radius (Pillow) or kernel approx (OpenCV)")
    sharpen: Optional[bool] = Field(default=False)
    grayscale: Optional[bool] = Field(default=False)

    # Advanced
    edge_detection: Optional[bool] = Field(default=False)

    # Which libraries to run
    libraries: List[LibraryName] = Field(default_factory=lambda: ["opencv", "pillow"])
    
    # Performance testing
    repeat: Optional[int] = Field(default=1, description="Number of times to repeat the test (for performance analysis)")


class TransformResult(BaseModel):
    saved_path: str
    library: str
    operation_perf: list


class BatchResult(BaseModel):
    results: List[TransformResult]


class AnalysisCharts(BaseModel):
    execution_time: str  # base64 encoded chart
    memory_usage: str    # base64 encoded chart
    summary: str | None = None  # base64 encoded chart (if multiple operations)


class LibraryStats(BaseModel):
    total_duration_ms: float
    average_duration_ms: float
    max_duration_ms: float
    min_duration_ms: float
    total_memory_mb: float
    average_memory_mb: float
    max_memory_mb: float
    min_memory_mb: float
    operation_count: int


class Comparison(BaseModel):
    faster_library: str
    more_memory_efficient: str
    speed_difference_percent: float
    memory_difference_percent: float


class AnalysisSummary(BaseModel):
    total_operations: int
    libraries_used: List[str]
    operations_performed: List[str]
    library_stats: Dict[str, LibraryStats]
    comparison: Comparison | None = None


class AnalysisResponse(BaseModel):
    charts: AnalysisCharts
    summary: AnalysisSummary


