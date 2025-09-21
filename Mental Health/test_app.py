#!/usr/bin/env python3
"""
Test script for Mindful Moments application
"""

import unittest
import os
import tempfile
import json
from unittest.mock import patch, MagicMock
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, allowed_file, cleanup_temp_files
from emotion_detector import EmotionDetector
from wellness_recommender import WellnessRecommender

class TestMindfulMoments(unittest.TestCase):
    """Test cases for Mindful Moments application"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        self.client = self.app.test_client()
        
    def tearDown(self):
        """Clean up after tests"""
        cleanup_temp_files()
    
    def test_allowed_file(self):
        """Test file type validation"""
        # Valid files
        self.assertTrue(allowed_file('test.jpg'))
        self.assertTrue(allowed_file('test.png'))
        self.assertTrue(allowed_file('test.mp4'))
        
        # Invalid files
        self.assertFalse(allowed_file('test.txt'))
        self.assertFalse(allowed_file('test.exe'))
        self.assertFalse(allowed_file('test'))
    
    def test_index_page(self):
        """Test main page loads correctly"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Mindful Moments', response.data)
    
    def test_privacy_page(self):
        """Test privacy page loads correctly"""
        response = self.client.get('/privacy')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Privacy Policy', response.data)
    
    def test_resources_page(self):
        """Test resources page loads correctly"""
        response = self.client.get('/resources')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Mental Health Resources', response.data)
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
    
    def test_upload_no_file(self):
        """Test upload without file"""
        response = self.client.post('/upload')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_upload_invalid_file_type(self):
        """Test upload with invalid file type"""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
            f.write(b'test content')
            f.flush()
            
            with open(f.name, 'rb') as file:
                response = self.client.post('/upload', data={'file': file})
                self.assertEqual(response.status_code, 400)
                data = json.loads(response.data)
                self.assertIn('error', data)
            
            os.unlink(f.name)
    
    @patch('emotion_detector.FER')
    def test_emotion_detector_initialization(self, mock_fer):
        """Test emotion detector initialization"""
        mock_fer.return_value = MagicMock()
        detector = EmotionDetector()
        self.assertIsNotNone(detector.fer_detector)
        self.assertIsNotNone(detector.emotion_mapping)
    
    def test_wellness_recommender_initialization(self):
        """Test wellness recommender initialization"""
        recommender = WellnessRecommender()
        self.assertIsNotNone(recommender.resources)
        self.assertIsNotNone(recommender.emotion_recommendations)
    
    def test_wellness_recommendations(self):
        """Test wellness recommendation generation"""
        recommender = WellnessRecommender()
        emotions = {'Sadness': 0.8, 'Happiness': 0.2}
        
        recommendations = recommender.get_recommendations(emotions)
        
        self.assertIn('dominant_emotion', recommendations)
        self.assertIn('immediate_actions', recommendations)
        self.assertIn('resources', recommendations)
        self.assertEqual(recommendations['dominant_emotion'], 'Sadness')
    
    def test_confidence_level_mapping(self):
        """Test confidence level mapping"""
        recommender = WellnessRecommender()
        
        # Test high confidence
        level = recommender._get_confidence_level(0.9)
        self.assertEqual(level, 'High')
        
        # Test medium confidence
        level = recommender._get_confidence_level(0.7)
        self.assertEqual(level, 'Medium')
        
        # Test low confidence
        level = recommender._get_confidence_level(0.4)
        self.assertEqual(level, 'Low')

class TestEmotionDetector(unittest.TestCase):
    """Test cases for emotion detection functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.detector = EmotionDetector()
    
    def test_emotion_mapping(self):
        """Test emotion mapping is correct"""
        expected_mappings = {
            'angry': 'Anger',
            'sad': 'Sadness',
            'happy': 'Happiness',
            'neutral': 'Neutral'
        }
        
        for key, value in expected_mappings.items():
            self.assertEqual(self.detector.emotion_mapping[key], value)
    
    def test_mental_health_relevance(self):
        """Test mental health relevance mapping"""
        self.assertEqual(self.detector.mental_health_relevance['sad'], 'high')
        self.assertEqual(self.detector.mental_health_relevance['angry'], 'medium')
        self.assertEqual(self.detector.mental_health_relevance['happy'], 'positive')

def run_tests():
    """Run all tests"""
    print("🧪 Running Mindful Moments Tests")
    print("=" * 40)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_suite.addTest(unittest.makeSuite(TestMindfulMoments))
    test_suite.addTest(unittest.makeSuite(TestEmotionDetector))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "=" * 40)
    if result.wasSuccessful():
        print("✅ All tests passed!")
    else:
        print(f"❌ {len(result.failures)} test(s) failed")
        print(f"❌ {len(result.errors)} error(s) occurred")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)















