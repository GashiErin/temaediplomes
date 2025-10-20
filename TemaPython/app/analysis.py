import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import os
from io import BytesIO
from typing import List, Dict, Any
import numpy as np
import cv2
from skimage.metrics import structural_similarity as ssim

# Use a non-interactive backend (useful for scripts)
matplotlib.use('Agg')


def compute_ssim(original_path: str, processed_path: str) -> float:
    """Compute SSIM between original and processed images"""
    try:
        # Load images as grayscale
        img_orig = cv2.imread(original_path, cv2.IMREAD_GRAYSCALE)
        img_proc = cv2.imread(processed_path, cv2.IMREAD_GRAYSCALE)
        
        if img_orig is None or img_proc is None:
            return -1.0  # invalid paths
        
        # Resize processed image if dimensions mismatch
        if img_orig.shape != img_proc.shape:
            img_proc = cv2.resize(img_proc, (img_orig.shape[1], img_orig.shape[0]))
        
        # Compute SSIM
        score = ssim(img_orig, img_proc, data_range=255)
        return float(score)
        
    except Exception as e:
        print(f"SSIM computation failed: {e}")
        return -1.0


def create_performance_analysis(results: List[Dict[str, Any]], output_dir: str = "charts") -> Dict[str, Any]:
    """
    Create performance analysis and save charts as PNG files instead of base64
    """
    os.makedirs(output_dir, exist_ok=True)

    # Convert to DataFrame
    all_operations = []
    for result in results:
        library = result['library']
        for op in result['operation_perf']:
            all_operations.append({
                'library': library,
                'operation': op['operation'],
                'duration_ms': op['duration_ms'],
                'peak_rss_mb': op['peak_rss_mb'],
                'saved_path': result['saved_path']
            })

    df = pd.DataFrame(all_operations)

    stats = {
        'total_operations': len(df),
        'libraries': df['library'].unique().tolist(),
        'operations': df['operation'].unique().tolist()
    }

    # Charts
    charts = {
        'duration_comparison': create_duration_chart(df, output_dir),
        'memory_usage': create_memory_chart(df, output_dir),
        'operation_breakdown': create_operation_breakdown(df, output_dir),
        'summary_table': create_summary_table(df, output_dir),
    }

    return {
        'statistics': stats,
        'charts': charts,
        'dataframe_summary': {
            'shape': df.shape,
            'columns': df.columns.tolist(),
            'dtypes': df.dtypes.to_dict()
        }
    }


