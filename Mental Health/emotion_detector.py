import cv2
import numpy as np
from PIL import Image
import tensorflow as tf
from fer import FER
from deepface import DeepFace
import os
import logging
import base64
import json
import io
import requests
import time

class EmotionDetector:
    def __init__(self):
        """Initialize emotion detection models with lazy loading and caching"""
        self.logger = logging.getLogger(__name__)
        
        # Backend selection via environment variable
        # Options: 'deepface' (default), 'fer', 'huggingface'
        self.backend = os.environ.get('EMOTION_BACKEND', 'deepface').lower()
        self.hf_api_key = os.environ.get('HUGGINGFACE_API_KEY')
        self.hf_model_url = os.environ.get('HUGGINGFACE_MODEL_URL')  # e.g. https://api-inference.huggingface.co/models/trpakov/vit-face-expression
        
        # Lazy loading for models
        self._fer_detector = None
        self._deepface_models = {}
        self._model_cache = {}
        self._initialization_time = None
        
        # Performance monitoring
        self.performance_stats = {
            'total_analyses': 0,
            'total_time': 0,
            'model_times': {},
            'cache_hits': 0,
            'cache_misses': 0
        }
        
        # Emotion mapping for better user understanding
        self.emotion_mapping = {
            'angry': 'Anger',
            'disgust': 'Disgust', 
            'fear': 'Fear',
            'happy': 'Happiness',
            'sad': 'Sadness',
            'surprise': 'Surprise',
            'neutral': 'Neutral'
        }
        
        # Mental health relevance mapping
        self.mental_health_relevance = {
            'sad': 'high',
            'angry': 'medium',
            'fear': 'high',
            'disgust': 'low',
            'happy': 'positive',
            'surprise': 'neutral',
            'neutral': 'neutral'
        }
    
    @property
    def fer_detector(self):
        """Lazy load FER detector"""
        if self._fer_detector is None:
            self.logger.info("Initializing FER detector...")
            start_time = time.time()
            self._fer_detector = FER(mtcnn=True)
            load_time = time.time() - start_time
            self.logger.info(f"FER detector loaded in {load_time:.2f} seconds")
            self.performance_stats['model_times']['fer_init'] = load_time
        return self._fer_detector
    
    def get_performance_stats(self):
        """Get performance statistics"""
        stats = self.performance_stats.copy()
        if stats['total_analyses'] > 0:
            stats['avg_analysis_time'] = stats['total_time'] / stats['total_analyses']
        else:
            stats['avg_analysis_time'] = 0
            
        total_cache_attempts = stats['cache_hits'] + stats['cache_misses']
        if total_cache_attempts > 0:
            stats['cache_hit_rate'] = stats['cache_hits'] / total_cache_attempts
        else:
            stats['cache_hit_rate'] = 0
        return stats
    
    def reset_performance_stats(self):
        """Reset performance statistics"""
        self.performance_stats = {
            'total_analyses': 0,
            'total_time': 0,
            'model_times': {},
            'cache_hits': 0,
            'cache_misses': 0
        }
    
    def preprocess_image(self, image_path):
        """Preprocess image for emotion detection"""
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError("Could not read image")
            
            # Convert BGR to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Resize if too large (for performance)
            height, width = image_rgb.shape[:2]
            if width > 1024 or height > 1024:
                scale = min(1024/width, 1024/height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                image_rgb = cv2.resize(image_rgb, (new_width, new_height))
            
            return image_rgb
        except Exception as e:
            self.logger.error(f"Error preprocessing image: {str(e)}")
            raise
    
    def extract_frames_from_video(self, video_path, max_frames=5):
        """Extract frames from video for analysis"""
        try:
            cap = cv2.VideoCapture(video_path)
            frames = []
            frame_count = 0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Sample frames evenly throughout the video
            frame_indices = np.linspace(0, total_frames-1, min(max_frames, total_frames), dtype=int)
            
            for frame_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frames.append(frame_rgb)
                    frame_count += 1
            
            cap.release()
            return frames
        except Exception as e:
            self.logger.error(f"Error extracting video frames: {str(e)}")
            raise
    
    def analyze_emotion(self, file_path):
        """Analyze emotion from image or video file with performance monitoring"""
        start_time = time.time()
        
        try:
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext in ['.mp4', '.avi', '.mov']:
                result = self._analyze_video(file_path)
            else:
                result = self._analyze_image(file_path)
            
            # Update performance stats
            analysis_time = time.time() - start_time
            self.performance_stats['total_analyses'] += 1
            self.performance_stats['total_time'] += analysis_time
            
            # Add performance info to result
            result['analysis_time'] = round(analysis_time, 3)
            result['performance_stats'] = self.get_performance_stats()
            
            return result
                
        except Exception as e:
            self.logger.error(f"Error analyzing emotion: {str(e)}")
            analysis_time = time.time() - start_time
            self.performance_stats['total_analyses'] += 1
            self.performance_stats['total_time'] += analysis_time
            
            return {
                'emotions': {'error': 'Unable to analyze emotion'},
                'confidence': 0.0,
                'message': 'Please ensure the image contains a clear face',
                'analysis_time': round(analysis_time, 3),
                'performance_stats': self.get_performance_stats()
            }
    
    def _analyze_image(self, image_path):
        """Analyze emotion from single image using ensemble method"""
        try:
            # Preprocess image
            image = self.preprocess_image(image_path)
            
            # Use ensemble method if enabled
            if os.environ.get('USE_ENSEMBLE', 'false').lower() == 'true':
                return self._analyze_image_ensemble(image_path, image)
            
            if self.backend == 'deepface':
                return self._analyze_image_deepface(image_path)
            elif self.backend == 'huggingface':
                return self._analyze_image_huggingface(image)
            else:
                # Detect emotions using FER (default)
                try:
                    result = self.fer_detector.detect_emotions(image)
                    
                    if not result or len(result) == 0:
                        return {
                            'emotions': {'Neutral': 1.0},
                            'confidence': 0.5,
                            'message': 'No face detected or emotions unclear',
                            'face_detected': False
                        }
                    
                    # Get the first face detected
                    emotions = result[0]['emotions']
                    
                    # Convert to readable format
                    readable_emotions = {}
                    for emotion, score in emotions.items():
                        readable_emotions[self.emotion_mapping.get(emotion, emotion)] = round(score, 3)
                    
                    # Get dominant emotion
                    if emotions:
                        dominant_emotion = max(emotions.items(), key=lambda x: x[1])
                        confidence = dominant_emotion[1]
                    else:
                        dominant_emotion = ('neutral', 1.0)
                        confidence = 0.5
                    
                    return {
                        'emotions': readable_emotions,
                        'confidence': round(confidence, 3),
                        'dominant_emotion': self.emotion_mapping.get(dominant_emotion[0], dominant_emotion[0]),
                        'mental_health_relevance': self.mental_health_relevance.get(dominant_emotion[0], 'neutral'),
                        'face_detected': True
                    }
                except Exception as e:
                    self.logger.error(f"FER analysis failed: {str(e)}")
                    return {
                        'emotions': {'Neutral': 1.0},
                        'confidence': 0.5,
                        'message': f'Emotion detection failed: {str(e)}',
                        'face_detected': False
                    }
            
        except Exception as e:
            self.logger.error(f"Error analyzing image: {str(e)}")
            raise

    def _analyze_image_ensemble(self, image_path, image):
        """Analyze emotion using ensemble of multiple models for better accuracy"""
        try:
            results = []
            model_weights = {'deepface': 0.4, 'fer': 0.4, 'huggingface': 0.2}
            
            # Get DeepFace result
            try:
                deepface_result = self._analyze_image_deepface(image_path)
                if deepface_result and 'emotions' in deepface_result:
                    results.append({
                        'model': 'deepface',
                        'weight': model_weights['deepface'],
                        'emotions': deepface_result['emotions'],
                        'confidence': deepface_result.get('confidence', 0.5)
                    })
            except Exception as e:
                self.logger.warning(f"DeepFace ensemble failed: {str(e)}")
            
            # Get FER result
            try:
                fer_result = self.fer_detector.detect_emotions(image)
                if fer_result:
                    emotions = fer_result[0]['emotions']
                    readable_emotions = {}
                    for emotion, score in emotions.items():
                        readable_emotions[self.emotion_mapping.get(emotion, emotion)] = round(score, 3)
                    
                    dominant_emotion = max(emotions.items(), key=lambda x: x[1])
                    results.append({
                        'model': 'fer',
                        'weight': model_weights['fer'],
                        'emotions': readable_emotions,
                        'confidence': dominant_emotion[1]
                    })
            except Exception as e:
                self.logger.warning(f"FER ensemble failed: {str(e)}")
            
            # Get HuggingFace result if configured
            if self.hf_api_key and self.hf_model_url:
                try:
                    hf_result = self._analyze_image_huggingface(image)
                    if hf_result and 'emotions' in hf_result:
                        results.append({
                            'model': 'huggingface',
                            'weight': model_weights['huggingface'],
                            'emotions': hf_result['emotions'],
                            'confidence': hf_result.get('confidence', 0.5)
                        })
                except Exception as e:
                    self.logger.warning(f"HuggingFace ensemble failed: {str(e)}")
            
            if not results:
                return {
                    'emotions': {'Neutral': 1.0},
                    'confidence': 0.5,
                    'message': 'All models failed to analyze emotion',
                    'ensemble_models': []
                }
            
            # Combine results using weighted average
            combined_emotions = {}
            total_weight = 0
            model_names = []
            
            for result in results:
                weight = result['weight']
                total_weight += weight
                model_names.append(result['model'])
                
                for emotion, score in result['emotions'].items():
                    if emotion not in combined_emotions:
                        combined_emotions[emotion] = 0
                    combined_emotions[emotion] += score * weight
            
            # Normalize by total weight (avoid division by zero)
            if total_weight > 0:
                for emotion in combined_emotions:
                    combined_emotions[emotion] = round(combined_emotions[emotion] / total_weight, 3)
            else:
                # Fallback if no weights
                combined_emotions = {'Neutral': 1.0}
            
            # Get dominant emotion
            dominant_emotion = max(combined_emotions.items(), key=lambda x: x[1])
            
            # Calculate ensemble confidence (average of model confidences weighted by their weights)
            if total_weight > 0:
                ensemble_confidence = sum(r['confidence'] * r['weight'] for r in results) / total_weight
            else:
                ensemble_confidence = 0.5
            
            return {
                'emotions': combined_emotions,
                'confidence': round(ensemble_confidence, 3),
                'dominant_emotion': dominant_emotion[0],
                'mental_health_relevance': self.mental_health_relevance.get(dominant_emotion[0].lower(), 'neutral'),
                'ensemble_models': model_names,
                'ensemble_confidence': round(ensemble_confidence, 3),
                'individual_results': [
                    {
                        'model': r['model'],
                        'confidence': r['confidence'],
                        'dominant_emotion': max(r['emotions'].items(), key=lambda x: x[1])[0]
                    } for r in results
                ]
            }
            
        except Exception as e:
            self.logger.error(f"Ensemble analysis failed: {str(e)}")
            # Fallback to single model
            return self._analyze_image_deepface(image_path)

    def _analyze_image_deepface(self, image_path):
        """Analyze emotion using DeepFace with enhanced error handling and model selection."""
        try:
            # Available models in order of preference
            models = ['emotion', 'facial_expression_recognition']
            backends = ['opencv', 'retinaface', 'mtcnn']
            
            # Try different model combinations for better accuracy
            for model in models:
                for backend in backends:
                    try:
                        self.logger.info(f"Trying DeepFace with model: {model}, backend: {backend}")
                        
                        analysis = DeepFace.analyze(
                            img_path=image_path, 
                            actions=['emotion'], 
                            enforce_detection=False,
                            detector_backend=backend
                        )
                        
                        # DeepFace returns list or dict depending on version; normalize
                        if isinstance(analysis, list):
                            analysis = analysis[0]
                        
                        emotions = analysis.get('emotion', {})
                        if emotions:
                            # Convert to mapping style
                            readable_emotions = {}
                            for emotion, score in emotions.items():
                                key = self.emotion_mapping.get(emotion.lower(), emotion)
                                readable_emotions[key] = round(float(score) / 100.0 if score > 1 else float(score), 3)
                            
                            dominant_emotion = max(readable_emotions.items(), key=lambda x: x[1])
                            
                            return {
                                'emotions': readable_emotions,
                                'confidence': round(dominant_emotion[1], 3),
                                'dominant_emotion': dominant_emotion[0],
                                'mental_health_relevance': self.mental_health_relevance.get(dominant_emotion[0].lower(), 'neutral'),
                                'model_used': f"{model}_{backend}",
                                'face_detected': analysis.get('region', {}).get('confidence', 0) > 0.5
                            }
                            
                    except Exception as e:
                        self.logger.warning(f"DeepFace failed with {model}_{backend}: {str(e)}")
                        continue
            
            # If all models fail, return neutral result
            return {
                'emotions': {'Neutral': 1.0},
                'confidence': 0.5,
                'message': 'No emotions detected - face may not be clearly visible',
                'model_used': 'fallback',
                'face_detected': False
            }
            
        except Exception as e:
            self.logger.error(f"DeepFace analysis failed completely: {str(e)}")
            return {
                'emotions': {'Error': 1.0},
                'confidence': 0.0,
                'message': f'Analysis failed: {str(e)}',
                'model_used': 'error',
                'face_detected': False
            }

    def _analyze_image_huggingface(self, image_rgb):
        """Analyze emotion via Hugging Face Inference API if configured.
        Requires HUGGINGFACE_API_KEY and HUGGINGFACE_MODEL_URL pointing to a vision emotion model.
        """
        if not self.hf_api_key or not self.hf_model_url:
            return {
                'emotions': {'error': 'Hugging Face not configured'},
                'confidence': 0.0,
                'message': 'Set HUGGINGFACE_API_KEY and HUGGINGFACE_MODEL_URL to enable this backend'
            }
        # Encode image to JPEG
        _, buffer = cv2.imencode('.jpg', cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR))
        headers = {
            'Authorization': f'Bearer {self.hf_api_key}',
            'Accept': 'application/json'
        }
        response = requests.post(self.hf_model_url, headers=headers, data=buffer.tobytes())
        if response.status_code != 200:
            return {
                'emotions': {'error': 'Hugging Face inference failed'},
                'confidence': 0.0,
                'message': f'{response.status_code}: {response.text[:200]}'
            }
        payload = response.json()
        # Expected format: list of {label: emotion, score: prob}
        probabilities = {}
        if isinstance(payload, list):
            for item in payload:
                label = item.get('label', '')
                score = item.get('score', 0.0)
                key = self.emotion_mapping.get(label.lower(), label)
                probabilities[key] = round(float(score), 3)
        elif isinstance(payload, dict) and 'labels' in payload and 'scores' in payload:
            for label, score in zip(payload['labels'], payload['scores']):
                key = self.emotion_mapping.get(label.lower(), label)
                probabilities[key] = round(float(score), 3)
        if not probabilities:
            probabilities = {'Neutral': 1.0}
        dominant_emotion = max(probabilities.items(), key=lambda x: x[1])
        return {
            'emotions': probabilities,
            'confidence': round(dominant_emotion[1], 3),
            'dominant_emotion': dominant_emotion[0],
            'mental_health_relevance': self.mental_health_relevance.get(dominant_emotion[0].lower(), 'neutral')
        }
    
    def _analyze_video(self, video_path):
        """Analyze emotion from video by sampling frames"""
        try:
            frames = self.extract_frames_from_video(video_path)
            
            if not frames:
                return {
                    'emotions': {'error': 'No frames extracted'},
                    'confidence': 0.0,
                    'message': 'Unable to process video'
                }
            
            all_emotions = []
            confidences = []
            
            for frame in frames:
                # Save frame temporarily for FER analysis
                temp_path = f"temp_frame_{hash(str(frame))}.jpg"
                cv2.imwrite(temp_path, cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
                
                try:
                    if self.backend == 'deepface':
                        image_result = self._analyze_image_deepface(temp_path)
                        if image_result and 'emotions' in image_result:
                            all_emotions.append({
                                k.lower(): v for k, v in image_result['emotions'].items()
                            })
                            confidences.append(image_result.get('confidence', 0.5))
                    elif self.backend == 'huggingface':
                        image_result = self._analyze_image_huggingface(frame)
                        if image_result and 'emotions' in image_result:
                            all_emotions.append({
                                k.lower(): v for k, v in image_result['emotions'].items()
                            })
                            confidences.append(image_result.get('confidence', 0.5))
                    else:
                        result = self.fer_detector.detect_emotions(frame)
                        if result:
                            emotions = result[0]['emotions']
                            all_emotions.append(emotions)
                            # Get confidence for this frame
                            dominant = max(emotions.items(), key=lambda x: x[1])
                            confidences.append(dominant[1])
                finally:
                    # Clean up temp file
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
            
            if not all_emotions:
                return {
                    'emotions': {'neutral': 1.0},
                    'confidence': 0.5,
                    'message': 'No emotions detected in video'
                }
            
            # Average emotions across all frames
            avg_emotions = {}
            if all_emotions and len(all_emotions) > 0:
                for emotion in all_emotions[0].keys():
                    avg_emotions[emotion] = sum(frame_emotions[emotion] for frame_emotions in all_emotions) / len(all_emotions)
            else:
                avg_emotions = {'neutral': 1.0}
            
            # Convert to readable format
            readable_emotions = {}
            for emotion, score in avg_emotions.items():
                readable_emotions[self.emotion_mapping.get(emotion, emotion)] = round(score, 3)
            
            # Get dominant emotion and average confidence
            if avg_emotions:
                dominant_emotion = max(avg_emotions.items(), key=lambda x: x[1])
            else:
                dominant_emotion = ('neutral', 1.0)
            avg_confidence = sum(confidences) / len(confidences) if confidences and len(confidences) > 0 else 0.5
            
            return {
                'emotions': readable_emotions,
                'confidence': round(avg_confidence, 3),
                'dominant_emotion': self.emotion_mapping.get(dominant_emotion[0], dominant_emotion[0]),
                'mental_health_relevance': self.mental_health_relevance.get(dominant_emotion[0], 'neutral'),
                'frames_analyzed': len(frames)
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing video: {str(e)}")
            raise

