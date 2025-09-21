import random
from typing import Dict, List

class WellnessRecommender:
    def __init__(self):
        """Initialize wellness recommendation system"""
        
        # Mental wellness resources tailored for Indian youth
        self.resources = {
            'professional_help': {
                'title': 'Professional Mental Health Support',
                'services': [
                    {
                        'name': 'Vandrevala Foundation',
                        'description': 'Free mental health helpline',
                        'contact': '1860-2662-345 / 1800-2333-330',
                        'website': 'https://www.vandrevalafoundation.com',
                        'available': '24/7'
                    },
                    {
                        'name': 'iCall Psychosocial Helpline',
                        'description': 'Email and phone counseling',
                        'contact': '9152987821',
                        'website': 'https://icallhelpline.org',
                        'available': 'Mon-Sat 10AM-8PM'
                    },
                    {
                        'name': 'Sneha Foundation',
                        'description': 'Crisis intervention and emotional support',
                        'contact': '044-24640050',
                        'website': 'https://www.snehaindia.org',
                        'available': '24/7'
                    }
                ]
            },
            'self_help': {
                'meditation': [
                    'Try 5-minute breathing exercises',
                    'Practice mindfulness meditation',
                    'Use guided meditation apps like Headspace or Calm',
                    'Try progressive muscle relaxation'
                ],
                'physical_wellness': [
                    'Take a 10-minute walk outside',
                    'Do light stretching or yoga',
                    'Get adequate sleep (7-9 hours)',
                    'Maintain regular meal times'
                ],
                'social_connection': [
                    'Reach out to a trusted friend or family member',
                    'Join online communities with similar interests',
                    'Consider joining a study group or hobby club',
                    'Volunteer for a cause you care about'
                ],
                'academic_stress': [
                    'Break large tasks into smaller, manageable steps',
                    'Use the Pomodoro technique (25 min work, 5 min break)',
                    'Create a realistic study schedule',
                    'Don\'t hesitate to ask teachers or peers for help'
                ]
            },
            'cultural_resources': {
                'traditional_practices': [
                    'Practice yoga and pranayama (breathing exercises)',
                    'Try Ayurvedic relaxation techniques',
                    'Engage in spiritual practices that resonate with you',
                    'Connect with nature through gardening or nature walks'
                ],
                'family_communication': [
                    'Have open conversations with family about mental health',
                    'Share your feelings in a calm, respectful manner',
                    'Seek support from extended family members',
                    'Consider family counseling if needed'
                ]
            }
        }
        
        # Emotion-specific recommendations
        self.emotion_recommendations = {
            'Sadness': {
                'immediate': [
                    'Allow yourself to feel your emotions - it\'s okay to be sad',
                    'Reach out to someone you trust',
                    'Engage in activities that usually bring you comfort',
                    'Practice self-compassion and avoid self-criticism'
                ],
                'long_term': [
                    'Consider talking to a counselor or therapist',
                    'Maintain a gratitude journal',
                    'Focus on small, achievable daily goals',
                    'Engage in creative activities like art, music, or writing'
                ]
            },
            'Anger': {
                'immediate': [
                    'Take deep breaths and count to 10',
                    'Remove yourself from the triggering situation if possible',
                    'Express your feelings in a journal',
                    'Use physical activity to release tension'
                ],
                'long_term': [
                    'Identify triggers and develop coping strategies',
                    'Practice assertive communication skills',
                    'Consider anger management techniques',
                    'Learn stress management and relaxation techniques'
                ]
            },
            'Fear': {
                'immediate': [
                    'Practice grounding techniques (5-4-3-2-1 method)',
                    'Use positive self-talk and affirmations',
                    'Focus on your breathing',
                    'Remind yourself that this feeling is temporary'
                ],
                'long_term': [
                    'Gradually expose yourself to feared situations',
                    'Develop a support network',
                    'Consider cognitive-behavioral therapy techniques',
                    'Build confidence through small achievements'
                ]
            },
            'Happiness': {
                'maintenance': [
                    'Share your positive feelings with others',
                    'Engage in activities that bring you joy',
                    'Practice gratitude and appreciation',
                    'Help others to maintain positive feelings'
                ]
            }
        }
    
    def get_recommendations(self, emotions: Dict[str, float]) -> Dict:
        """Generate personalized wellness recommendations based on detected emotions"""
        try:
            # Find dominant emotion
            dominant_emotion = max(emotions.items(), key=lambda x: x[1])[0]
            confidence = emotions[dominant_emotion]
            
            recommendations = {
                'dominant_emotion': dominant_emotion,
                'confidence_level': self._get_confidence_level(confidence),
                'immediate_actions': [],
                'long_term_suggestions': [],
                'resources': [],
                'cultural_considerations': []
            }
            
            # Get emotion-specific recommendations
            if dominant_emotion in self.emotion_recommendations:
                emotion_recs = self.emotion_recommendations[dominant_emotion]
                recommendations['immediate_actions'] = emotion_recs.get('immediate', [])
                recommendations['long_term_suggestions'] = emotion_recs.get('long_term', [])
            
            # Add general wellness resources
            recommendations['resources'] = self._get_general_resources()
            
            # Add cultural considerations
            recommendations['cultural_considerations'] = self.resources['cultural_resources']['traditional_practices']
            
            # Add professional help if confidence is high and emotion is concerning
            if confidence > 0.7 and dominant_emotion in ['Sadness', 'Anger', 'Fear']:
                recommendations['professional_help'] = self.resources['professional_help']
            
            # Add self-help suggestions
            recommendations['self_help'] = self._get_self_help_suggestions(dominant_emotion)
            
            return recommendations
            
        except Exception as e:
            return {
                'error': 'Unable to generate recommendations',
                'fallback_message': 'Consider reaching out to a trusted friend or family member, or contact a mental health professional.'
            }
    
    def _get_confidence_level(self, confidence: float) -> str:
        """Convert confidence score to readable level"""
        if confidence >= 0.8:
            return 'High'
        elif confidence >= 0.6:
            return 'Medium'
        else:
            return 'Low'
    
    def _get_general_resources(self) -> List[str]:
        """Get general mental wellness resources"""
        resources = []
        resources.extend(self.resources['self_help']['meditation'][:2])
        resources.extend(self.resources['self_help']['physical_wellness'][:2])
        resources.extend(self.resources['self_help']['social_connection'][:2])
        return resources
    
    def _get_self_help_suggestions(self, emotion: str) -> Dict[str, List[str]]:
        """Get self-help suggestions based on emotion"""
        suggestions = {}
        
        # Always include meditation and physical wellness
        suggestions['meditation'] = random.sample(
            self.resources['self_help']['meditation'], 
            min(2, len(self.resources['self_help']['meditation']))
        )
        
        suggestions['physical_wellness'] = random.sample(
            self.resources['self_help']['physical_wellness'], 
            min(2, len(self.resources['self_help']['physical_wellness']))
        )
        
        # Add emotion-specific suggestions
        if emotion in ['Sadness', 'Fear']:
            suggestions['social_connection'] = random.sample(
                self.resources['self_help']['social_connection'], 
                min(2, len(self.resources['self_help']['social_connection']))
            )
        elif emotion == 'Anger':
            suggestions['stress_management'] = [
                'Practice deep breathing exercises',
                'Engage in physical activity to release tension',
                'Use progressive muscle relaxation',
                'Try journaling to express feelings'
            ]
        
        return suggestions