def create_duration_chart(df: pd.DataFrame, output_dir: str) -> str:
    plt.figure(figsize=(14, 8))
    plt.style.use('seaborn-v0_8')

    pivot_duration = df.pivot_table(values='duration_ms', index='operation', columns='library', aggfunc='mean')

    ax = pivot_duration.plot(kind='bar', width=0.8, color=['#2E86AB', '#A23B72'], edgecolor='black', linewidth=0.5)
    plt.title('Operation Duration Comparison (ms)', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Operation Type')
    plt.ylabel('Duration (milliseconds)')
    plt.legend(title='Library', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, linestyle='--')

    for container in ax.containers:
        ax.bar_label(container, fmt='%.1f', fontsize=9, rotation=90)

    plt.tight_layout()

    path = os.path.join(output_dir, "duration_comparison.png")
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path


def create_memory_chart(df: pd.DataFrame, output_dir: str) -> str:
    plt.figure(figsize=(14, 8))
    plt.style.use('seaborn-v0_8')

    pivot_memory = df.pivot_table(values='peak_rss_mb', index='operation', columns='library', aggfunc='mean')

    ax = pivot_memory.plot(kind='bar', width=0.8, color=['#F18F01', '#C73E1D'], edgecolor='black', linewidth=0.5)
    plt.title('Memory Usage Comparison (MB)', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Operation Type')
    plt.ylabel('Peak RSS Memory (MB)')
    plt.legend(title='Library', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, linestyle='--')

    for container in ax.containers:
        ax.bar_label(container, fmt='%.1f', fontsize=9, rotation=90)

    plt.tight_layout()

    path = os.path.join(output_dir, "memory_usage.png")
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path


def create_operation_breakdown(df: pd.DataFrame, output_dir: str) -> str:
    plt.figure(figsize=(12, 10))
    plt.style.use('seaborn-v0_8')

    op_totals = df.groupby('operation')['duration_ms'].sum().sort_values(ascending=False)
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8']

    plt.pie(op_totals.values, labels=op_totals.index, autopct='%1.1f%%',
            startangle=90, colors=colors[:len(op_totals)], explode=[0.05] * len(op_totals), shadow=True)

    plt.title('Total Time Distribution by Operation', fontsize=16, fontweight='bold', pad=20)
    plt.axis('equal')
    plt.tight_layout()

    path = os.path.join(output_dir, "operation_breakdown.png")
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path


def create_summary_table(df: pd.DataFrame, output_dir: str) -> str:
    plt.figure(figsize=(16, 10))
    plt.style.use('seaborn-v0_8')

    summary = df.groupby('library').agg({
        'duration_ms': ['count', 'mean', 'std', 'min', 'max', 'sum'],
        'peak_rss_mb': ['mean', 'std', 'min', 'max', 'sum']
    }).round(2)

    summary.columns = ['_'.join(col).strip() for col in summary.columns.values]

    table_data = []
    for lib in summary.index:
        row = [lib] + [f"{summary.loc[lib, col]:.2f}" for col in summary.columns]
        table_data.append(row)

    columns = ['Library'] + [col.replace('_', ' ').title() for col in summary.columns]

    table = plt.table(cellText=table_data, colLabels=columns,
                      cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.2, 2.0)

    plt.axis('off')
    plt.title('Performance Summary Statistics', fontsize=18, fontweight='bold', pad=30)
    plt.tight_layout()

    path = os.path.join(output_dir, "summary_table.png")
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path


def create_detailed_report(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create a detailed performance report with insights"""
    try:
        # Convert to DataFrame for analysis
        all_operations = []
        for result in results:
            library = result['library']
            for op in result['operation_perf']:
                all_operations.append({
                    'library': library,
                    'operation': op['operation'],
                    'duration_ms': op['duration_ms'],
                    'peak_rss_mb': op['peak_rss_mb']
                })
        
        if not all_operations:
            return {"insights": ["No performance data available"]}
        
        df = pd.DataFrame(all_operations)
        
        # Calculate insights
        insights = []
        
        # Library comparison
        library_stats = df.groupby('library').agg({
            'duration_ms': ['mean', 'sum'],
            'peak_rss_mb': ['mean', 'max']
        }).round(2)
        
        fastest_library = df.groupby('library')['duration_ms'].sum().idxmin()
        most_efficient_library = df.groupby('library')['peak_rss_mb'].mean().idxmin()
        
        insights.append(f"Fastest library overall: {fastest_library}")
        insights.append(f"Most memory efficient: {most_efficient_library}")
        
        # Operation insights
        for operation in df['operation'].unique():
            op_data = df[df['operation'] == operation]
            fastest_op = op_data.groupby('library')['duration_ms'].mean().idxmin()
            insights.append(f"Fastest for {operation}: {fastest_op}")
        
        # Performance ranges
        total_time = df['duration_ms'].sum()
        total_memory = df['peak_rss_mb'].max()
        insights.append(f"Total processing time: {total_time:.2f}ms")
        insights.append(f"Peak memory usage: {total_memory:.2f}MB")
        
        return {
            "insights": insights,
            "library_stats": library_stats.to_dict(),
            "total_operations": len(df),
            "libraries_compared": df['library'].unique().tolist()
        }
        
    except Exception as e:
        return {"insights": [f"Analysis error: {str(e)}"]}
