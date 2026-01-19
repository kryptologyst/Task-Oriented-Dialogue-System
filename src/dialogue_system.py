"""
Core dialogue system components for task-oriented conversations.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import logging
import json
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)


class Intent(Enum):
    """Supported intents for the dialogue system."""
    BOOK_FLIGHT = "book_flight"
    CHANGE_DATE = "change_date"
    CHANGE_DESTINATION = "change_destination"
    CANCEL_BOOKING = "cancel_booking"
    GET_INFO = "get_info"
    GREETING = "greeting"
    GOODBYE = "goodbye"
    UNKNOWN = "unknown"


@dataclass
class Slot:
    """Represents a slot in the dialogue state."""
    name: str
    value: Optional[str] = None
    confidence: float = 0.0
    required: bool = False
    
    def is_filled(self) -> bool:
        """Check if the slot has a value."""
        return self.value is not None and self.value.strip() != ""


@dataclass
class DialogueState:
    """Represents the current state of the dialogue."""
    intent: Optional[Intent] = None
    slots: Dict[str, Slot] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    turn_count: int = 0
    last_updated: datetime = field(default_factory=datetime.now)
    
    def update_slot(self, name: str, value: str, confidence: float = 1.0) -> None:
        """Update a slot with a new value."""
        if name not in self.slots:
            self.slots[name] = Slot(name=name)
        self.slots[name].value = value
        self.slots[name].confidence = confidence
        self.last_updated = datetime.now()
    
    def get_slot_value(self, name: str) -> Optional[str]:
        """Get the value of a slot."""
        return self.slots.get(name, Slot(name=name)).value
    
    def is_slot_filled(self, name: str) -> bool:
        """Check if a slot is filled."""
        return name in self.slots and self.slots[name].is_filled()
    
    def get_missing_slots(self) -> List[str]:
        """Get list of required slots that are not filled."""
        return [name for name, slot in self.slots.items() 
                if slot.required and not slot.is_filled()]


class IntentRecognizer:
    """Intent recognition using rule-based and ML approaches."""
    
    def __init__(self):
        """Initialize the intent recognizer."""
        self.intent_patterns = {
            Intent.BOOK_FLIGHT: [
                r"book.*flight", r"reserve.*flight", r"schedule.*flight",
                r"i want to.*flight", r"need.*flight", r"looking for.*flight",
                r"want to go to", r"go to", r"i want to go", r"from\s+[a-z\s]+",
                r"\d+\s+passenger", r"for\s+\d+", r"\d+\s+people"
            ],
            Intent.CHANGE_DATE: [
                r"change.*date", r"modify.*date", r"different.*date",
                r"next.*monday", r"tomorrow", r"next.*week"
            ],
            Intent.CHANGE_DESTINATION: [
                r"change.*destination", r"different.*city", r"go to.*instead",
                r"not.*paris", r"instead.*of"
            ],
            Intent.CANCEL_BOOKING: [
                r"cancel", r"cancel.*booking", r"don't.*want", r"never mind"
            ],
            Intent.GET_INFO: [
                r"what.*flight", r"tell me.*about", r"information", r"details"
            ],
            Intent.GREETING: [
                r"hello", r"hi", r"hey", r"good morning", r"good afternoon"
            ],
            Intent.GOODBYE: [
                r"bye", r"goodbye", r"see you", r"thanks", r"thank you"
            ]
        }
    
    def recognize_intent(self, text: str) -> Tuple[Intent, float]:
        """
        Recognize intent from user input.
        
        Args:
            text: User input text
            
        Returns:
            Tuple of (intent, confidence)
        """
        text_lower = text.lower().strip()
        
        # Check for exact matches first
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return intent, 0.9
        
        # Default to unknown if no pattern matches
        return Intent.UNKNOWN, 0.1


class SlotFiller:
    """Slot filling using NER and pattern matching."""
    
    def __init__(self):
        """Initialize the slot filler."""
        self.slot_patterns = {
            "from": [
                r"from\s+([A-Za-z\s]+?)(?:\s+to|\s*$)", r"leaving\s+([A-Za-z\s]+?)(?:\s+to|\s*$)",
                r"departing\s+([A-Za-z\s]+?)(?:\s+to|\s*$)"
            ],
            "to": [
                r"book.*flight.*to\s+([A-Za-z\s]+?)(?:\s+from|\s*$)", r"fly\s+to\s+([A-Za-z\s]+?)(?:\s+from|\s*$)",
                r"going\s+to\s+([A-Za-z\s]+?)(?:\s+from|\s*$)", r"destination\s+([A-Za-z\s]+?)(?:\s+from|\s*$)",
                r"to\s+([A-Za-z\s]+?)(?:\s+from|\s*$)"
            ],
            "date": [
                r"on\s+([A-Za-z0-9\s]+)", r"for\s+([A-Za-z0-9\s]+)",
                r"tomorrow", r"next\s+monday", r"next\s+week"
            ],
            "passengers": [
                r"(\d+)\s+passenger", r"for\s+(\d+)", r"(\d+)\s+people"
            ]
        }
    
    def extract_slots(self, text: str) -> Dict[str, Tuple[str, float]]:
        """
        Extract slots from user input.
        
        Args:
            text: User input text
            
        Returns:
            Dictionary mapping slot names to (value, confidence) tuples
        """
        slots = {}
        text_lower = text.lower().strip()
        
        for slot_name, patterns in self.slot_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    if len(match.groups()) > 0:
                        value = match.group(1).strip()
                    else:
                        value = match.group(0).strip()
                    
                    # Normalize date values
                    if slot_name == "date":
                        value = self._normalize_date(value)
                    
                    slots[slot_name] = (value, 0.8)
                    break
        
        return slots
    
    def _normalize_date(self, date_str: str) -> str:
        """Normalize date strings to standard format."""
        date_str = date_str.lower().strip()
        
        if date_str == "tomorrow":
            tomorrow = datetime.now() + timedelta(days=1)
            return tomorrow.strftime("%Y-%m-%d")
        elif "next monday" in date_str:
            # Simple implementation - in production, use proper date parsing
            return "next_monday"
        elif "next week" in date_str:
            return "next_week"
        
        return date_str


class DialogueManager:
    """Manages the dialogue flow and state transitions."""
    
    def __init__(self):
        """Initialize the dialogue manager."""
        self.state = DialogueState()
        self.intent_recognizer = IntentRecognizer()
        self.slot_filler = SlotFiller()
        self.required_slots = ["from", "to", "date", "passengers"]
        
        # Initialize required slots
        for slot_name in self.required_slots:
            self.state.slots[slot_name] = Slot(name=slot_name, required=True)
    
    def process_user_input(self, user_input: str) -> str:
        """
        Process user input and return system response.
        
        Args:
            user_input: User's input text
            
        Returns:
            System response text
        """
        self.state.turn_count += 1
        
        # Recognize intent
        intent, intent_confidence = self.intent_recognizer.recognize_intent(user_input)
        
        # If we're in the middle of a booking flow and have missing slots,
        # prioritize BOOK_FLIGHT intent for slot-filling inputs
        if (self.state.intent == Intent.BOOK_FLIGHT and 
            self.state.get_missing_slots() and
            intent in [Intent.CHANGE_DATE, Intent.CHANGE_DESTINATION]):
            # Check if this input is actually filling a missing slot
            extracted_slots = self.slot_filler.extract_slots(user_input)
            if extracted_slots:
                # This is slot filling, keep it as BOOK_FLIGHT
                intent = Intent.BOOK_FLIGHT
        
        self.state.intent = intent
        
        # Extract slots
        extracted_slots = self.slot_filler.extract_slots(user_input)
        for slot_name, (value, confidence) in extracted_slots.items():
            self.state.update_slot(slot_name, value, confidence)
        
        # Generate response based on current state
        response = self._generate_response(user_input)
        
        return response
    
    def _generate_response(self, user_input: str) -> str:
        """Generate appropriate response based on current dialogue state."""
        intent = self.state.intent
        
        # If we're in the middle of a booking flow and have missing slots,
        # prioritize BOOK_FLIGHT intent over others
        if (self.state.intent == Intent.BOOK_FLIGHT and 
            self.state.get_missing_slots() and
            intent in [Intent.CHANGE_DATE, Intent.CHANGE_DESTINATION]):
            # Override intent to continue booking flow
            intent = Intent.BOOK_FLIGHT
        
        if intent == Intent.GREETING:
            return "Hello! I'm here to help you book a flight. Where would you like to go?"
        
        elif intent == Intent.BOOK_FLIGHT:
            missing_slots = self.state.get_missing_slots()
            if not missing_slots:
                return self._confirm_booking()
            else:
                return self._ask_for_missing_slot(missing_slots[0])
        
        elif intent == Intent.CHANGE_DATE:
            if self.state.is_slot_filled("date"):
                return f"I've updated your flight date to {self.state.get_slot_value('date')}. Is there anything else you'd like to change?"
            else:
                return "What date would you like to change your flight to?"
        
        elif intent == Intent.CHANGE_DESTINATION:
            if self.state.is_slot_filled("to"):
                return f"I've updated your destination to {self.state.get_slot_value('to')}. Is there anything else you'd like to change?"
            else:
                return "Where would you like to go instead?"
        
        elif intent == Intent.CANCEL_BOOKING:
            return "I understand you'd like to cancel your booking. Your booking has been cancelled. Is there anything else I can help you with?"
        
        elif intent == Intent.GET_INFO:
            return self._provide_booking_info()
        
        elif intent == Intent.GOODBYE:
            return "Thank you for using our flight booking service. Have a great day!"
        
        else:
            return "I'm not sure I understand. Could you please tell me what you'd like to do? I can help you book a flight, change your booking, or provide information."
    
    def _ask_for_missing_slot(self, slot_name: str) -> str:
        """Generate a question to ask for a missing slot."""
        questions = {
            "from": "Where are you departing from?",
            "to": "Where would you like to go?",
            "date": "What date would you like to travel?",
            "passengers": "How many passengers will be traveling?"
        }
        return questions.get(slot_name, f"Please provide {slot_name}.")
    
    def _confirm_booking(self) -> str:
        """Generate booking confirmation message."""
        from_city = self.state.get_slot_value("from") or "Unknown"
        to_city = self.state.get_slot_value("to") or "Unknown"
        date = self.state.get_slot_value("date") or "Unknown"
        passengers = self.state.get_slot_value("passengers") or "1"
        
        return f"""Perfect! I have your flight details:
- From: {from_city}
- To: {to_city}
- Date: {date}
- Passengers: {passengers}

Would you like me to confirm this booking?"""
    
    def _provide_booking_info(self) -> str:
        """Provide current booking information."""
        if not any(self.state.is_slot_filled(slot) for slot in self.required_slots):
            return "I don't have any booking information yet. Would you like to start booking a flight?"
        
        info_parts = []
        for slot_name in self.required_slots:
            if self.state.is_slot_filled(slot_name):
                value = self.state.get_slot_value(slot_name)
                info_parts.append(f"- {slot_name.title()}: {value}")
        
        return "Here's your current booking information:\n" + "\n".join(info_parts)
    
    def get_state(self) -> Dict[str, Any]:
        """Get current dialogue state."""
        return {
            "intent": self.state.intent.value if self.state.intent else None,
            "slots": {name: slot.value for name, slot in self.state.slots.items()},
            "turn_count": self.state.turn_count,
            "last_updated": self.state.last_updated.isoformat(),
            "missing_slots": self.state.get_missing_slots()
        }
    
    def reset_state(self) -> None:
        """Reset the dialogue state."""
        self.state = DialogueState()
        for slot_name in self.required_slots:
            self.state.slots[slot_name] = Slot(name=slot_name, required=True)
