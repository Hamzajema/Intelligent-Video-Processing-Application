import cv2
import os
import json
from typing import List, Dict, Any
import numpy as np
from common.config import Config

class ResultAggregator:
    def __init__(self):
        self.output_codec = 'mp4v'
        self.output_extension = '.mp4'
    
    def aggregate(self, processed_chunks: List[Dict[str, Any]], job_id: str) -> str:
        """
        Aggregate processed chunks into final video and analytics report
        Returns: Path to processed video
        """
        print(f"Aggregating {len(processed_chunks)} chunks for job {job_id}")
        
        # Sort chunks by chunk_id
        processed_chunks.sort(key=lambda x: x['chunk_id'])
        
        # Reconstruct video
        output_path = self._reconstruct_video(processed_chunks, job_id)
        
        # Generate analytics report
        self._generate_analytics_report(processed_chunks, job_id)
        
        return output_path
    
    def _reconstruct_video(self, chunks: List[Dict[str, Any]], job_id: str) -> str:
        """Reconstruct video from processed chunks"""
        if not chunks:
            raise ValueError("No chunks to aggregate")
        
        # Ensure processed directory exists
        os.makedirs(Config.PROCESSED_FOLDER, exist_ok=True)
        
        # Get video properties from first frame of first chunk
        first_frame = chunks[0]['processed_frames'][0]
        height, width = first_frame.shape[:2]
        
        # Define output path - use relative path to avoid issues
        output_filename = f"{job_id}_processed{self.output_extension}"
        output_path = os.path.join(Config.PROCESSED_FOLDER, output_filename)
        
        # FIX: Use relative path instead of absolute to avoid backslash issues
        output_path = os.path.normpath(output_path)
        
        print(f"🎬 Reconstructing video: {output_path}")
        print(f"📐 Video dimensions: {width}x{height}")
        
        # Initialize video writer
        fourcc = cv2.VideoWriter_fourcc(*self.output_codec)
        fps = 30  # Default FPS
        
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        if not out.isOpened():
            raise ValueError(f"Could not create video writer for {output_path}")
        
        # Write all frames
        total_frames = 0
        for chunk in chunks:
            for frame in chunk['processed_frames']:
                # Ensure frame is the correct size and type
                if frame.shape[:2] != (height, width):
                    frame = cv2.resize(frame, (width, height))
                out.write(frame)
                total_frames += 1
        
        out.release()
        
        # FIX: Verify the file was created and get its absolute path for storage
        if not os.path.exists(output_path):
            raise ValueError(f"Output video file was not created: {output_path}")
        
        file_size = os.path.getsize(output_path)
        print(f"✅ Video reconstructed: {output_path} with {total_frames} frames")
        print(f"✅ File size: {file_size} bytes")
        
        # Return the relative path to avoid backslash issues
        return output_path
    
    # def _generate_analytics_report(self, chunks: List[Dict[str, Any]], job_id: str):
    #     """Generate comprehensive analytics report"""
    #     analytics_report = {
    #         'job_id': job_id,
    #         'total_chunks': len(chunks),
    #         'total_frames': sum(len(chunk['processed_frames']) for chunk in chunks),
    #         'processing_times': [],
    #         'operations_performed': set(),
    #         'summary_analytics': {},
    #         'frame_level_analytics': []  # Add frame-level data
    #     }
        
    #     # Aggregate analytics data
    #     all_face_detections = []
    #     all_object_detections = []
    #     all_edge_detections = []
    #     all_motion_analytics = []
        
    #     for chunk in chunks:
    #         analytics_report['processing_times'].append(
    #             chunk['analytics_data']['processing_time']
    #         )
            
    #         analytics_report['operations_performed'].update(
    #             chunk['analytics_data']['operations']
    #         )
            
    #         # Aggregate frame-level analytics
    #         for frame_index, frame_analytics in enumerate(chunk['analytics_data']['analytics_results']):
    #             frame_data = {
    #                 'chunk_id': chunk['analytics_data']['chunk_id'],
    #                 'frame_index': frame_index,
    #                 'analytics': frame_analytics
    #             }
    #             analytics_report['frame_level_analytics'].append(frame_data)
                
    #             if 'face_detection' in frame_analytics:
    #                 all_face_detections.append(frame_analytics['face_detection'])
    #             if 'object_detection' in frame_analytics:
    #                 all_object_detections.append(frame_analytics['object_detection'])
    #             if 'edge_detection' in frame_analytics:
    #                 all_edge_detections.append(frame_analytics['edge_detection'])
    #             if 'motion_analysis' in frame_analytics:
    #                 all_motion_analytics.append(frame_analytics['motion_analysis'])
        
    #     # Generate summary statistics for object detection
    #     if all_object_detections:
    #         total_objects = sum(detection.get('objects_detected', 0) for detection in all_object_detections)
    #         frames_with_objects = sum(1 for detection in all_object_detections if detection.get('objects_detected', 0) > 0)
            
    #         analytics_report['summary_analytics']['object_detection'] = {
    #             'total_objects_detected': total_objects,
    #             'frames_with_objects': frames_with_objects,
    #             'percentage_frames_with_objects': (frames_with_objects / len(all_object_detections)) * 100 if all_object_detections else 0,
    #             'average_objects_per_frame': total_objects / len(all_object_detections) if all_object_detections else 0,
    #             'object_types': self._aggregate_object_types(all_object_detections)
    #         }
        
    #     # Generate summary statistics for edge detection
    #     if all_edge_detections:
    #         frames_with_edges = sum(1 for detection in all_edge_detections if detection.get('edges_detected', False))
            
    #         analytics_report['summary_analytics']['edge_detection'] = {
    #             'frames_with_edges': frames_with_edges,
    #             'percentage_frames_with_edges': (frames_with_edges / len(all_edge_detections)) * 100 if all_edge_detections else 0,
    #             'total_operations': len(all_edge_detections)
    #         }
        
    #     # Generate summary statistics for face detection
    #     if all_face_detections:
    #         analytics_report['summary_analytics']['face_detection'] = {
    #             'total_faces_detected': sum(fd.get('face_count', 0) for fd in all_face_detections),
    #             'average_faces_per_frame': np.mean([fd.get('face_count', 0) for fd in all_face_detections]),
    #             'max_faces_in_single_frame': max([fd.get('face_count', 0) for fd in all_face_detections]),
    #             'frames_with_faces': sum(1 for fd in all_face_detections if fd.get('face_count', 0) > 0)
    #         }
        
    #     # Generate summary statistics for motion analysis
    #     if all_motion_analytics:
    #         analytics_report['summary_analytics']['motion_analysis'] = {
    #             'frames_with_motion': sum(1 for ma in all_motion_analytics if ma.get('motion_detected', False)),
    #             'average_motion_intensity': np.mean([ma.get('motion_intensity', 0) for ma in all_motion_analytics]),
    #             'max_motion_intensity': max([ma.get('motion_intensity', 0) for ma in all_motion_analytics])
    #         }
        
    #     analytics_report['performance_metrics'] = {
    #         'total_processing_time': sum(analytics_report['processing_times']),
    #         'average_chunk_processing_time': np.mean(analytics_report['processing_times']),
    #         'frames_per_second': analytics_report['total_frames'] / sum(analytics_report['processing_times']) if sum(analytics_report['processing_times']) > 0 else 0
    #     }
        
    #     # Convert sets to lists for JSON serialization
    #     analytics_report['operations_performed'] = list(analytics_report['operations_performed'])
        
    #     # Save report
    #     report_path = os.path.join(Config.PROCESSED_FOLDER, f"{job_id}_analytics.json")
    #     report_path = os.path.normpath(report_path)
        
    #     with open(report_path, 'w') as f:
    #         json.dump(analytics_report, f, indent=2)
        
    #     print(f"📊 Analytics report generated: {report_path}")
        
    #     return analytics_report

    def _aggregate_object_types(self, object_detections):
        """Aggregate detected object types"""
        object_types = {}
        for detection in object_detections:
            for obj in detection.get('detections', []):
                obj_type = obj.get('type', 'unknown')
                if obj_type in object_types:
                    object_types[obj_type] += 1
                else:
                    object_types[obj_type] = 1
        return object_types
    def _generate_analytics_report(self, chunks: List[Dict[str, Any]], job_id: str):
        """Generate comprehensive analytics report"""
        analytics_report = {
            'job_id': job_id,
            'total_chunks': len(chunks),
            'total_frames': sum(len(chunk['processed_frames']) for chunk in chunks),
            'processing_times': [],
            'operations_performed': set(),
            'summary_analytics': {},
            'frame_level_analytics': []
        }
        
        # Aggregate analytics data
        all_object_detections = []
        all_face_detections = []
        all_edge_detections = []
        all_motion_analytics = []
        
        for chunk in chunks:
            analytics_report['processing_times'].append(
                chunk['analytics_data']['processing_time']
            )
            
            analytics_report['operations_performed'].update(
                chunk['analytics_data']['operations']
            )
            
            # Aggregate frame-level analytics
            for frame_index, frame_analytics in enumerate(chunk['analytics_data']['analytics_results']):
                frame_data = {
                    'chunk_id': chunk['analytics_data']['chunk_id'],
                    'frame_index': frame_index,
                    'analytics': frame_analytics
                }
                analytics_report['frame_level_analytics'].append(frame_data)
                
                # Collect object detection data
                if 'object_detection' in frame_analytics:
                    all_object_detections.append(frame_analytics['object_detection'])
                
                if 'face_detection' in frame_analytics:
                    all_face_detections.append(frame_analytics['face_detection'])
                if 'edge_detection' in frame_analytics:
                    all_edge_detections.append(frame_analytics['edge_detection'])
                if 'motion_analysis' in frame_analytics:
                    all_motion_analytics.append(frame_analytics['motion_analysis'])
        
        # Generate summary statistics for object detection
        if all_object_detections:
            total_objects = sum(detection.get('objects_detected', 0) for detection in all_object_detections)
            frames_with_objects = sum(1 for detection in all_object_detections if detection.get('objects_detected', 0) > 0)
            
            # Aggregate object types and positions
            object_types = {}
            object_areas = []
            object_positions = []
            
            for detection in all_object_detections:
                for obj in detection.get('detections', []):
                    obj_type = obj.get('type', 'unknown')
                    if obj_type in object_types:
                        object_types[obj_type] += 1
                    else:
                        object_types[obj_type] = 1
                    
                    # Collect area data
                    if 'area' in obj:
                        object_areas.append(obj['area'])
                    
                    # Collect position data
                    if 'x' in obj and 'y' in obj:
                        object_positions.append({
                            'x': obj['x'],
                            'y': obj['y'],
                            'type': obj_type
                        })
            
            analytics_report['summary_analytics']['object_detection'] = {
                'total_objects_detected': total_objects,
                'frames_with_objects': frames_with_objects,
                'percentage_frames_with_objects': (frames_with_objects / len(all_object_detections)) * 100 if all_object_detections else 0,
                'average_objects_per_frame': total_objects / len(all_object_detections) if all_object_detections else 0,
                'object_types': object_types,
                'object_statistics': {
                    'total_frames_analyzed': len(all_object_detections),
                    'max_objects_in_frame': max([detection.get('objects_detected', 0) for detection in all_object_detections]) if all_object_detections else 0,
                    'min_objects_in_frame': min([detection.get('objects_detected', 0) for detection in all_object_detections]) if all_object_detections else 0,
                    'average_object_area': sum(object_areas) / len(object_areas) if object_areas else 0,
                    'largest_object_area': max(object_areas) if object_areas else 0,
                    'smallest_object_area': min(object_areas) if object_areas else 0
                }
            }
        
        # Generate summary statistics for other operations
        if all_edge_detections:
            frames_with_edges = sum(1 for detection in all_edge_detections if detection.get('edges_detected', False))
            
            analytics_report['summary_analytics']['edge_detection'] = {
                'frames_with_edges': frames_with_edges,
                'percentage_frames_with_edges': (frames_with_edges / len(all_edge_detections)) * 100 if all_edge_detections else 0,
                'total_operations': len(all_edge_detections)
            }
        
        if all_face_detections:
            analytics_report['summary_analytics']['face_detection'] = {
                'total_faces_detected': sum(fd.get('face_count', 0) for fd in all_face_detections),
                'average_faces_per_frame': np.mean([fd.get('face_count', 0) for fd in all_face_detections]),
                'max_faces_in_single_frame': max([fd.get('face_count', 0) for fd in all_face_detections]),
                'frames_with_faces': sum(1 for fd in all_face_detections if fd.get('face_count', 0) > 0)
            }
        
        if all_motion_analytics:
            analytics_report['summary_analytics']['motion_analysis'] = {
                'frames_with_motion': sum(1 for ma in all_motion_analytics if ma.get('motion_detected', False)),
                'average_motion_intensity': np.mean([ma.get('motion_intensity', 0) for ma in all_motion_analytics]),
                'max_motion_intensity': max([ma.get('motion_intensity', 0) for ma in all_motion_analytics])
            }
        
        analytics_report['performance_metrics'] = {
            'total_processing_time': sum(analytics_report['processing_times']),
            'average_chunk_processing_time': np.mean(analytics_report['processing_times']),
            'frames_per_second': analytics_report['total_frames'] / sum(analytics_report['processing_times']) if sum(analytics_report['processing_times']) > 0 else 0
        }
        
        # Convert sets to lists for JSON serialization
        analytics_report['operations_performed'] = list(analytics_report['operations_performed'])
        
        # Save report
        report_path = os.path.join(Config.PROCESSED_FOLDER, f"{job_id}_analytics.json")
        report_path = os.path.normpath(report_path)
        
        with open(report_path, 'w') as f:
            json.dump(analytics_report, f, indent=2)
        
        print(f"📊 Analytics report generated: {report_path}")
        print(f"📊 Object detection summary: {analytics_report['summary_analytics'].get('object_detection', {})}")
        
        return analytics_report