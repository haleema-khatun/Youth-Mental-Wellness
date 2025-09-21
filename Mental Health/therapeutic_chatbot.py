import random
import re
from datetime import datetime
from typing import Dict, List, Tuple
import json

class TherapeuticChatbot:
    def __init__(self):
        """Initialize the therapeutic chatbot with comprehensive support capabilities"""
        
        # Crisis keywords that require immediate professional help
        self.crisis_keywords = [
            'suicide', 'kill myself', 'end my life', 'not worth living', 'better off dead',
            'hurt myself', 'self harm', 'cut myself', 'overdose', 'jump off', 'hang myself',
            'want to die', 'no point living', 'hopeless', 'worthless', 'burden'
        ]
        
        # Emotional support patterns - Enhanced with more empathy and diversity
        self.emotion_patterns = {
            'sadness': {
                'keywords': ['sad', 'depressed', 'down', 'blue', 'miserable', 'unhappy', 'crying', 'tears', 'grief', 'heartbroken', 'empty', 'hopeless'],
                'responses': [
                    "I can feel the weight of sadness in your words, and I want you to know that your feelings are completely valid. It takes incredible strength to share these vulnerable moments with me.",
                    "Your sadness is not a weakness—it's a testament to your capacity to feel deeply. Many people who experience profound sadness are also the most compassionate and understanding souls.",
                    "I'm here with you in this moment of sadness. Sometimes the most healing thing we can do is simply allow ourselves to feel what we're feeling, without trying to fix it immediately.",
                    "The fact that you're reaching out during this difficult time shows such courage. You don't have to carry this sadness alone—I'm here to walk through it with you.",
                    "Sadness can feel like an ocean, but remember that even the deepest waters have shores. What's one small thing that might bring you a moment of comfort right now?",
                    "I can sense the depth of what you're experiencing. Sometimes when we're in the midst of sadness, it's hard to see that this feeling will shift and change, but it will."
                ]
            },
            'anxiety': {
                'keywords': ['anxious', 'worried', 'nervous', 'panic', 'stressed', 'overwhelmed', 'scared', 'fear', 'terrified', 'restless', 'uneasy', 'tense'],
                'responses': [
                    "I can feel the anxiety coursing through your words, and I want you to know that you're safe here with me. Your nervous system is working hard to protect you, even if it feels overwhelming right now.",
                    "Anxiety can make everything feel so much bigger and scarier than it actually is. You're not broken for feeling this way—you're human, and this is your mind's way of trying to keep you safe.",
                    "I'm right here with you in this anxious moment. Sometimes the most powerful thing we can do is simply acknowledge what we're feeling without trying to make it go away immediately.",
                    "Your anxiety is valid, and so is your strength. The fact that you're here, reaching out, shows incredible courage. Let's breathe through this together, one moment at a time.",
                    "I can sense how overwhelming this feels right now. Remember that anxiety is temporary, even when it feels like it will last forever. What's one tiny thing that might help you feel a little more grounded?",
                    "You're not alone in this anxious moment. Many people experience exactly what you're feeling, and there's nothing wrong with you for having these feelings."
                ]
            },
            'anger': {
                'keywords': ['angry', 'mad', 'furious', 'rage', 'irritated', 'frustrated', 'annoyed', 'livid'],
                'responses': [
                    "I can feel the intensity of your anger. It's okay to feel this way - anger is a natural emotion.",
                    "Sometimes anger is trying to tell us that something important to us has been hurt or threatened.",
                    "Let's take a moment to breathe together. Sometimes we need to feel the anger before we can work with it.",
                    "Would you like to talk about what's making you feel this way? I'm here to listen."
                ]
            },
            'loneliness': {
                'keywords': ['lonely', 'alone', 'isolated', 'empty', 'disconnected', 'abandoned', 'left out'],
                'responses': [
                    "I can hear the loneliness in your words. Feeling alone can be one of the most difficult emotions to bear.",
                    "You're not truly alone - I'm here with you right now, and there are people who care about you.",
                    "Sometimes when we feel lonely, it helps to remember that this feeling is temporary and that connection is possible.",
                    "Would you like to talk about what's making you feel disconnected? I'm here to listen and support you."
                ]
            },
            'confusion': {
                'keywords': ['confused', 'lost', 'unsure', 'don\'t know', 'mixed up', 'unclear', 'bewildered'],
                'responses': [
                    "It sounds like you're feeling confused about things right now. That's completely understandable.",
                    "Sometimes confusion is a sign that we're growing or that something important is shifting in our lives.",
                    "It's okay not to have all the answers right now. Sometimes the best thing we can do is sit with the questions.",
                    "Would it help to talk through what's feeling unclear to you? Sometimes speaking it out loud can bring clarity."
                ]
            }
        }
        
        # Enhanced therapeutic techniques and interventions
        self.therapeutic_techniques = {
            'breathing': [
                "Let's try the 4-7-8 breathing technique together: Breathe in slowly for 4 counts, hold gently for 7, exhale completely for 8. I'll guide you through it.",
                "How about we do some box breathing? Inhale for 4, hold for 4, exhale for 4, hold for 4. It's like drawing a square with your breath.",
                "Let's try belly breathing - place one hand on your chest, one on your belly. Breathe so only your belly hand moves. This activates your calming nervous system.",
                "Let's do the '5-5-5' breathing: 5 seconds in, 5 seconds hold, 5 seconds out. This rhythm can be incredibly soothing.",
                "Try the 'coffee breathing' technique: Inhale the aroma of your favorite coffee for 4 counts, hold the warmth for 4, exhale slowly for 6. Even if you don't have coffee, imagine it.",
                "Let's practice 'triangle breathing': Inhale for 3, hold for 3, exhale for 3. It's simple but powerful for calming your nervous system."
            ],
            'grounding': [
                "Let's try the 5-4-3-2-1 grounding technique. Can you name 5 things you can see around you?",
                "Let's ground ourselves. What are 4 things you can touch right now?",
                "Can you tell me 3 things you can hear in this moment?",
                "What are 2 things you can smell right now?",
                "What is 1 thing you can taste?"
            ],
            'mindfulness': [
                "Let's take a mindful moment together. What's one thing you're grateful for right now?",
                "Can you describe what you're feeling in your body right now, without judgment?",
                "Let's practice being present. What's one small thing you can appreciate about this moment?"
            ],
            'validation': [
                "Your feelings are completely valid and understandable given what you're going through.",
                "It makes perfect sense that you would feel this way in this situation.",
                "Anyone in your position would likely feel the same way. You're not overreacting.",
                "Your emotions are telling you something important about your needs right now."
            ]
        }
        
        # Professional help guidance
        self.professional_guidance = {
            'immediate_crisis': {
                'message': "I'm concerned about your safety. Please reach out to a crisis helpline immediately:",
                'resources': [
                    "National Suicide Prevention Lifeline: 988 (US) or 1-800-273-8255",
                    "Crisis Text Line: Text HOME to 741741",
                    "Emergency Services: 911",
                    "Vandrevala Foundation (India): 1860-2662-345"
                ]
            },
            'therapy_recommendation': {
                'message': "Based on what you're sharing, I think it would be helpful to speak with a mental health professional:",
                'suggestions': [
                    "Consider reaching out to a therapist or counselor who can provide ongoing support",
                    "Your primary care doctor can refer you to mental health specialists",
                    "Many workplaces offer Employee Assistance Programs (EAP) with free counseling",
                    "Online therapy platforms like BetterHelp or Talkspace offer accessible options"
                ]
            },
            'self_care': {
                'message': "While we work through this together, here are some self-care strategies:",
                'suggestions': [
                    "Maintain a regular sleep schedule",
                    "Eat nourishing meals regularly",
                    "Get some gentle exercise, even just a short walk",
                    "Spend time in nature if possible",
                    "Connect with supportive friends or family",
                    "Engage in activities that bring you joy"
                ]
            }
        }
        
        # Conversation memory for context
        self.conversation_memory = []
        
    def analyze_message(self, message: str, detected_emotions: Dict = None) -> Dict:
        """Analyze user message and provide therapeutic response"""
        message_lower = message.lower()
        
        # Check for crisis indicators
        crisis_level = self._assess_crisis_level(message_lower)
        
        # Determine emotional context
        emotional_context = self._identify_emotional_context(message_lower, detected_emotions)
        
        # Generate appropriate response
        response = self._generate_response(message, emotional_context, crisis_level)
        
        # Store conversation for context
        self.conversation_memory.append({
            'timestamp': datetime.now().isoformat(),
            'user_message': message,
            'detected_emotions': detected_emotions,
            'emotional_context': emotional_context,
            'crisis_level': crisis_level,
            'bot_response': response['message']
        })
        
        # Keep only last 10 exchanges for context
        if len(self.conversation_memory) > 10:
            self.conversation_memory = self.conversation_memory[-10:]
        
        return response
    
    def _assess_crisis_level(self, message: str) -> str:
        """Assess if the message indicates a mental health crisis"""
        message_lower = message.lower()
        crisis_count = sum(1 for keyword in self.crisis_keywords if keyword in message_lower)
        
        if crisis_count >= 2:
            return 'high'
        elif crisis_count >= 1:
            return 'high'  # Any crisis keyword should trigger high priority
        else:
            return 'low'
    
    def _identify_emotional_context(self, message: str, detected_emotions: Dict = None) -> str:
        """Identify the primary emotional context of the message"""
        emotion_scores = {}
        
        # Check for emotion keywords in text
        for emotion, data in self.emotion_patterns.items():
            score = sum(1 for keyword in data['keywords'] if keyword in message)
            emotion_scores[emotion] = score
        
        # Factor in detected emotions from emotion detection
        if detected_emotions:
            for emotion, confidence in detected_emotions.items():
                emotion_key = emotion.lower()
                if emotion_key in emotion_scores:
                    emotion_scores[emotion_key] += confidence * 2  # Weight detected emotions higher
        
        # Return the emotion with highest score
        if emotion_scores:
            return max(emotion_scores.items(), key=lambda x: x[1])[0]
        else:
            return 'neutral'
    
    def _generate_response(self, message: str, emotional_context: str, crisis_level: str) -> Dict:
        """Generate appropriate therapeutic response"""
        
        # Handle crisis situations
        if crisis_level == 'high':
            return {
                'message': self.professional_guidance['immediate_crisis']['message'],
                'resources': self.professional_guidance['immediate_crisis']['resources'],
                'type': 'crisis_intervention',
                'urgency': 'high',
                'follow_up': "Please reach out to someone immediately. You don't have to go through this alone."
            }
        
        # Generate contextual response
        response_parts = []
        
        # Start with validation
        validation = random.choice(self.therapeutic_techniques['validation'])
        response_parts.append(validation)
        
        # Add emotion-specific response
        if emotional_context in self.emotion_patterns:
            emotion_response = random.choice(self.emotion_patterns[emotional_context]['responses'])
            response_parts.append(emotion_response)
        
        # Add therapeutic technique
        if emotional_context in ['anxiety', 'anger']:
            technique = random.choice(self.therapeutic_techniques['breathing'])
        elif emotional_context in ['sadness', 'loneliness']:
            technique = random.choice(self.therapeutic_techniques['mindfulness'])
        else:
            technique = random.choice(self.therapeutic_techniques['grounding'])
        
        response_parts.append(technique)
        
        # Add professional guidance if needed
        if crisis_level == 'medium' or emotional_context in ['sadness', 'anxiety']:
            response_parts.append(self.professional_guidance['therapy_recommendation']['message'])
            response_parts.extend(self.professional_guidance['therapy_recommendation']['suggestions'][:2])
        
        # Add self-care suggestions
        response_parts.append(self.professional_guidance['self_care']['message'])
        response_parts.extend(self.professional_guidance['self_care']['suggestions'][:3])
        
        return {
            'message': ' '.join(response_parts),
            'type': 'therapeutic_support',
            'urgency': crisis_level,
            'emotional_context': emotional_context,
            'suggested_actions': self._get_suggested_actions(emotional_context, crisis_level)
        }
    
    def _get_suggested_actions(self, emotional_context: str, crisis_level: str) -> List[str]:
        """Get suggested actions based on emotional context"""
        actions = []
        
        if crisis_level in ['high', 'medium']:
            actions.extend([
                "Contact a crisis helpline",
                "Reach out to a trusted friend or family member",
                "Consider speaking with a mental health professional"
            ])
        
        if emotional_context == 'anxiety':
            actions.extend([
                "Try deep breathing exercises",
                "Practice grounding techniques",
                "Consider meditation or mindfulness"
            ])
        elif emotional_context == 'sadness':
            actions.extend([
                "Engage in gentle physical activity",
                "Connect with supportive people",
                "Consider journaling your feelings"
            ])
        elif emotional_context == 'anger':
            actions.extend([
                "Take a break from the situation",
                "Try physical exercise to release tension",
                "Practice relaxation techniques"
            ])
        
        return actions[:5]  # Limit to 5 suggestions
    
    def get_conversation_summary(self) -> Dict:
        """Get summary of the conversation for context"""
        if not self.conversation_memory:
            return {'message': 'No conversation history available'}
        
        recent_emotions = [entry['emotional_context'] for entry in self.conversation_memory[-5:]]
        emotion_counts = {}
        for emotion in recent_emotions:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        most_common_emotion = max(emotion_counts.items(), key=lambda x: x[1])[0] if emotion_counts else 'neutral'
        
        return {
            'total_exchanges': len(self.conversation_memory),
            'most_common_emotion': most_common_emotion,
            'recent_emotions': recent_emotions,
            'conversation_started': self.conversation_memory[0]['timestamp'] if self.conversation_memory else None
        }
    
    def clear_conversation(self):
        """Clear conversation memory"""
        self.conversation_memory = []
