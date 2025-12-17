import json
import os
import requests
import matplotlib.pyplot as plt
import numpy as np

def load_analytics(job_id):
    """Load analytics data for a job"""
    analytics_path = os.path.join('processed', f'{job_id}_analytics.json')
    
    if os.path.exists(analytics_path):
        with open(analytics_path, 'r') as f:
            return json.load(f)
    else:
        print(f"❌ Analytics file not found: {analytics_path}")
        return None

def display_analytics_summary(analytics_data):
    """Display summary of analytics data"""
    print("📊 VIDEO PROCESSING ANALYTICS SUMMARY")
    print("=" * 50)
    
    print(f"Job ID: {analytics_data['job_id']}")
    print(f"Total Frames: {analytics_data['total_frames']}")
    print(f"Total Chunks: {analytics_data['total_chunks']}")
    print(f"Operations Performed: {', '.join(analytics_data['operations_performed'])}")
    
    print(f"\n⏱️  PERFORMANCE METRICS:")
    perf = analytics_data['performance_metrics']
    print(f"  Total Processing Time: {perf['total_processing_time']:.2f}s")
    print(f"  Average Chunk Time: {perf['average_chunk_processing_time']:.2f}s")
    print(f"  Frames Per Second: {perf['frames_per_second']:.2f} FPS")
    
    print(f"\n🔍 DETECTION ANALYTICS:")
    summary = analytics_data.get('summary_analytics', {})
    
    if 'object_detection' in summary:
        od = summary['object_detection']
        print(f"  🎯 OBJECT DETECTION:")
        print(f"    Total Objects: {od['total_objects_detected']}")
        print(f"    Frames with Objects: {od['frames_with_objects']}")
        print(f"    Percentage: {od['percentage_frames_with_objects']:.1f}%")
        print(f"    Average per Frame: {od['average_objects_per_frame']:.2f}")
        
        if 'object_types' in od:
            print(f"    Object Types: {od['object_types']}")
    
    if 'edge_detection' in summary:
        ed = summary['edge_detection']
        print(f"  📐 EDGE DETECTION:")
        print(f"    Frames with Edges: {ed['frames_with_edges']}")
        print(f"    Percentage: {ed['percentage_frames_with_edges']:.1f}%")
    
    if 'face_detection' in summary:
        fd = summary['face_detection']
        print(f"  👤 FACE DETECTION:")
        print(f"    Total Faces: {fd['total_faces_detected']}")
        print(f"    Frames with Faces: {fd['frames_with_faces']}")
        print(f"    Average per Frame: {fd['average_faces_per_frame']:.2f}")
        print(f"    Max in Single Frame: {fd['max_faces_in_single_frame']}")
    
    if 'motion_analysis' in summary:
        ma = summary['motion_analysis']
        print(f"  🏃 MOTION ANALYSIS:")
        print(f"    Frames with Motion: {ma['frames_with_motion']}")
        print(f"    Average Intensity: {ma['average_motion_intensity']:.3f}")
        print(f"    Max Intensity: {ma['max_motion_intensity']:.3f}")

def plot_analytics(analytics_data):
    """Create visualizations of analytics data"""
    summary = analytics_data.get('summary_analytics', {})
    
    if not summary:
        print("No analytics data to visualize")
        return
    
    # Create subplots
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle(f'Video Processing Analytics - Job {analytics_data["job_id"][:8]}', fontsize=16)
    
    # Plot 1: Object Detection
    if 'object_detection' in summary:
        od = summary['object_detection']
        labels = ['Frames with Objects', 'Frames without Objects']
        sizes = [od['frames_with_objects'], analytics_data['total_frames'] - od['frames_with_objects']]
        colors = ['#ff9999', '#66b3ff']
        axes[0,0].pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        axes[0,0].set_title('Object Detection Distribution')
    
    # Plot 2: Edge Detection
    if 'edge_detection' in summary:
        ed = summary['edge_detection']
        labels = ['Frames with Edges', 'Frames without Edges']
        sizes = [ed['frames_with_edges'], analytics_data['total_frames'] - ed['frames_with_edges']]
        colors = ['#99ff99', '#ffcc99']
        axes[0,1].pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        axes[0,1].set_title('Edge Detection Distribution')
    
    # Plot 3: Performance
    perf = analytics_data['performance_metrics']
    operations = ['Total Time', 'Avg Chunk Time']
    times = [perf['total_processing_time'], perf['average_chunk_processing_time']]
    axes[1,0].bar(operations, times, color=['#ff9999', '#66b3ff'])
    axes[1,0].set_title('Processing Performance')
    axes[1,0].set_ylabel('Time (seconds)')
    
    # Plot 4: Object Types (if available)
    if 'object_detection' in summary and 'object_types' in summary['object_detection']:
        object_types = summary['object_detection']['object_types']
        types = list(object_types.keys())
        counts = list(object_types.values())
        axes[1,1].bar(types, counts, color=['#ff9999', '#99ff99', '#66b3ff'])
        axes[1,1].set_title('Detected Object Types')
        axes[1,1].set_ylabel('Count')
        plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig(f'analytics_plot_{analytics_data["job_id"][:8]}.png', dpi=300, bbox_inches='tight')
    plt.show()

def view_frame_level_analytics(analytics_data, frame_limit=10):
    """Display frame-level analytics"""
    frame_analytics = analytics_data.get('frame_level_analytics', [])
    
    if not frame_analytics:
        print("No frame-level analytics available")
        return
    
    print(f"\n📋 FRAME-LEVEL ANALYTICS (showing first {min(frame_limit, len(frame_analytics))} frames):")
    print("=" * 60)
    
    for i, frame_data in enumerate(frame_analytics[:frame_limit]):
        print(f"\nFrame {i+1} (Chunk {frame_data['chunk_id']}, Index {frame_data['frame_index']}):")
        analytics = frame_data['analytics']
        
        if 'object_detection' in analytics:
            od = analytics['object_detection']
            print(f"  🎯 Objects: {od.get('objects_detected', 0)}")
            for obj in od.get('detections', [])[:3]:  # Show first 3 objects
                print(f"    - {obj.get('type', 'object')} at ({obj.get('x', 0)}, {obj.get('y', 0)})")
        
        if 'edge_detection' in analytics:
            ed = analytics['edge_detection']
            print(f"  📐 Edges: {ed.get('edge_pixels', 0)} pixels ({ed.get('edge_density', 0):.1f}% density)")
        
        if 'face_detection' in analytics:
            fd = analytics['face_detection']
            print(f"  👤 Faces: {fd.get('face_count', 0)}")

if __name__ == "__main__":
    job_id = input("Enter Job ID: ").strip()
    
    analytics_data = load_analytics(job_id)
    
    if analytics_data:
        display_analytics_summary(analytics_data)
        view_frame_level_analytics(analytics_data)
        
        # Ask if user wants to see plots
        show_plots = input("\nGenerate analytics plots? (y/n): ").strip().lower()
        if show_plots == 'y':
            try:
                plot_analytics(analytics_data)
                print("✅ Plots saved as PNG file")
            except Exception as e:
                print(f"❌ Could not generate plots: {e}")
    else:
        print(f"❌ Could not load analytics for job {job_id}")